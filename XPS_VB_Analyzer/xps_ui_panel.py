"""
xps_ui_panel.py - XPS 视图与 UI 交互面板组件 (包含中文字体支持)
职责：
1. 界面所有控件与栅格布局构建 (左侧控制栏 + 右侧 Matplotlib 画布)
2. 动态参数卡片创建与数值存取接口
3. 图谱预览绘制与拟合多峰渲染
4. 样式管理与视觉交互
"""
import numpy as np
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QComboBox,
    QDoubleSpinBox, QSpinBox, QGroupBox, QFormLayout, QTextEdit,
    QScrollArea, QLabel, QSizePolicy
)
from PyQt6.QtCore import Qt
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

# ==============================================================================
# 全局绘图字体与中文字符兼容配置 (解决图例中文方块乱码)
# ==============================================================================
plt.rcParams['font.sans-serif'] = [
    'Microsoft YaHei',        # Windows 微软雅黑
    'SimHei',                 # Windows 黑体
    'PingFang SC',            # macOS 苹方
    'Source Han Sans CN',     # 思源黑体
    'Noto Sans CJK SC',       # Linux / Android
    'WenQuanYi Micro Hei',    # Linux 文泉驿
    'DejaVu Sans', 'Arial'
]
plt.rcParams['axes.unicode_minus'] = False  # 确保负号 '-' 正常显示而非方块
plt.rcParams['mathtext.fontset'] = 'stix'

from xps_database import ALL_ELEMENT_MODULES
from xps_line_shapes import AVAILABLE_LINE_SHAPES, DEFAULT_LINE_SHAPE_NAME
from xps_backgrounds import AVAILABLE_BACKGROUND_MODES


class XPSMainPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dynamic_spinboxes = {}
        self.init_panel_ui()

    def init_panel_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(12)

        # ====================== 左侧参数与控制面板 ======================
        left_panel = QVBoxLayout()

        # 第 1 步：数据加载、通道选择与电荷校正
        file_group = QGroupBox("1. 数据加载与电荷校正")
        file_layout = QVBoxLayout()
        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("读取数据 (.xlsx / .txt / .csv)")
        self.btn_load.setStyleSheet("font-weight: bold;")
        self.btn_paste = QPushButton("粘贴剪贴板")
        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_paste)
        file_layout.addLayout(btn_layout)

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

        # 第 3 步：区间设定、背景与峰形函数控制
        region_group = QGroupBox("3. 区间、非弹性背景与峰形控制")
        region_layout = QFormLayout()

        range_ctrl_layout = QHBoxLayout()
        self.btn_full_range = QPushButton("🔍 显示完整全谱")
        self.btn_full_range.setStyleSheet("font-size: 11px; font-weight: bold; padding: 3px 8px; background-color: #0284c7; color: white; border-radius: 3px;")
        range_ctrl_layout.addWidget(self.btn_full_range)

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

        region_layout.addRow("区间快捷操作:", range_ctrl_layout)
        region_layout.addRow("Min BE (eV):", self.spin_range_min)
        region_layout.addRow("Max BE (eV):", self.spin_range_max)
        region_layout.addRow("分峰线型 (Line Shape):", self.combo_line_shape)
        region_layout.addRow("背景扣除模式:", self.combo_bg_mode)
        region_layout.addRow("端点平滑点数:", self.spin_bg_window)
        region_layout.addRow("背景上下平移:", self.spin_bg_offset)
        region_layout.addRow(bg_btn_box)
        region_layout.addRow(self.lbl_anchor_status)
        region_group.setLayout(region_layout)
        left_panel.addWidget(region_group)

        # 第 4 步：动态参数滚动容器
        self.param_scroll = QScrollArea()
        self.param_scroll.setWidgetResizable(True)
        self.param_container = QWidget()
        self.param_layout = QVBoxLayout(self.param_container)
        self.param_layout.setContentsMargins(0, 0, 0, 0)
        self.param_scroll.setWidget(self.param_container)
        left_panel.addWidget(self.param_scroll)

        # 第 5 步：执行运算与结果导出
        fit_group = QGroupBox("5. 执行运算与结果导出")
        fit_layout = QVBoxLayout()
        
        self.btn_fit = QPushButton("开始高精度拟合")
        self.btn_fit.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 9px; border-radius: 4px;")

        self.btn_export = QPushButton("导出拟合数据 / 物理报告")
        self.btn_export.setStyleSheet("background-color: #059669; color: white; font-weight: bold; padding: 9px; border-radius: 4px;")

        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        
        fit_layout.addWidget(self.btn_fit)
        fit_layout.addWidget(self.btn_export)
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

        self.figure, self.ax = plt.subplots(figsize=(7.5, 5.5), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        right_panel.addWidget(self.canvas, stretch=1)

        right_widget = QWidget()
        right_widget.setLayout(right_panel)
        main_layout.addWidget(right_widget, stretch=1)

    # ==========================================================================
    # 动态参数卡片创建与存取接口
    # ==========================================================================
    def rebuild_parameter_cards(self, active_selection):
        """根据当前元素与化学态选择，动态构建参数微调卡片"""
        self.dynamic_spinboxes.clear()
        while self.param_layout.count():
            item = self.param_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        for sym, keys in active_selection.items():
            mod = ALL_ELEMENT_MODULES.get(sym)
            if not mod:
                continue
            for key in keys:
                if key not in mod.SPECIES_DEFINITIONS:
                    continue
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
        """获取界面中当前所有微调框的参数数值"""
        return {k: sp.value() for k, sp in self.dynamic_spinboxes.items()}

    # ==========================================================================
    # 绘图渲染接口 (完全封装 Matplotlib 绘制逻辑)
    # ==========================================================================
    def render_preview(self, fit_x, fit_y, fit_bg, custom_anchors, is_full_spectrum, show_anchors=False):
        """绘制数据实时预览与背景线"""
        self.ax.clear()
        curve_color = '#0284c7' if is_full_spectrum else '#888888'
        curve_label = 'Raw Data (Full Spectrum)' if is_full_spectrum else 'Raw Data'

        self.ax.plot(fit_x, fit_y, color=curve_color, linewidth=1.2, alpha=0.85, label=curve_label)
        if fit_bg is not None and len(fit_bg) == len(fit_x):
            self.ax.plot(fit_x, fit_bg, color='#f59e0b', linestyle='--', linewidth=1.8, label='Background')

        if show_anchors and custom_anchors:
            ax_x = [pt[0] for pt in custom_anchors]
            ax_y = [pt[1] for pt in custom_anchors]
            self.ax.scatter(ax_x, ax_y, color='#e11d48', s=45, marker='D', zorder=6, label='BG Anchors')

        self.ax.set_xlabel('Binding Energy (eV)', fontsize=12, fontweight='bold')
        self.ax.set_ylabel('Intensity (a.u.)', fontsize=12, fontweight='bold')
        self.ax.invert_xaxis()
        self.ax.set_yticks([])
        self.ax.legend(frameon=False, loc='upper left')
        self.canvas.draw()

    def render_fit_results(self, fit_x, fit_y, fit_bg, y_total, peaks_plot, legend_handles):
        """渲染拟合完成后的多子峰彩条填充图"""
        self.ax.clear()
        self.ax.plot(fit_x, fit_y, color='#94a3b8', linewidth=1.2, zorder=1)
        self.ax.plot(fit_x, fit_bg, color='#eab308', linewidth=1.5, zorder=2)
        self.ax.plot(fit_x, y_total, color='#0f766e', linewidth=2.0, zorder=3)

        for y_peak_abs, edge_c, fill_c in peaks_plot:
            self.ax.plot(fit_x, y_peak_abs, color=edge_c, linewidth=1.0, zorder=4)
            self.ax.fill_between(fit_x, fit_bg, y_peak_abs, color=fill_c, alpha=0.5, zorder=3)

        self.ax.legend(handles=legend_handles, loc='upper left', frameon=False, fontsize=9.5)
        self.ax.set_xlabel('Binding Energy (eV)', fontsize=12, fontweight='bold')
        self.ax.set_ylabel('Intensity (a.u.)', fontsize=12, fontweight='bold')
        self.ax.invert_xaxis()
        self.ax.set_yticks([])
        for spine in self.ax.spines.values():
            spine.set_linewidth(1.5)

        self.figure.tight_layout()
        self.canvas.draw()

    def set_banner(self, text, is_active=True):
        """更新顶部状态横幅样式与提示文案"""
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