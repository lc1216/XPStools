"""
xps_ui_panel.py - XPS 视图与 UI 交互面板组件 (日志弹窗控件化·参数微调扩展放大版)
改进重点:
1. 将原占地巨大的底部日志文本框改为独立的 "📋 查看详细拟合日志 / 物理报告" 按钮，
   点击弹出独立的 LogDialog 弹窗，支持全屏预览与一键复制；
2. 释放出的所有纵向空间全部给予第 4 区参数微调卡片 (param_scroll)，大幅增加高度与可视范围；
3. 调大峰位/峰宽调节框的字体、高度与内边距，提升手动微调的视觉与交互体验。
"""
import numpy as np
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QComboBox,
    QDoubleSpinBox, QSpinBox, QGroupBox, QTextEdit,
    QScrollArea, QLabel, QSizePolicy, QCheckBox, QDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

# 全局字体支持
plt.rcParams['font.sans-serif'] = [
    'Microsoft YaHei', 'SimHei', 'PingFang SC', 'Source Han Sans CN',
    'Noto Sans CJK SC', 'DejaVu Sans', 'Arial'
]
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['mathtext.fontset'] = 'stix'

from xps_database import ALL_ELEMENT_MODULES
from xps_line_shapes import AVAILABLE_LINE_SHAPES, DEFAULT_LINE_SHAPE_NAME
from xps_backgrounds import AVAILABLE_BACKGROUND_MODES


# ==============================================================================
# 0. 独立的专业日志查看器弹窗 (Log Dialog)
# ==============================================================================
class XPSLogDialog(QDialog):
    def __init__(self, log_content="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("XPS 拟合运算日志与物理参数综合报告")
        self.resize(750, 600)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title_lbl = QLabel("**📋 XPS 详细分析报告与拟合日志 (Log Viewer)**")
        title_lbl.setStyleSheet("font-size: 13px; color: #0f766e;")
        layout.addWidget(title_lbl)

        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setFontFamily("Consolas, Courier New, 微软雅黑")
        self.text_edit.setStyleSheet("""
            QTextEdit {
                background-color: #f8fafc;
                color: #0f172a;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                line-height: 1.4;
            }
        """)
        self.text_edit.setText(log_content)
        layout.addWidget(self.text_edit)

        btn_box = QHBoxLayout()
        self.btn_copy = QPushButton("📋 复制全部日志到剪贴板")
        self.btn_copy.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 7px 15px; border-radius: 4px;")
        self.btn_copy.clicked.connect(self.copy_log)

        btn_close = QPushButton("关闭")
        btn_close.setStyleSheet("padding: 7px 15px;")
        btn_close.clicked.connect(self.accept)

        btn_box.addWidget(self.btn_copy)
        btn_box.addStretch()
        btn_box.addWidget(btn_close)
        layout.addLayout(btn_box)

    def set_log_text(self, text):
        self.text_edit.setText(text)

    def copy_log(self):
        from PyQt6.QtWidgets import QApplication
        QApplication.clipboard().setText(self.text_edit.toPlainText())
        self.btn_copy.setText("✓ 已复制到剪贴板！")


# ==============================================================================
# 1. XPS 主操作面板组件
# ==============================================================================
class XPSMainPanel(QWidget):
    peak_param_dragged = pyqtSignal(str, float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.dynamic_spinboxes = {}
        self.dynamic_fix_checkboxes = {}
        self.drag_handles = []
        self.active_drag_target = None
        self.current_log_text = "尚未执行拟合运算。点击【开始高精度拟合】后可在此查看完整报告。"
        self.init_panel_ui()

    def init_panel_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(12)

        # ====================== 左侧控制面板 ======================
        left_panel = QVBoxLayout()
        left_panel.setSpacing(8)

        # 第 1 步：数据加载、工程存取与电荷校正
        file_group = QGroupBox("1. 数据加载与方案存取")
        file_layout = QVBoxLayout()
        file_layout.setSpacing(5)

        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("读取数据 (.xlsx/.txt/.csv)")
        self.btn_load.setStyleSheet("font-weight: bold;")
        self.btn_paste = QPushButton("粘贴剪贴板")
        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_paste)
        file_layout.addLayout(btn_layout)

        session_btn_layout = QHBoxLayout()
        self.btn_save_session = QPushButton("💾 保存方案 (.json)")
        self.btn_load_session = QPushButton("📂 恢复方案 (.json)")
        session_btn_layout.addWidget(self.btn_save_session)
        session_btn_layout.addWidget(self.btn_load_session)
        file_layout.addLayout(session_btn_layout)

        self.combo_dataset = QComboBox()
        self.combo_dataset.addItem("等待加载数据...")
        file_layout.addWidget(self.combo_dataset)

        charge_box = QHBoxLayout()
        lbl_charge = QLabel("电荷校正 ΔBE (eV):")
        lbl_charge.setStyleSheet("font-size: 12px; font-weight: bold; color: #b45309;")
        
        self.spin_charge_shift = QDoubleSpinBox()
        self.spin_charge_shift.setRange(-50.0, 50.0)
        self.spin_charge_shift.setSingleStep(0.05)
        self.spin_charge_shift.setValue(0.00)
        self.spin_charge_shift.setDecimals(2)

        self.btn_c1s_calib = QPushButton("⚡ C 1s 定标")
        self.btn_c1s_calib.setStyleSheet("background-color: #f59e0b; color: white; font-weight: bold; padding: 3px 8px; border-radius: 3px;")

        charge_box.addWidget(lbl_charge)
        charge_box.addWidget(self.spin_charge_shift)
        charge_box.addWidget(self.btn_c1s_calib)
        file_layout.addLayout(charge_box)

        file_group.setLayout(file_layout)
        left_panel.addWidget(file_group, stretch=0)

        # 第 2 步：元素选择
        elem_group = QGroupBox("2. 拟合元素与化学态选择")
        elem_layout = QVBoxLayout()
        self.btn_open_ptable = QPushButton("🔍 打开元素周期表选择拟合组分")
        self.btn_open_ptable.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 8px; border-radius: 4px; font-size: 13px;")
        elem_layout.addWidget(self.btn_open_ptable)
        elem_group.setLayout(elem_layout)
        left_panel.addWidget(elem_group, stretch=0)

        # 第 3 步：区间、背景与交互调峰
        region_group = QGroupBox("3. 区间、非弹性背景与交互调峰")
        region_layout = QVBoxLayout()
        region_layout.setSpacing(4)

        range_ctrl_layout = QHBoxLayout()
        self.btn_full_range = QPushButton("🔍 显示完整全谱")
        self.btn_full_range.setStyleSheet("font-size: 11px; font-weight: bold; padding: 3px 8px; background-color: #0284c7; color: white; border-radius: 3px;")
        
        self.btn_toggle_drag = QPushButton("🖐 开启图上调峰")
        self.btn_toggle_drag.setCheckable(True)
        self.btn_toggle_drag.setStyleSheet("font-size: 11px; font-weight: bold; padding: 3px 8px; background-color: #475569; color: white; border-radius: 3px;")
        self.btn_toggle_drag.toggled.connect(self.on_drag_mode_toggled)

        range_ctrl_layout.addWidget(self.btn_full_range)
        range_ctrl_layout.addWidget(self.btn_toggle_drag)
        region_layout.addLayout(range_ctrl_layout)

        def make_row(label_text, widget):
            h_box = QHBoxLayout()
            lbl = QLabel(label_text)
            lbl.setFixedWidth(105)
            h_box.addWidget(lbl)
            h_box.addWidget(widget)
            return h_box

        self.spin_range_min = QDoubleSpinBox()
        self.spin_range_min.setRange(0.0, 1500.0)
        self.spin_range_min.setDecimals(2)
        region_layout.addLayout(make_row("Min BE (eV):", self.spin_range_min))

        self.spin_range_max = QDoubleSpinBox()
        self.spin_range_max.setRange(0.0, 1500.0)
        self.spin_range_max.setDecimals(2)
        region_layout.addLayout(make_row("Max BE (eV):", self.spin_range_max))

        self.combo_line_shape = QComboBox()
        self.combo_line_shape.addItems(list(AVAILABLE_LINE_SHAPES.keys()))
        self.combo_line_shape.setCurrentText(DEFAULT_LINE_SHAPE_NAME)
        region_layout.addLayout(make_row("分峰线型:", self.combo_line_shape))

        self.combo_bg_mode = QComboBox()
        for k in sorted(AVAILABLE_BACKGROUND_MODES.keys()):
            self.combo_bg_mode.addItem(AVAILABLE_BACKGROUND_MODES[k][0])
        region_layout.addLayout(make_row("背景扣除模式:", self.combo_bg_mode))

        self.spin_bg_window = QSpinBox()
        self.spin_bg_window.setRange(1, 25)
        self.spin_bg_window.setValue(7)
        region_layout.addLayout(make_row("端点平滑点数:", self.spin_bg_window))

        self.spin_bg_offset = QDoubleSpinBox()
        self.spin_bg_offset.setRange(-100000.0, 100000.0)
        self.spin_bg_offset.setSingleStep(10.0)
        self.spin_bg_offset.setValue(0.0)
        region_layout.addLayout(make_row("背景上下平移:", self.spin_bg_offset))

        bg_btn_box = QHBoxLayout()
        self.btn_pick_anchor = QPushButton("🖱 开启图上点选")
        self.btn_pick_anchor.setCheckable(True)
        self.btn_pick_anchor.setEnabled(False)
        self.btn_pick_anchor.setStyleSheet("font-size: 11px; padding: 4px;")

        self.btn_clear_anchors = QPushButton("清空锚点")
        self.btn_clear_anchors.setEnabled(False)
        self.btn_clear_anchors.setStyleSheet("font-size: 11px; padding: 4px;")
        bg_btn_box.addWidget(self.btn_pick_anchor)
        bg_btn_box.addWidget(self.btn_clear_anchors)
        region_layout.addLayout(bg_btn_box)

        self.lbl_anchor_status = QLabel("模式: 自动寻找鞍点双阶梯非弹性散射")
        self.lbl_anchor_status.setStyleSheet("font-size: 11px; color: #0f766e; font-weight: bold;")
        region_layout.addWidget(self.lbl_anchor_status)

        region_group.setLayout(region_layout)
        left_panel.addWidget(region_group, stretch=0)

        # 第 4 步：动态参数微调卡片 (大幅放大！占据大部分剩余视窗高度)
        param_outer_group = QGroupBox("4. 峰位与半峰宽手动精确微调区 (可锁定参数)")
        param_outer_layout = QVBoxLayout()
        param_outer_layout.setContentsMargins(4, 6, 4, 6)

        self.param_scroll = QScrollArea()
        self.param_scroll.setWidgetResizable(True)
        self.param_scroll.setMinimumHeight(240)  # 设定宽裕的基础高度
        self.param_scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                background-color: #ffffff;
            }
        """)
        self.param_container = QWidget()
        self.param_layout = QVBoxLayout(self.param_container)
        self.param_layout.setContentsMargins(6, 6, 6, 6)
        self.param_layout.setSpacing(8)
        self.param_scroll.setWidget(self.param_container)

        param_outer_layout.addWidget(self.param_scroll)
        param_outer_group.setLayout(param_outer_layout)
        left_panel.addWidget(param_outer_group, stretch=1)  # stretch=1 吸收大部分纵向拓展空间

        # 第 5 步：运算与高级分析 (移除冗长文本框，采用紧凑现代按钮)
        fit_group = QGroupBox("5. 执行运算与高级分析")
        fit_layout = QVBoxLayout()
        fit_layout.setSpacing(6)

        algo_box = QHBoxLayout()
        lbl_algo = QLabel("拟合算法:")
        lbl_algo.setStyleSheet("font-weight: bold; color: #0369a1;")
        self.combo_algorithm = QComboBox()
        self.combo_algorithm.addItem("局部梯度优化 (Trust Region / LM)", "curve_fit")
        self.combo_algorithm.addItem("全局启发式进化 (Differential Evolution)", "differential_evolution")
        self.combo_algorithm.addItem("全局探索 + 局部精修 (Hybrid DE+LM)", "hybrid_de_lm")
        algo_box.addWidget(lbl_algo)
        algo_box.addWidget(self.combo_algorithm)
        fit_layout.addLayout(algo_box)

        self.btn_fit = QPushButton("开始高精度拟合")
        self.btn_fit.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 9px; border-radius: 4px; font-size: 13px;")

        tool_btn_layout = QHBoxLayout()
        self.btn_export = QPushButton("导出拟合数据 / 物理报告")
        self.btn_export.setStyleSheet("background-color: #059669; color: white; font-weight: bold; padding: 7px; border-radius: 4px;")

        self.btn_auger_calc = QPushButton("⚛ 俄歇参数计算器")
        self.btn_auger_calc.setStyleSheet("background-color: #7c3aed; color: white; font-weight: bold; padding: 7px; border-radius: 4px;")
        tool_btn_layout.addWidget(self.btn_export)
        tool_btn_layout.addWidget(self.btn_auger_calc)

        # 核心改造: 用现代按钮取代原来塞满屏幕的 QTextEdit
        self.btn_show_log = QPushButton("📋 查看详细拟合日志 / 物理报告")
        self.btn_show_log.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #0f766e;
                font-weight: bold;
                padding: 7px;
                border: 1px solid #99f6e4;
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #ccfbf1;
            }
        """)
        self.btn_show_log.clicked.connect(self.open_log_dialog)

        fit_layout.addWidget(self.btn_fit)
        fit_layout.addLayout(tool_btn_layout)
        fit_layout.addWidget(self.btn_show_log)
        fit_group.setLayout(fit_layout)
        left_panel.addWidget(fit_group, stretch=0)

        left_widget = QWidget()
        left_widget.setLayout(left_panel)
        left_widget.setFixedWidth(415)
        main_layout.addWidget(left_widget, stretch=0)

        # ====================== 右侧图谱展示区 ======================
        right_panel = QVBoxLayout()

        self.banner_info = QLabel()
        self.banner_info.setFixedHeight(36)
        self.banner_info.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        self.banner_info.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.banner_info.setStyleSheet("""
            QLabel {
                background-color: #f8fafc;
                color: #0369a1;
                font-size: 12px;
                padding: 4px 12px;
                border: 1px solid #bae6fd;
                border-radius: 4px;
            }
        """)
        right_panel.addWidget(self.banner_info, stretch=0)

        self.figure, (self.ax_main, self.ax_res) = plt.subplots(
            2, 1, figsize=(7.5, 5.8), dpi=100,
            gridspec_kw={'height_ratios': [4, 1.2], 'hspace': 0.08},
            sharex=True
        )
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        self.canvas.mpl_connect('button_press_event', self.on_mouse_press)
        self.canvas.mpl_connect('motion_notify_event', self.on_mouse_motion)
        self.canvas.mpl_connect('button_release_event', self.on_mouse_release)

        right_panel.addWidget(self.canvas, stretch=1)

        right_widget = QWidget()
        right_widget.setLayout(right_panel)
        main_layout.addWidget(right_widget, stretch=1)

    # ==========================================================================
    # 动态参数卡片构建 (调大视觉输入框、间隙和高度)
    # ==========================================================================
    def rebuild_parameter_cards(self, active_selection):
        self.dynamic_spinboxes.clear()
        self.dynamic_fix_checkboxes.clear()

        while self.param_layout.count():
            item = self.param_layout.takeAt(0)
            widget = item.widget()
            if widget: widget.deleteLater()

        for sym, keys in active_selection.items():
            mod = ALL_ELEMENT_MODULES.get(sym)
            if not mod: continue
            for key in keys:
                if key not in mod.SPECIES_DEFINITIONS: continue
                spec = mod.SPECIES_DEFINITIONS[key]
                grp = QGroupBox(f"{sym} - {spec['name']}")
                grp.setStyleSheet("""
                    QGroupBox {
                        font-weight: bold;
                        border: 1px solid #94a3b8;
                        border-radius: 5px;
                        margin-top: 8px;
                        padding-top: 10px;
                        background-color: #fafafa;
                    }
                    QGroupBox::title {
                        subcontrol-origin: margin;
                        left: 10px;
                        padding: 0 4px;
                    }
                """)
                vbox = QVBoxLayout()
                vbox.setSpacing(7)

                for p in spec.get("params", []):
                    row_box = QHBoxLayout()
                    lbl = QLabel(p["label"])
                    lbl.setMinimumWidth(150)
                    lbl.setStyleSheet("font-size: 12px; color: #1e293b;")

                    sp = QDoubleSpinBox()
                    sp.setRange(p["min"], p["max"])
                    sp.setSingleStep(p.get("step", 0.05))
                    sp.setValue(p["val"])
                    sp.setDecimals(2)
                    sp.setMinimumHeight(28)  # 调高输入框，更易点击
                    sp.setStyleSheet("font-size: 12px; font-weight: bold; padding: 2px 4px;")

                    full_param_key = f"{sym}_{key}_{p['id']}"

                    chk_fix = QCheckBox("锁定")
                    chk_fix.setToolTip(f"勾选后，拟合时将该参数严格固定为此数值 ({p['label']})")
                    chk_fix.setStyleSheet("font-size: 11px; color: #b45309; font-weight: bold; margin-left: 4px;")

                    def make_fix_toggle_callback(spin_box):
                        return lambda checked: spin_box.setStyleSheet(
                            "background-color: #fef3c7; color: #92400e; font-weight: bold; font-size: 12px; padding: 2px 4px;"
                            if checked else "font-size: 12px; font-weight: bold; padding: 2px 4px;"
                        )
                    chk_fix.toggled.connect(make_fix_toggle_callback(sp))

                    row_box.addWidget(lbl)
                    row_box.addWidget(sp, stretch=1)
                    row_box.addWidget(chk_fix)
                    vbox.addLayout(row_box)

                    self.dynamic_spinboxes[full_param_key] = sp
                    self.dynamic_fix_checkboxes[full_param_key] = chk_fix

                grp.setLayout(vbox)
                self.param_layout.addWidget(grp)

        self.param_layout.addStretch()

    def get_parameter_values(self):
        return {k: sp.value() for k, sp in self.dynamic_spinboxes.items()}

    def get_fixed_flags(self):
        return {k: chk.isChecked() for k, chk in self.dynamic_fix_checkboxes.items()}

    def set_parameter_values(self, val_dict):
        for k, val in val_dict.items():
            if k in self.dynamic_spinboxes:
                self.dynamic_spinboxes[k].blockSignals(True)
                self.dynamic_spinboxes[k].setValue(float(val))
                self.dynamic_spinboxes[k].blockSignals(False)

    def set_fixed_flags(self, fix_dict):
        for k, is_fixed in fix_dict.items():
            if k in self.dynamic_fix_checkboxes:
                self.dynamic_fix_checkboxes[k].setChecked(bool(is_fixed))

    # ==========================================================================
    # 日志弹窗接口
    # ==========================================================================
    def open_log_dialog(self):
        dlg = XPSLogDialog(self.current_log_text, parent=self)
        dlg.exec()

    def set_log_text(self, text):
        """兼容主程序更新日志文本"""
        self.current_log_text = text

    # ==========================================================================
    # 图上交互式拖拽峰位与峰宽
    # ==========================================================================
    def on_drag_mode_toggled(self, checked):
        if checked:
            self.btn_toggle_drag.setStyleSheet("font-size: 11px; font-weight: bold; padding: 3px 8px; background-color: #ea580c; color: white; border-radius: 3px;")
            self.btn_toggle_drag.setText("🔴 调峰中 (图上拖拽圆点/方块)")
        else:
            self.btn_toggle_drag.setStyleSheet("font-size: 11px; font-weight: bold; padding: 3px 8px; background-color: #475569; color: white; border-radius: 3px;")
            self.btn_toggle_drag.setText("🖐 开启图上调峰")
        self.canvas.draw()

    def render_drag_handles(self, fit_x, fit_y):
        self.drag_handles.clear()
        if not self.btn_toggle_drag.isChecked() or not self.dynamic_spinboxes:
            return

        y_max = float(np.max(fit_y)) if fit_y is not None and len(fit_y) > 0 else 1000.0

        for key, sp_pos in self.dynamic_spinboxes.items():
            if not key.endswith("_pos"): continue
            prefix = key[:-4]
            fwhm_key = prefix + "_fwhm"
            pos_val = float(sp_pos.value())
            fwhm_val = float(self.dynamic_spinboxes[fwhm_key].value()) if fwhm_key in self.dynamic_spinboxes else 1.20

            y_handle = y_max * 0.75

            dot_pos = self.ax_main.scatter(
                [pos_val], [y_handle], color='#e11d48', s=70, marker='o',
                zorder=7, edgecolors='white', linewidth=1.5
            )
            line_pos = self.ax_main.axvline(pos_val, color='#e11d48', linestyle=':', alpha=0.5, zorder=6)

            half_x = pos_val - (fwhm_val / 2.0)
            dot_fwhm = self.ax_main.scatter(
                [half_x], [y_handle * 0.5], color='#2563eb', s=55, marker='s',
                zorder=7, edgecolors='white', linewidth=1.5
            )

            self.drag_handles.append({
                "type": "pos", "param_id": key, "x": pos_val, "y": y_handle,
                "fwhm_key": fwhm_key, "artist_dot": dot_pos, "artist_line": line_pos
            })
            self.drag_handles.append({
                "type": "fwhm", "param_id": fwhm_key, "pos_key": key,
                "x": half_x, "y": y_handle * 0.5, "artist_dot": dot_fwhm, "artist_line": None
            })

    def on_mouse_press(self, event):
        if not self.btn_toggle_drag.isChecked() or event.inaxes != self.ax_main:
            return
        if event.button != 1 or event.xdata is None or event.ydata is None:
            return

        x_c = float(event.xdata)
        x_span = abs(self.ax_main.get_xlim()[0] - self.ax_main.get_xlim()[1])
        tol_x = x_span * 0.025

        for handle in self.drag_handles:
            if abs(handle["x"] - x_c) < tol_x:
                self.active_drag_target = handle
                break

    def on_mouse_motion(self, event):
        if self.active_drag_target is None or event.inaxes != self.ax_main:
            return
        if event.xdata is None: return

        x_now = float(event.xdata)
        target = self.active_drag_target

        if target["type"] == "pos":
            sp = self.dynamic_spinboxes.get(target["param_id"])
            if sp:
                new_pos = np.clip(x_now, sp.minimum(), sp.maximum())
                sp.setValue(new_pos)
                self.peak_param_dragged.emit(target["param_id"], new_pos)
        elif target["type"] == "fwhm":
            pos_sp = self.dynamic_spinboxes.get(target["pos_key"])
            fwhm_sp = self.dynamic_spinboxes.get(target["param_id"])
            if pos_sp and fwhm_sp:
                cur_pos = pos_sp.value()
                new_fwhm = abs(cur_pos - x_now) * 2.0
                new_fwhm = np.clip(new_fwhm, fwhm_sp.minimum(), fwhm_sp.maximum())
                fwhm_sp.setValue(new_fwhm)
                self.peak_param_dragged.emit(target["param_id"], new_fwhm)

    def on_mouse_release(self, event):
        self.active_drag_target = None

    # ==========================================================================
    # 渲染接口 (纯文本防乱码指标徽章)
    # ==========================================================================
    def render_preview(self, fit_x, fit_y, fit_bg, custom_anchors, is_full_spectrum, show_anchors=False):
        self.ax_main.clear()
        self.ax_res.clear()

        curve_color = '#0284c7' if is_full_spectrum else '#888888'
        curve_label = 'Raw Data (Full Spectrum)' if is_full_spectrum else 'Raw Data'

        self.ax_main.plot(fit_x, fit_y, color=curve_color, linewidth=1.2, alpha=0.85, label=curve_label)
        if fit_bg is not None and len(fit_bg) == len(fit_x):
            self.ax_main.plot(fit_x, fit_bg, color='#f59e0b', linestyle='--', linewidth=1.8, label='Background')

        if show_anchors and custom_anchors:
            ax_x = [pt[0] for pt in custom_anchors]
            ax_y = [pt[1] for pt in custom_anchors]
            self.ax_main.scatter(ax_x, ax_y, color='#e11d48', s=45, marker='D', zorder=6, label='BG Anchors')

        self.render_drag_handles(fit_x, fit_y)

        self.ax_main.set_ylabel('Intensity (a.u.)', fontsize=11, fontweight='bold')
        self.ax_main.set_yticks([])
        self.ax_main.legend(frameon=False, loc='upper left')

        self.ax_res.axhline(0, color='#94a3b8', linestyle=':', linewidth=1.0)
        self.ax_res.set_ylabel('Δy (Res.)', fontsize=9.5, fontweight='bold')
        self.ax_res.set_xlabel('Binding Energy (eV)', fontsize=11, fontweight='bold')
        self.ax_main.tick_params(labelbottom=False)

        if fit_x is not None and len(fit_x) > 1:
            x_min, x_max = float(np.min(fit_x)), float(np.max(fit_x))
            if x_max > x_min:
                self.ax_main.set_xlim(x_max, x_min)

        self.ax_res.set_ylim(-1.0, 1.0)
        self.ax_res.set_yticks([0])

        for spine in list(self.ax_main.spines.values()) + list(self.ax_res.spines.values()):
            spine.set_linewidth(1.3)

        self.figure.subplots_adjust(left=0.10, right=0.96, top=0.96, bottom=0.10, hspace=0.08)
        self.canvas.draw()

    def render_fit_results(self, fit_x, fit_y, fit_bg, y_total, peaks_plot, legend_handles,
                           residuals, r_squared, red_chi_squared):
        self.ax_main.clear()
        self.ax_res.clear()

        self.ax_main.plot(fit_x, fit_y, color='#94a3b8', linewidth=1.2, zorder=1)
        self.ax_main.plot(fit_x, fit_bg, color='#eab308', linewidth=1.5, zorder=2)
        self.ax_main.plot(fit_x, y_total, color='#0f766e', linewidth=2.0, zorder=3)

        for y_peak_abs, edge_c, fill_c in peaks_plot:
            self.ax_main.plot(fit_x, y_peak_abs, color=edge_c, linewidth=1.0, zorder=4)
            self.ax_main.fill_between(fit_x, fit_bg, y_peak_abs, color=fill_c, alpha=0.5, zorder=3)

        self.render_drag_handles(fit_x, fit_y)

        self.ax_main.legend(handles=legend_handles, loc='upper left', frameon=False, fontsize=9.5)
        self.ax_main.set_ylabel('Intensity (a.u.)', fontsize=11, fontweight='bold')
        self.ax_main.set_yticks([])
        self.ax_main.tick_params(labelbottom=False)

        # 纯文本格式输出右上角统计指标，杜绝反斜杠乱码
        stat_badge = f"R² = {r_squared:.5f}\nReduced χ² = {red_chi_squared:.3f}"
        self.ax_main.text(
            0.98, 0.95, stat_badge, transform=self.ax_main.transAxes,
            fontsize=10.0, fontweight='bold', color='#1e293b',
            verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round,pad=0.45', facecolor='#f8fafc', edgecolor='#cbd5e1', alpha=0.92)
        )

        self.ax_res.axhline(0, color='#64748b', linestyle='--', linewidth=1.1, zorder=1)
        self.ax_res.plot(fit_x, residuals, color='#0284c7', linewidth=1.1, zorder=2)
        self.ax_res.fill_between(fit_x, 0, residuals, color='#38bdf8', alpha=0.35, zorder=1)

        self.ax_res.set_ylabel('Residuals', fontsize=9.5, fontweight='bold')
        self.ax_res.set_xlabel('Binding Energy (eV)', fontsize=11, fontweight='bold')

        if fit_x is not None and len(fit_x) > 1:
            x_min, x_max = float(np.min(fit_x)), float(np.max(fit_x))
            if x_max > x_min:
                self.ax_main.set_xlim(x_max, x_min)

        if residuals is not None and len(residuals) > 0:
            res_max = float(np.max(np.abs(residuals)))
            res_max = max(res_max * 1.25, 1e-4)
            self.ax_res.set_ylim(-res_max, res_max)

        for spine in list(self.ax_main.spines.values()) + list(self.ax_res.spines.values()):
            spine.set_linewidth(1.3)

        self.figure.subplots_adjust(left=0.10, right=0.96, top=0.96, bottom=0.10, hspace=0.08)
        self.canvas.draw()

    def set_banner(self, text, is_active=True):
        if is_active:
            self.banner_info.setStyleSheet("""
                QLabel {
                    background-color: #f0fdf4;
                    color: #166534;
                    font-size: 12px;
                    padding: 4px 12px;
                    border: 1px solid #bbf7d0;
                    border-radius: 4px;
                }
            """)
        else:
            self.banner_info.setStyleSheet("""
                QLabel {
                    background-color: #f8fafc;
                    color: #0369a1;
                    font-size: 12px;
                    padding: 4px 12px;
                    border: 1px solid #bae6fd;
                    border-radius: 4px;
                }
            """)
        self.banner_info.setText(text)