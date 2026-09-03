"""
xps_app.py - XPS 多元素自动分峰分析系统 (中枢调度控制器)
"""
import sys
import json
import numpy as np
from PyQt6.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox, QInputDialog

from periodic_table_dialog import PeriodicTableDialog
from xps_backgrounds import calculate_background
from xps_exporter import export_fitting_results
from xps_importer import get_supported_file_filters, import_datasets_from_file, import_datasets_from_clipboard
from xps_database import ALL_ELEMENT_MODULES

from xps_fit_engine import execute_xps_fit
from xps_ui_panel import XPSMainPanel
from auger_dialog import AugerParameterDialog


class XPSFitterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("XPS 多元素自动分峰分析系统 (工程方案存取·交互拖拽调峰·俄歇参数版)")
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

        self.ui = XPSMainPanel(self)
        self.setCentralWidget(self.ui)

        self.bind_events()
        self.rebuild_active_system()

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
    # 拟合方案工程保存与恢复 (JSON Session Engine)
    # ==========================================================================
    def save_fitting_session(self):
        if not self.active_selection:
            QMessageBox.information(self, "提示", "当前未配置任何拟合元素或化学态！")
            return

        file_path, _ = QFileDialog.getSaveFileName(self, "保存拟合方案", "xps_session.json", "XPS 拟合方案 (*.json)")
        if not file_path: return

        session_data = {
            "version": "2.0",
            "active_selection": self.active_selection,
            "param_values": self.ui.get_parameter_values(),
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
            QMessageBox.information(self, "保存成功", "XPS 拟合方案已成功存档！")
        except Exception as e:
            QMessageBox.critical(self, "保存失败", f"导出方案文件发生异常:\n{str(e)}")

    def load_fitting_session(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "读取拟合方案", "", "XPS 拟合方案 (*.json)")
        if not file_path: return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                s = json.load(f)

            # 恢复所选元素体系与参数卡片
            self.active_selection = s.get("active_selection", {})
            self.rebuild_active_system()

            # 恢复参数值与区间背景
            self.ui.set_parameter_values(s.get("param_values", {}))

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
            QMessageBox.information(self, "加载成功", "拟合方案已完整还原至当前工作区！")
        except Exception as e:
            QMessageBox.critical(self, "加载失败", f"方案文件解析异常:\n{str(e)}")

    # ==========================================================================
    # 俄歇参数计算器调度
    # ==========================================================================
    def open_auger_calculator(self):
        # 优先提取当前拟合第一主峰结合能初值
        cand_be = None
        for k, sp in self.ui.dynamic_spinboxes.items():
            if k.endswith("_pos"):
                cand_be = sp.value()
                break

        dlg = AugerParameterDialog(current_be=cand_be, parent=self)
        dlg.exec()

    def on_peak_dragged(self, param_id, new_val):
        self.update_region()

    # ==========================================================================
    # 状态更新与能区调度
    # ==========================================================================
    def rebuild_active_system(self):
        if not self.active_selection:
            self.ui.set_banner("<b>当前状态:</b> 未选择拟合元素组分（展示完整数据全谱）。请点击上方【打开元素周期表】选择分峰元素。", is_active=False)
            self.ui.btn_fit.setEnabled(False)
            self.ui.btn_fit.setToolTip("请先在上方打开元素周期表勾选拟合元素与化学态！")
            self.ui.rebuild_parameter_cards({})

            if self.raw_x is not None and len(self.raw_x) > 0:
                self.reset_to_full_range()
            else:
                self.update_region()
            return

        self.ui.btn_fit.setEnabled(True)
        self.ui.btn_fit.setToolTip("")

        info_parts, min_list, max_list = [], [], []
        for sym, keys in self.active_selection.items():
            mod = ALL_ELEMENT_MODULES.get(sym)
            if not mod: continue
            names = [mod.SPECIES_DEFINITIONS[k]["name"] for k in keys if k in mod.SPECIES_DEFINITIONS]
            info_parts.append(f"<b>【{sym}】</b> {', '.join(names)}")
            d_min, d_max = mod.DEFAULT_RANGE
            min_list.append(d_min)
            max_list.append(d_max)

        self.ui.set_banner("<b>当前分析组分与化学态:</b> " + " &nbsp;|&nbsp; ".join(info_parts), is_active=True)

        if min_list and max_list:
            self.ui.spin_range_min.blockSignals(True)
            self.ui.spin_range_max.blockSignals(True)
            self.ui.spin_range_min.setValue(min(min_list))
            self.ui.spin_range_max.setValue(max(max_list))
            self.ui.spin_range_min.blockSignals(False)
            self.ui.spin_range_max.blockSignals(False)

        self.ui.rebuild_parameter_cards(self.active_selection)
        self.update_region()

    def reset_to_full_range(self):
        if self.raw_x is None or len(self.raw_x) == 0: return
        d_min = float(np.floor(np.min(self.raw_x)))
        d_max = float(np.ceil(np.max(self.raw_x)))
        self.ui.spin_range_min.blockSignals(True)
        self.ui.spin_range_max.blockSignals(True)
        self.ui.spin_range_min.setValue(d_min)
        self.ui.spin_range_max.setValue(d_max)
        self.ui.spin_range_min.blockSignals(False)
        self.ui.spin_range_max.blockSignals(False)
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
        self.ui.spin_range_min.setRange(min(0.0, d_min - 50.0), max(1500.0, d_max + 50.0))
        self.ui.spin_range_max.setRange(min(0.0, d_min - 50.0), max(1500.0, d_max + 50.0))

        cur_min = self.ui.spin_range_min.value()
        cur_max = self.ui.spin_range_max.value()
        if (not self.active_selection) or (d_min > cur_max or d_max < cur_min):
            self.reset_to_full_range()

        self.custom_bg_anchors.clear()
        self.update_region()

    def update_region(self):
        if self.raw_x is None: return
        min_be, max_be = self.ui.spin_range_min.value(), self.ui.spin_range_max.value()
        mask = (self.raw_x >= min_be) & (self.raw_x <= max_be)
        self.fit_x = np.asarray(self.raw_x[mask], dtype=np.float64)
        self.fit_y = np.asarray(self.raw_y[mask], dtype=np.float64)

        if len(self.fit_x) > 5:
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

        if self.fit_x is None or len(self.fit_x) < 10: return

        try:
            selected_shape = self.ui.combo_line_shape.currentText()
            bg_mode_text = self.ui.combo_bg_mode.currentText()
            param_vals = self.ui.get_parameter_values()
            shift = self.ui.spin_charge_shift.value()
            selected_algo = self.ui.combo_algorithm.currentData()

            res = execute_xps_fit(
                self.fit_x, self.fit_y, self.fit_bg,
                self.active_selection, param_vals,
                line_shape_name=selected_shape,
                bg_mode_name=bg_mode_text,
                charge_shift=shift,
                algorithm=selected_algo
            )

            self.last_fit_context = res["fit_context"]

            self.ui.render_fit_results(
                self.fit_x, self.fit_y, self.fit_bg,
                res["y_total"], res["peaks_plot"], res["legend_handles"],
                res["residuals"], res["r_squared"], res["red_chi_squared"]
            )
            self.ui.result_text.setText(res["report_text"])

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