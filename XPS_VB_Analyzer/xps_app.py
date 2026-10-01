"""
xps_app.py - XPS 多元素自动分峰分析系统 (中枢调度控制器·支持参数锁定完整版)
"""
import sys
import json
import numpy as np
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox, QInputDialog

from periodic_table_dialog import PeriodicTableDialog
from xps_backgrounds import calculate_background
from xps_exporter import export_fitting_results
from xps_importer import get_supported_file_filters, import_datasets_from_file, import_datasets_from_clipboard
from xps_database import ALL_ELEMENT_MODULES, selection_analysis_window, selection_window_span
from xps_database.quantification import DEFAULT_RSF
from xps_database.validate import format_report, validate_database

from xps_fit_engine import execute_xps_fit, MIN_FIT_POINTS, SUPPORTED_SPECIES_TYPES
from xps_ui_panel import XPSMainPanel
from ui_theme import apply_theme
from auger_dialog import AugerParameterDialog

# 并集窗口宽于该值时，所选组分很可能分属不同能区（单一连续窗口拟合不适用）
MULTI_REGION_WARN_SPAN_EV = 300.0


class XPSFitterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("XPS 多元素自动分峰分析系统 (工程方案存取·交互拖拽调峰·参数锁定版)")
        self.resize(1440, 930)

        self.loaded_datasets = []
        self.raw_x_original = None
        self.raw_x = None
        self.raw_y = None
        self.fit_x = None
        self.fit_y = None
        self.fit_bg = None
        self.last_fit_context = None

        self.active_selection = {}
        self.custom_bg_anchors = []
        self.data_errors = self.run_database_selfcheck()

        apply_theme(QApplication.instance())
        self.ui = XPSMainPanel(self)
        self.setCentralWidget(self.ui)

        self.bind_events()
        self.rebuild_active_system()
        if self.data_errors:
            # 事件循环起来之后再弹窗，避免在 __init__ 里阻塞构造
            QTimer.singleShot(0, self._warn_database_errors)

    def run_database_selfcheck(self):
        """
        启动自检元素库契约（未知 type / 缺参数 / 父峰不存在 …）。

        这类问题不会抛异常，只会让结果**静默出错**（例如物种退化为单峰、定量归并错误），
        所以必须在开始拟合之前暴露出来；有错误时禁用拟合按钮。
        """
        errors, warnings = validate_database(
            modules=ALL_ELEMENT_MODULES,
            supported_types=SUPPORTED_SPECIES_TYPES,
            rsf=DEFAULT_RSF,
        )
        self.data_warnings = warnings
        return errors

    def _warn_database_errors(self):
        QMessageBox.critical(
            self, "元素数据库自检未通过",
            format_report(self.data_errors, []) +
            "\n\n为避免产生错误的拟合/定量结果，【开始高精度拟合】已被禁用。")

    def bind_events(self):
        # 数据加载与工程存取
        self.ui.btn_load.clicked.connect(self.load_file)
        self.ui.btn_paste.clicked.connect(self.load_from_clipboard)
        self.ui.btn_save_session.clicked.connect(self.save_fitting_session)
        self.ui.btn_load_session.clicked.connect(self.load_fitting_session)

        self.ui.combo_dataset.currentIndexChanged.connect(self.switch_dataset)
        self.ui.spin_charge_shift.valueChanged.connect(self.apply_charge_correction)
        self.ui.btn_c1s_calib.clicked.connect(self.quick_c1s_calibration)
        self.ui.btn_open_ptable.clicked.connect(self.open_periodic_table)

        # 区间与图上交互
        self.ui.btn_full_range.clicked.connect(self.reset_to_full_range)
        self.ui.btn_toggle_drag.toggled.connect(lambda: self.update_region())
        self.ui.peak_param_dragged.connect(self.on_peak_dragged)

        self.ui.spin_range_min.valueChanged.connect(self.update_region)
        self.ui.spin_range_max.valueChanged.connect(self.update_region)
        self.ui.combo_line_shape.currentIndexChanged.connect(self.update_region)
        self.ui.combo_bg_mode.currentIndexChanged.connect(self.on_bg_mode_changed)
        self.ui.spin_bg_window.valueChanged.connect(self.update_region)
        self.ui.spin_bg_offset.valueChanged.connect(self.update_region)

        self.ui.btn_pick_anchor.toggled.connect(self.on_pick_mode_toggled)
        self.ui.btn_clear_anchors.clicked.connect(self.clear_bg_anchors)
        self.ui.canvas.mpl_connect('button_press_event', self.on_canvas_click)

        # 运算、导出与俄歇计算器
        self.ui.btn_fit.clicked.connect(self.run_fit)
        self.ui.btn_export.clicked.connect(self.export_data)
        self.ui.btn_auger_calc.clicked.connect(self.open_auger_calculator)

    # ==========================================================================
    # 拟合方案工程保存与恢复 (JSON Session Engine 支持锁定状态)
    # ==========================================================================
    def save_fitting_session(self):
        if not self.active_selection:
            QMessageBox.information(self, "提示", "当前未配置任何拟合元素或化学态！")
            return

        file_path, _ = QFileDialog.getSaveFileName(self, "保存拟合方案", "xps_session.json", "XPS 拟合方案 (*.json)")
        if not file_path: return

        session_data = {
            "version": "2.1",
            "active_selection": self.active_selection,
            "param_values": self.ui.get_parameter_values(),
            "fixed_flags": self.ui.get_fixed_flags(),   # 保存锁定状态
            "range_min": float(self.ui.spin_range_min.value()),
            "range_max": float(self.ui.spin_range_max.value()),
            "charge_shift": float(self.ui.spin_charge_shift.value()),
            "line_shape": self.ui.combo_line_shape.currentText(),
            "bg_mode_idx": int(self.ui.combo_bg_mode.currentIndex()),
            "bg_window": int(self.ui.spin_bg_window.value()),
            "bg_offset": float(self.ui.spin_bg_offset.value()),
            "custom_bg_anchors": self.custom_bg_anchors
        }

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)
            QMessageBox.information(self, "保存成功", "XPS 拟合方案及参数锁定状态已成功存档！")
        except Exception as e:
            QMessageBox.critical(self, "保存失败", f"导出方案文件发生异常:\n{str(e)}")

    def load_fitting_session(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "读取拟合方案", "", "XPS 拟合方案 (*.json)")
        if not file_path: return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                s = json.load(f)

            self.active_selection = s.get("active_selection", {})
            self.rebuild_active_system()

            self.ui.set_parameter_values(s.get("param_values", {}))
            self.ui.set_fixed_flags(s.get("fixed_flags", {}))   # 恢复锁定状态

            self.ui.spin_range_min.setValue(s.get("range_min", self.ui.spin_range_min.value()))
            self.ui.spin_range_max.setValue(s.get("range_max", self.ui.spin_range_max.value()))
            self.ui.spin_charge_shift.setValue(s.get("charge_shift", 0.0))

            idx_shape = self.ui.combo_line_shape.findText(s.get("line_shape", ""))
            if idx_shape >= 0: self.ui.combo_line_shape.setCurrentIndex(idx_shape)

            self.ui.combo_bg_mode.setCurrentIndex(s.get("bg_mode_idx", 0))
            self.ui.spin_bg_window.setValue(s.get("bg_window", 7))
            self.ui.spin_bg_offset.setValue(s.get("bg_offset", 0.0))
            self.custom_bg_anchors = [tuple(p) for p in s.get("custom_bg_anchors", [])]

            self.update_region()
            QMessageBox.information(self, "加载成功", "拟合方案及锁定状态已完整还原！")
        except Exception as e:
            QMessageBox.critical(self, "加载失败", f"方案文件解析异常:\n{str(e)}")

    def open_auger_calculator(self):
        cand_be = None
        for k, sp in self.ui.dynamic_spinboxes.items():
            if k.endswith("_pos"):
                cand_be = sp.value()
                break
        dlg = AugerParameterDialog(current_be=cand_be, parent=self)
        dlg.exec()

    def on_peak_dragged(self, param_id, new_val):
        self.update_region()

    def rebuild_active_system(self):
        if not self.active_selection:
            self.ui.set_banner("<b>当前状态:</b> 未选择拟合元素组分。请点击上方【打开元素周期表】选择分峰元素。", is_active=False)
            self.ui.set_banner_warning("")
            self.ui.btn_fit.setEnabled(False)
            self.ui.btn_fit.setToolTip("请先在上方打开元素周期表勾选拟合元素与化学态！")
            self.ui.rebuild_parameter_cards({})

            if self.raw_x is not None and len(self.raw_x) > 0:
                self.reset_to_full_range()
            else:
                self.update_region()
            return

        self.ui.btn_fit.setEnabled(not self.data_errors)
        self.ui.btn_fit.setToolTip(
            "元素数据库自检未通过，拟合已禁用；详见启动时的提示。" if self.data_errors else "")

        info_parts = []
        for sym, keys in self.active_selection.items():
            mod = ALL_ELEMENT_MODULES.get(sym)
            if not mod: continue
            names = [mod.SPECIES_DEFINITIONS[k]["name"] for k in keys if k in mod.SPECIES_DEFINITIONS]
            info_parts.append(f"<b>【{sym}】</b> {', '.join(names)}")

        self.ui.set_banner("<b>当前分析组分与化学态:</b> " + "  |  ".join(info_parts), is_active=True)

        # 窗口按所选物种所在能区解析: 同能区沿用专家 DEFAULT_RANGE，跨能区以物种为准
        window = selection_analysis_window(self.active_selection, ALL_ELEMENT_MODULES)
        if window:
            self._apply_range(window[0], window[1])

        self.ui.rebuild_parameter_cards(self.active_selection)
        self.update_region()

    def _apply_range(self, lo, hi):
        """写入 Min/Max BE 上下限（屏蔽信号，避免中途触发重复的背景重算）。"""
        self.ui.spin_range_min.blockSignals(True)
        self.ui.spin_range_max.blockSignals(True)
        self.ui.spin_range_min.setValue(float(lo))
        self.ui.spin_range_max.setValue(float(hi))
        self.ui.spin_range_min.blockSignals(False)
        self.ui.spin_range_max.blockSignals(False)

    def reset_to_full_range(self):
        if self.raw_x is None or len(self.raw_x) == 0: return
        d_min = float(np.floor(np.min(self.raw_x)))
        d_max = float(np.ceil(np.max(self.raw_x)))
        self._apply_range(d_min, d_max)
        self.update_region()

    def apply_charge_correction(self):
        if self.raw_x_original is None: return
        delta_e = float(self.ui.spin_charge_shift.value())
        self.raw_x = self.raw_x_original - delta_e
        self.update_region()

    def quick_c1s_calibration(self):
        val, ok = QInputDialog.getDouble(
            self, "C 1s 电荷校正定标", "请输入该样品测得的 C 1s (sp3 C-C) 结合能 (eV):",
            284.80, 250.0, 320.0, 2
        )
        if ok:
            delta_e = val - 284.80
            self.ui.spin_charge_shift.setValue(delta_e)

    def update_dataset_combobox(self):
        if not self.loaded_datasets:
            self.ui.combo_dataset.blockSignals(True)
            self.ui.combo_dataset.clear()
            self.ui.combo_dataset.addItem("无可用数据")
            self.ui.combo_dataset.blockSignals(False)
            return

        self.ui.combo_dataset.blockSignals(True)
        self.ui.combo_dataset.clear()
        for idx, item in enumerate(self.loaded_datasets):
            self.ui.combo_dataset.addItem(f"{idx+1}. {item['name']}")
        self.ui.combo_dataset.setCurrentIndex(0)
        self.ui.combo_dataset.blockSignals(False)
        self.switch_dataset()

    def load_file(self):
        filter_str = get_supported_file_filters()
        file_path, _ = QFileDialog.getOpenFileName(self, "选择 XPS 数据文件", "", filter_str)
        if not file_path: return

        try:
            datasets = import_datasets_from_file(file_path)
            if not datasets:
                QMessageBox.warning(self, "解析失败", "未能从该文件中解析出有效的光谱数据对！")
                return
            self.loaded_datasets = datasets
            self.update_dataset_combobox()
        except Exception as e:
            QMessageBox.critical(self, "读取错误", f"文件解析异常:\n{str(e)}")

    def load_from_clipboard(self):
        clipboard_text = QApplication.clipboard().text()
        if not clipboard_text or not clipboard_text.strip():
            QMessageBox.information(self, "提示", "当前系统剪贴板为空！")
            return

        try:
            datasets = import_datasets_from_clipboard(clipboard_text)
            if not datasets:
                QMessageBox.warning(self, "解析错误", "未能从剪贴板文本中识别出规整的 XPS 数据矩阵！")
                return
            self.loaded_datasets = datasets
            self.update_dataset_combobox()
        except Exception as e:
            QMessageBox.critical(self, "解析错误", f"剪贴板解析异常:\n{str(e)}")

    def switch_dataset(self):
        if not self.loaded_datasets: return
        idx = self.ui.combo_dataset.currentIndex()
        if idx < 0 or idx >= len(self.loaded_datasets): return

        data_item = self.loaded_datasets[idx]
        x = np.asarray(data_item["x"], dtype=np.float64)
        y = np.asarray(data_item["y"], dtype=np.float64)

        sort_idx = np.argsort(x)[::-1]
        self.raw_x_original = x[sort_idx]
        self.raw_y = y[sort_idx]

        delta_e = float(self.ui.spin_charge_shift.value())
        self.raw_x = self.raw_x_original - delta_e

        d_min = float(np.floor(np.min(self.raw_x)))
        d_max = float(np.ceil(np.max(self.raw_x)))
        d_min = float(np.floor(np.min(self.raw_x)))
        d_max = float(np.ceil(np.max(self.raw_x)))
        self.ui.spin_range_min.blockSignals(True)
        self.ui.spin_range_max.blockSignals(True)
        self.ui.spin_range_min.setRange(min(0.0, d_min - 50.0), max(1500.0, d_max + 50.0))
        self.ui.spin_range_max.setRange(min(0.0, d_min - 50.0), max(1500.0, d_max + 50.0))
        self.ui.spin_range_min.blockSignals(False)
        self.ui.spin_range_max.blockSignals(False)

        cur_min = self.ui.spin_range_min.value()
        cur_max = self.ui.spin_range_max.value()
        if (not self.active_selection) or (d_min > cur_max or d_max < cur_min):
            self.reset_to_full_range()

        self.custom_bg_anchors.clear()
        self.update_region()

    def window_warning(self, n_points, min_be, max_be):
        """当前区间不可用时的可见提示（空字符串表示无问题）。"""
        if n_points < MIN_FIT_POINTS:
            if self.raw_x is not None and len(self.raw_x) > 0:
                data_lo = float(np.min(self.raw_x))
                data_hi = float(np.max(self.raw_x))
                return (f"当前区间 {min_be:.1f}~{max_be:.1f} eV 内仅 {n_points} 个数据点"
                        f"（至少需 {MIN_FIT_POINTS} 个）；数据实际覆盖 "
                        f"{data_lo:.1f}~{data_hi:.1f} eV，请调整 Min/Max BE 或核对所选物种能区。")
            return (f"当前区间 {min_be:.1f}~{max_be:.1f} eV 内仅 {n_points} 个数据点"
                    f"（至少需 {MIN_FIT_POINTS} 个）。")
        if self.active_selection:
            span = selection_window_span(self.active_selection, ALL_ELEMENT_MODULES)
            if span > MULTI_REGION_WARN_SPAN_EV:
                return (f"所选组分跨度约 {span:.0f} eV，应分属不同能区；"
                        "当前版本只支持单一连续窗口拟合，建议分批选择同一能区的组分。")
        return ""

    def update_region(self):
        if self.raw_x is None: return
        min_be, max_be = self.ui.spin_range_min.value(), self.ui.spin_range_max.value()
        mask = (self.raw_x >= min_be) & (self.raw_x <= max_be)
        self.fit_x = np.asarray(self.raw_x[mask], dtype=np.float64)
        self.fit_y = np.asarray(self.raw_y[mask], dtype=np.float64)

        self.ui.set_banner_warning(self.window_warning(len(self.fit_x), min_be, max_be))

        if len(self.fit_x) >= MIN_FIT_POINTS:
            win = self.ui.spin_bg_window.value()
            off = float(self.ui.spin_bg_offset.value())
            bg_mode_idx = self.ui.combo_bg_mode.currentIndex()

            try:
                self.fit_bg = calculate_background(
                    bg_mode_idx, self.fit_x, self.fit_y,
                    window=win, bg_offset=off, anchors=self.custom_bg_anchors
                )
            except Exception:
                self.fit_bg = np.linspace(self.fit_y[-1], self.fit_y[0], len(self.fit_y))

            is_full = not bool(self.active_selection)
            show_anc = (bg_mode_idx == 2 and self.custom_bg_anchors)
            self.ui.render_preview(self.fit_x, self.fit_y, self.fit_bg, self.custom_bg_anchors, is_full, show_anc)
        else:
            self.ui.ax_main.clear()
            self.ui.ax_res.clear()
            self.ui.canvas.draw()

    def on_bg_mode_changed(self, index):
        if index == 2:
            self.ui.btn_pick_anchor.setEnabled(True)
            self.ui.btn_clear_anchors.setEnabled(True)
            if not self.custom_bg_anchors and self.fit_x is not None and len(self.fit_x) > 5:
                self.custom_bg_anchors = [
                    (float(self.fit_x[-1]), float(self.fit_y[-1])),
                    (float(self.fit_x[0]), float(self.fit_y[0]))
                ]
            self.ui.lbl_anchor_status.setText(f"已设置 {len(self.custom_bg_anchors)} 个锚点 (左键点选/右键删除)")
        else:
            self.ui.btn_pick_anchor.setChecked(False)
            self.ui.btn_pick_anchor.setEnabled(False)
            self.ui.btn_clear_anchors.setEnabled(False)
            if index == 0:
                self.ui.lbl_anchor_status.setText("模式: 自动寻找鞍点双阶梯非弹性散射")
            elif index == 1:
                self.ui.lbl_anchor_status.setText("模式: 标准自洽单端迭代 Shirley")
            elif index == 3:
                self.ui.lbl_anchor_status.setText("模式: Linear 简单线性基线")
        self.update_region()

    def on_pick_mode_toggled(self, checked):
        if checked:
            self.ui.btn_pick_anchor.setStyleSheet("background-color: #ea580c; color: white; font-weight: bold; font-size: 11px; padding: 4px;")
            self.ui.btn_pick_anchor.setText("🔴 点选模式中 (主图左键点击)")
        else:
            self.ui.btn_pick_anchor.setStyleSheet("font-size: 11px; padding: 4px;")
            self.ui.btn_pick_anchor.setText("🖱 开启图上点选")

    def on_canvas_click(self, event):
        if self.ui.combo_bg_mode.currentIndex() != 2 or not self.ui.btn_pick_anchor.isChecked():
            return
        if event.inaxes != self.ui.ax_main or event.xdata is None or event.ydata is None:
            return

        x_click, y_click = float(event.xdata), float(event.ydata)

        if event.button == 1:
            if self.fit_x is not None and len(self.fit_x) > 0:
                idx_nearest = np.argmin(np.abs(self.fit_x - x_click))
                x_anchor = float(self.fit_x[idx_nearest])
                y_anchor = float(y_click)
            else:
                x_anchor, y_anchor = x_click, y_click

            self.custom_bg_anchors.append((x_anchor, y_anchor))
            self.custom_bg_anchors.sort(key=lambda pt: pt[0])
            self.ui.lbl_anchor_status.setText(f"已设置 {len(self.custom_bg_anchors)} 个锚点 (左键加/右键删)")
            self.update_region()

        elif event.button == 3:
            if self.custom_bg_anchors:
                distances = [abs(pt[0] - x_click) for pt in self.custom_bg_anchors]
                min_idx = int(np.argmin(distances))
                self.custom_bg_anchors.pop(min_idx)
                self.ui.lbl_anchor_status.setText(f"已设置 {len(self.custom_bg_anchors)} 个锚点 (左键加/右键删)")
                self.update_region()

    def clear_bg_anchors(self):
        self.custom_bg_anchors.clear()
        if self.fit_x is not None and len(self.fit_x) > 5:
            self.custom_bg_anchors = [
                (float(self.fit_x[-1]), float(self.fit_y[-1])),
                (float(self.fit_x[0]), float(self.fit_y[0]))
            ]
        self.ui.lbl_anchor_status.setText(f"已重置为两端点 ({len(self.custom_bg_anchors)} 个)")
        self.update_region()

    def open_periodic_table(self):
        dlg = PeriodicTableDialog(self.active_selection, self)
        if dlg.exec() == dlg.DialogCode.Accepted:
            res = dlg.get_result()
            self.active_selection = res if res else {}
            self.rebuild_active_system()

    def run_fit(self):
        if not self.active_selection:
            QMessageBox.warning(self, "提示", "当前未选择拟合元素！\n请先点击【打开元素周期表选择拟合组分】配置分析物种。")
            return

        if self.raw_x is None or len(self.raw_x) == 0:
            QMessageBox.warning(
                self, "尚未加载数据",
                "还没有可用于拟合的数据。\n请先点击【读取数据 (.xlsx/.txt/.csv)】或【粘贴剪贴板】载入 XPS 光电子能谱。")
            return

        n_points = 0 if self.fit_x is None else len(self.fit_x)
        if n_points < MIN_FIT_POINTS:
            min_be = self.ui.spin_range_min.value()
            max_be = self.ui.spin_range_max.value()
            data_lo = float(np.min(self.raw_x))
            data_hi = float(np.max(self.raw_x))
            QMessageBox.warning(
                self, "拟合区间内数据点不足",
                f"当前拟合区间 {min_be:.2f} ~ {max_be:.2f} eV 内只有 {n_points} 个数据点，"
                f"至少需要 {MIN_FIT_POINTS} 个，无法进行分峰拟合。\n\n"
                f"数据实际覆盖 {data_lo:.1f} ~ {data_hi:.1f} eV。\n"
                "请调整 Min/Max BE；若刚选择了新元素，请确认所选化学态所在能区与该数据一致"
                "（例如 Ce 3d 与 Ce 4d 分属两个能区）。")
            return

        try:
            selected_shape = self.ui.combo_line_shape.currentText()
            bg_mode_text = self.ui.combo_bg_mode.currentText()
            param_vals = self.ui.get_parameter_values()
            fixed_flags = self.ui.get_fixed_flags()  # 提取参数锁定字典
            shift = self.ui.spin_charge_shift.value()
            selected_algo = self.ui.combo_algorithm.currentData()

            res = execute_xps_fit(
                self.fit_x, self.fit_y, self.fit_bg,
                self.active_selection, param_vals,
                line_shape_name=selected_shape,
                bg_mode_name=bg_mode_text,
                charge_shift=shift,
                algorithm=selected_algo,
                fixed_flags_dict=fixed_flags        # 传给拟合引擎实现参数固定
            )

            self.last_fit_context = res["fit_context"]

            self.ui.render_fit_results(
                self.fit_x, self.fit_y, self.fit_bg,
                res["y_total"], res["peaks_plot"], res["legend_handles"],
                res["residuals"], res["r_squared"], res["red_chi_squared"]
            )
            self.ui.set_log_text(res["report_text"])

        except Exception as e:
            QMessageBox.critical(self, "拟合未收敛", f"优化未收敛，请调整参数初值或切换算法引擎。\n错误详情: {str(e)}")

    def export_data(self):
        if self.last_fit_context is None:
            QMessageBox.warning(self, "未拟合", "请先点击【开始高精度拟合】计算出结果后再导出数据！")
            return
        export_fitting_results(self, self.last_fit_context)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = XPSFitterApp()
    window.show()
    sys.exit(app.exec())