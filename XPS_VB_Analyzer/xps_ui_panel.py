"""
xps_ui_panel.py - XPS 视图与 UI 交互面板组件 (消除 tight_layout 警告·固定边距稳定排版)
"""
import numpy as np
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QComboBox,
    QDoubleSpinBox, QSpinBox, QGroupBox, QFormLayout, QTextEdit,
    QScrollArea, QLabel, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

# 全局中文字体支持
plt.rcParams['font.sans-serif'] = [
    'Microsoft YaHei', 'SimHei', 'PingFang SC', 'Source Han Sans CN',
    'Noto Sans CJK SC', 'DejaVu Sans', 'Arial'
]
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['mathtext.fontset'] = 'stix'

from xps_database import ALL_ELEMENT_MODULES
from xps_line_shapes import AVAILABLE_LINE_SHAPES, DEFAULT_LINE_SHAPE_NAME
from xps_backgrounds import AVAILABLE_BACKGROUND_MODES


class XPSMainPanel(QWidget):
    # 信号：图上拖拽更新参数 (param_key, new_value)
    peak_param_dragged = pyqtSignal(str, float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.dynamic_spinboxes = {}
        self.drag_handles = []       # 存储画布上的可拖拽交互句柄
        self.active_drag_target = None
        self.init_panel_ui()

    def init_panel_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(12)

        # ====================== 左侧控制面板 ======================
        left_panel = QVBoxLayout()

        # 第 1 步：数据加载、工程存取与电荷校正
        file_group = QGroupBox("1. 数据加载与方案存取")
        file_layout = QVBoxLayout()
        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("读取数据 (.xlsx/.txt/.csv)")
        self.btn_load.setStyleSheet("font-weight: bold;")
        self.btn_paste = QPushButton("粘贴剪贴板")
        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_paste)
        file_layout.addLayout(btn_layout)

        # 拟合工程方案存取按钮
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
        left_panel.addWidget(file_group)

        # 第 2 步：元素周期表选择组分
        elem_group = QGroupBox("2. 拟合元素与化学态选择")
        elem_layout = QVBoxLayout()
        self.btn_open_ptable = QPushButton("🔍 打开元素周期表选择拟合组分")
        self.btn_open_ptable.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 10px; border-radius: 4px; font-size: 13px;")
        elem_layout.addWidget(self.btn_open_ptable)
        elem_group.setLayout(elem_layout)
        left_panel.addWidget(elem_group)

        # 第 3 步：区间、背景与交互调峰
        region_group = QGroupBox("3. 区间、非弹性背景与交互调峰")
        region_layout = QFormLayout()

        range_ctrl_layout = QHBoxLayout()
        self.btn_full_range = QPushButton("🔍 显示完整全谱")
        self.btn_full_range.setStyleSheet("font-size: 11px; font-weight: bold; padding: 3px 8px; background-color: #0284c7; color: white; border-radius: 3px;")
        
        self.btn_toggle_drag = QPushButton("🖐 开启图上调峰")
        self.btn_toggle_drag.setCheckable(True)
        self.btn_toggle_drag.setStyleSheet("font-size: 11px; font-weight: bold; padding: 3px 8px; background-color: #475569; color: white; border-radius: 3px;")
        self.btn_toggle_drag.toggled.connect(self.on_drag_mode_toggled)

        range_ctrl_layout.addWidget(self.btn_full_range)
        range_ctrl_layout.addWidget(self.btn_toggle_drag)

        self.spin_range_min = QDoubleSpinBox()
        self.spin_range_min.setRange(0.0, 1500.0)
        self.spin_range_min.setDecimals(2)

        self.spin_range_max = QDoubleSpinBox()
        self.spin_range_max.setRange(0.0, 1500.0)
        self.spin_range_max.setDecimals(2)

        self.combo_line_shape = QComboBox()
        self.combo_line_shape.addItems(list(AVAILABLE_LINE_SHAPES.keys()))
        self.combo_line_shape.setCurrentText(DEFAULT_LINE_SHAPE_NAME)

        self.combo_bg_mode = QComboBox()
        for k in sorted(AVAILABLE_BACKGROUND_MODES.keys()):
            self.combo_bg_mode.addItem(AVAILABLE_BACKGROUND_MODES[k][0])

        self.spin_bg_window = QSpinBox()
        self.spin_bg_window.setRange(1, 25)
        self.spin_bg_window.setValue(7)

        self.spin_bg_offset = QDoubleSpinBox()
        self.spin_bg_offset.setRange(-100000.0, 100000.0)
        self.spin_bg_offset.setSingleStep(10.0)
        self.spin_bg_offset.setValue(0.0)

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

        self.lbl_anchor_status = QLabel("模式: 自动寻找鞍点双阶梯非弹性散射")
        self.lbl_anchor_status.setStyleSheet("font-size: 11px; color: #0f766e; font-weight: bold;")

        region_layout.addRow("快捷调控:", range_ctrl_layout)
        region_layout.addRow("Min BE (eV):", self.spin_range_min)
        region_layout.addRow("Max BE (eV):", self.spin_range_max)
        region_layout.addRow("分峰线型:", self.combo_line_shape)
        region_layout.addRow("背景扣除模式:", self.combo_bg_mode)
        region_layout.addRow("端点平滑点数:", self.spin_bg_window)
        region_layout.addRow("背景上下平移:", self.spin_bg_offset)
        region_layout.addRow(bg_btn_box)
        region_layout.addRow(self.lbl_anchor_status)
        region_group.setLayout(region_layout)
        left_panel.addWidget(region_group)

        # 第 4 步：动态参数微调卡片
        self.param_scroll = QScrollArea()
        self.param_scroll.setWidgetResizable(True)
        self.param_container = QWidget()
        self.param_layout = QVBoxLayout(self.param_container)
        self.param_layout.setContentsMargins(0, 0, 0, 0)
        self.param_scroll.setWidget(self.param_container)
        left_panel.addWidget(self.param_scroll)

        # 第 5 步：算法求解与特色科研工具
        fit_group = QGroupBox("5. 执行运算与高级分析")
        fit_layout = QVBoxLayout()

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
        self.btn_fit.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 9px; border-radius: 4px;")

        tool_btn_layout = QHBoxLayout()
        self.btn_export = QPushButton("导出拟合数据 / 物理报告")
        self.btn_export.setStyleSheet("background-color: #059669; color: white; font-weight: bold; padding: 8px; border-radius: 4px;")

        self.btn_auger_calc = QPushButton("⚛ 俄歇参数计算器")
        self.btn_auger_calc.setStyleSheet("background-color: #7c3aed; color: white; font-weight: bold; padding: 8px; border-radius: 4px;")
        tool_btn_layout.addWidget(self.btn_export)
        tool_btn_layout.addWidget(self.btn_auger_calc)

        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)

        fit_layout.addWidget(self.btn_fit)
        fit_layout.addLayout(tool_btn_layout)
        fit_layout.addWidget(self.result_text)
        fit_group.setLayout(fit_layout)
        left_panel.addWidget(fit_group)

        left_widget = QWidget()
        left_widget.setLayout(left_panel)
        left_widget.setFixedWidth(390)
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

        # 双行联动子图
        self.figure, (self.ax_main, self.ax_res) = plt.subplots(
            2, 1, figsize=(7.5, 5.8), dpi=100,
            gridspec_kw={'height_ratios': [4, 1.2], 'hspace': 0.08},
            sharex=True
        )
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        # 注册鼠标交互事件 (用于拖拽峰位与峰宽)
        self.canvas.mpl_connect('button_press_event', self.on_mouse_press)
        self.canvas.mpl_connect('motion_notify_event', self.on_mouse_motion)
        self.canvas.mpl_connect('button_release_event', self.on_mouse_release)

        right_panel.addWidget(self.canvas, stretch=1)

        right_widget = QWidget()
        right_widget.setLayout(right_panel)
        main_layout.addWidget(right_widget, stretch=1)

    # ==========================================================================
    # 动态参数卡片构建与存取
    # ==========================================================================
    def rebuild_parameter_cards(self, active_selection):
        self.dynamic_spinboxes.clear()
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
                form = QFormLayout()
                for p in spec["params"]:
                    sp = QDoubleSpinBox()
                    sp.setRange(p["min"], p["max"])
                    sp.setSingleStep(p["step"])
                    sp.setValue(p["val"])
                    form.addRow(p["label"], sp)
                    self.dynamic_spinboxes[f"{sym}_{key}_{p['id']}"] = sp
                grp.setLayout(form)
                self.param_layout.addWidget(grp)

    def get_parameter_values(self):
        return {k: sp.value() for k, sp in self.dynamic_spinboxes.items()}

    def set_parameter_values(self, val_dict):
        for k, val in val_dict.items():
            if k in self.dynamic_spinboxes:
                self.dynamic_spinboxes[k].blockSignals(True)
                self.dynamic_spinboxes[k].setValue(float(val))
                self.dynamic_spinboxes[k].blockSignals(False)

    # ==========================================================================
    # 图上交互式拖拽峰位与峰宽引擎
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
        """在主图上为每个活动的组分绘制峰位 (圆点) 与半峰宽 (菱形方块) 拖拽手柄"""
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

            # 1. 峰位中心句柄 (圆形，拖动改变 pos)
            dot_pos = self.ax_main.scatter(
                [pos_val], [y_handle], color='#e11d48', s=70, marker='o',
                zorder=7, edgecolors='white', linewidth=1.5
            )
            line_pos = self.ax_main.axvline(pos_val, color='#e11d48', linestyle=':', alpha=0.5, zorder=6)

            # 2. 峰宽控制句柄 (位于 pos - FWHM/2，方块，拖动改变 FWHM)
            half_x = pos_val - (fwhm_val / 2.0)
            dot_fwhm = self.ax_main.scatter(
                [half_x], [y_handle * 0.5], color='#2563eb', s=55, marker='s',
                zorder=7, edgecolors='white', linewidth=1.5
            )

            self.drag_handles.append({
                "type": "pos",
                "param_id": key,
                "x": pos_val,
                "y": y_handle,
                "fwhm_key": fwhm_key,
                "artist_dot": dot_pos,
                "artist_line": line_pos
            })
            self.drag_handles.append({
                "type": "fwhm",
                "param_id": fwhm_key,
                "pos_key": key,
                "x": half_x,
                "y": y_handle * 0.5,
                "artist_dot": dot_fwhm,
                "artist_line": None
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
    # 渲染接口 (使用 subplots_adjust 替代 tight_layout 消除警告)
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

        stat_badge = f"$R^2 = {r_squared:.5f}$\n$\\chi^2_\\nu = {red_chi_squared:.3f}$"
        self.ax_main.text(
            0.98, 0.95, stat_badge, transform=self.ax_main.transAxes,
            fontsize=10.5, verticalalignment='top', horizontalalignment='right',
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