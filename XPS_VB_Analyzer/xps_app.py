"""
xps_app.py - XPS 多元素自动分峰分析系统 (包含 doublet_f f轨道算子支持)
"""
import sys
import numpy as np
from scipy.optimize import curve_fit
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QFileDialog, QComboBox, QDoubleSpinBox, QSpinBox,
    QGroupBox, QFormLayout, QTextEdit, QMessageBox, QInputDialog,
    QScrollArea, QLabel, QSizePolicy
)
from PyQt6.QtCore import Qt
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

# 导入底层数据库与定量工具
from xps_database import ALL_ELEMENT_MODULES, apply_boundary_taper, get_trapz_func, calculate_valence_ratios

# 导入解耦后的独立功能模块
from periodic_table_dialog import PeriodicTableDialog
from xps_line_shapes import AVAILABLE_LINE_SHAPES, DEFAULT_LINE_SHAPE_NAME, get_line_shape_func, symmetric_pseudo_voigt
from xps_backgrounds import AVAILABLE_BACKGROUND_MODES, calculate_background
from xps_exporter import export_fitting_results
from xps_importer import get_supported_file_filters, import_datasets_from_file, import_datasets_from_clipboard

# 绘图字体与负号兼容设置
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'PingFang SC', 'Source Han Sans CN', 'DejaVu Sans', 'Arial']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['mathtext.fontset'] = 'stix'


# ==============================================================================
# 0. 原子级分峰计算求值器 (支持动态注入可拔插峰形函数)
# ==============================================================================
def evaluate_atomic_component(spec_type, x, p, spec_info, peak_func=symmetric_pseudo_voigt):
    """
    通用单组件物理求值器:
    每种 spec_type 严格消费固定数量的参数，并通过注入的 peak_func 计算，两端施加闭合收敛约束
    """
    col_edge, col_fill = spec_info.get("color", ('#0284c7', '#38bdf8'))
    r_branch = spec_info.get("branching_ratio", 0.50)
    ffac_default = spec_info.get("ck_broadening", 1.25)

    if spec_type == "singlet":
        pos, h, fwhm = p[0], p[1], p[2]
        y_sub = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        return y_sub, [(y_sub, "", col_edge, col_fill, pos)], 3

    elif spec_type == "doublet_p":
        pos, h, fwhm, split, ffac = p[0], p[1], p[2], p[3], p[4]
        h2 = h * (r_branch / max(ffac, 1e-4))
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm * ffac))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 5

    elif spec_type == "doublet_p_fe":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        ffac = ffac_default
        h2 = h * (r_branch / max(ffac, 1e-4))
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm * ffac))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "doublet_p_p":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        h2 = h * 0.50
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "doublet_d":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        h2 = h * 0.6667
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm))
        return y1 + y2, [
            (y1, "_3d5_2", col_edge, col_fill, pos),
            (y2, "_3d3_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "doublet_f":
        # 新增 f 轨道双峰算子 (Bi 4f: 面积比 3:4 = 0.75)
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        h2 = h * 0.75
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm))
        return y1 + y2, [
            (y1, "_4f7_2", col_edge, col_fill, pos),
            (y2, "_4f5_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type in ("satellite_p", "satellite_p_fe"):
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        ffac = ffac_default
        h2 = h * (r_branch / max(ffac, 1e-4))
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm * ffac))
        return y1 + y2, [
            (y1, "_Sat_2p3_2", col_edge, col_fill, pos),
            (y2, "_Sat_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "fe3_mult":
        pos, h, fwhm, m_shift, m_ratio, split = p[0], p[1], p[2], p[3], p[4], p[5]
        col_m_e, col_m_f = spec_info.get("color_mult", ('#be185d', '#f472b6'))
        ffac = ffac_default
        h2_main = h * (r_branch / max(ffac, 1e-4))
        h2_mult = (h * m_ratio) * (r_branch / (max(ffac, 1e-4) * 1.05))

        y_m1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y_mm = apply_boundary_taper(x, peak_func(x, pos + m_shift, h * m_ratio, fwhm * 1.05))
        y_s1 = apply_boundary_taper(x, peak_func(x, pos + split, h2_main, fwhm * ffac))
        y_sm = apply_boundary_taper(x, peak_func(x, pos + m_shift + split, h2_mult, fwhm * ffac * 1.05))
        return y_m1 + y_mm + y_s1 + y_sm, [
            (y_m1, "_Main_2p3_2", col_edge, col_fill, pos),
            (y_mm, "_Mult_2p3_2", col_m_e, col_m_f, pos + m_shift),
            (y_s1, "_Main_2p1_2", col_edge, col_fill, pos + split),
            (y_sm, "_Mult_2p1_2", col_m_e, col_m_f, pos + m_shift + split)
        ], 6

    else:
        pos, h, fwhm = p[0], p[1], p[2]
        y_sub = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        return y_sub, [(y_sub, "", col_edge, col_fill, pos)], 3


# ==============================================================================
# 1. XPS 应用程序主界面
# ==============================================================================
class XPSFitterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("XPS 多元素自动分峰分析系统 (多模式背景·可拔插峰形库·全谱完整显示版)")
        self.resize(1440, 930)

        self.loaded_datasets = []    # 存储所有光谱数据集 [{"name": str, "x": np.ndarray, "y": np.ndarray}]
        self.raw_x_original = None   # 原始结合能 X (float64)
        self.raw_x = None            # 校正后结合能 X (float64)
        self.raw_y = None            # 原始强度 Y (float64)
        self.fit_x = None
        self.fit_y = None
        self.fit_bg = None
        self.last_fit_context = None
        
        self.active_selection = {}
        self.dynamic_spinboxes = {}
        self.custom_bg_anchors = []

        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        # ====================== 左侧控制面板 ======================
        left_panel = QVBoxLayout()

        # 第 1 步：数据加载、通道选择与电荷校正
        file_group = QGroupBox("1. 数据加载与电荷校正")
        file_layout = QVBoxLayout()
        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("读取数据 (.xlsx / .txt / .csv)")
        self.btn_load.setStyleSheet("font-weight: bold;")
        self.btn_load.clicked.connect(self.load_file)
        self.btn_paste = QPushButton("粘贴剪贴板")
        self.btn_paste.clicked.connect(self.load_from_clipboard)
        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_paste)
        file_layout.addLayout(btn_layout)

        self.combo_dataset = QComboBox()
        self.combo_dataset.addItem("等待加载数据...")
        self.combo_dataset.currentIndexChanged.connect(self.switch_dataset)
        file_layout.addWidget(self.combo_dataset)

        charge_box = QHBoxLayout()
        lbl_charge = QLabel("电荷校正 ΔBE (eV):")
        lbl_charge.setStyleSheet("font-size: 12px; font-weight: bold; color: #b45309;")
        
        self.spin_charge_shift = QDoubleSpinBox()
        self.spin_charge_shift.setRange(-50.0, 50.0)
        self.spin_charge_shift.setSingleStep(0.05)
        self.spin_charge_shift.setValue(0.00)
        self.spin_charge_shift.setDecimals(2)
        self.spin_charge_shift.valueChanged.connect(self.apply_charge_correction)

        self.btn_c1s_calib = QPushButton("⚡ C 1s 定标")
        self.btn_c1s_calib.setStyleSheet("background-color: #f59e0b; color: white; font-weight: bold; padding: 3px 8px; border-radius: 3px;")
        self.btn_c1s_calib.clicked.connect(self.quick_c1s_calibration)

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
        self.btn_open_ptable.clicked.connect(self.open_periodic_table)
        elem_layout.addWidget(self.btn_open_ptable)
        elem_group.setLayout(elem_layout)
        left_panel.addWidget(elem_group)

        # 第 3 步：区间设定、背景与峰形函数控制
        region_group = QGroupBox("3. 区间、非弹性背景与峰形控制")
        region_layout = QFormLayout()

        range_ctrl_layout = QHBoxLayout()
        self.btn_full_range = QPushButton("🔍 显示完整全谱")
        self.btn_full_range.setStyleSheet("font-size: 11px; font-weight: bold; padding: 3px 8px; background-color: #0284c7; color: white; border-radius: 3px;")
        self.btn_full_range.clicked.connect(self.reset_to_full_range)
        range_ctrl_layout.addWidget(self.btn_full_range)

        self.spin_range_min = QDoubleSpinBox()
        self.spin_range_min.setRange(0.0, 1500.0)
        self.spin_range_min.setDecimals(2)
        self.spin_range_min.valueChanged.connect(self.update_region)

        self.spin_range_max = QDoubleSpinBox()
        self.spin_range_max.setRange(0.0, 1500.0)
        self.spin_range_max.setDecimals(2)
        self.spin_range_max.valueChanged.connect(self.update_region)

        self.combo_line_shape = QComboBox()
        self.combo_line_shape.addItems(list(AVAILABLE_LINE_SHAPES.keys()))
        self.combo_line_shape.setCurrentText(DEFAULT_LINE_SHAPE_NAME)
        self.combo_line_shape.currentIndexChanged.connect(self.update_region)

        self.combo_bg_mode = QComboBox()
        for k in sorted(AVAILABLE_BACKGROUND_MODES.keys()):
            self.combo_bg_mode.addItem(AVAILABLE_BACKGROUND_MODES[k][0])
        self.combo_bg_mode.currentIndexChanged.connect(self.on_bg_mode_changed)

        self.spin_bg_window = QSpinBox()
        self.spin_bg_window.setRange(1, 25)
        self.spin_bg_window.setValue(7)
        self.spin_bg_window.valueChanged.connect(self.update_region)

        self.spin_bg_offset = QDoubleSpinBox()
        self.spin_bg_offset.setRange(-100000.0, 100000.0)
        self.spin_bg_offset.setSingleStep(10.0)
        self.spin_bg_offset.setValue(0.0)
        self.spin_bg_offset.valueChanged.connect(self.update_region)

        bg_btn_box = QHBoxLayout()
        self.btn_pick_anchor = QPushButton("🖱 开启图上点选")
        self.btn_pick_anchor.setCheckable(True)
        self.btn_pick_anchor.setEnabled(False)
        self.btn_pick_anchor.setStyleSheet("font-size: 11px; padding: 4px;")
        self.btn_pick_anchor.toggled.connect(self.on_pick_mode_toggled)

        self.btn_clear_anchors = QPushButton("清空锚点")
        self.btn_clear_anchors.setEnabled(False)
        self.btn_clear_anchors.setStyleSheet("font-size: 11px; padding: 4px;")
        self.btn_clear_anchors.clicked.connect(self.clear_bg_anchors)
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
        self.btn_fit.clicked.connect(self.run_fit)

        self.btn_export = QPushButton("导出拟合数据 / 物理报告")
        self.btn_export.setStyleSheet("background-color: #059669; color: white; font-weight: bold; padding: 9px; border-radius: 4px;")
        self.btn_export.clicked.connect(self.export_data)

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
                background-color: #f0fdf4;
                color: #166534;
                font-size: 12px;
                padding: 4px 12px;
                border: 1px solid #bbf7d0;
                border-radius: 4px;
            }
        """)
        right_panel.addWidget(self.banner_info, stretch=0)

        self.figure, self.ax = plt.subplots(figsize=(7.5, 5.5), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.canvas.mpl_connect('button_press_event', self.on_canvas_click)
        right_panel.addWidget(self.canvas, stretch=1)

        right_widget = QWidget()
        right_widget.setLayout(right_panel)
        main_layout.addWidget(right_widget, stretch=1)

        self.rebuild_active_system()

    # ==========================================================================
    # 状态控制与系统重建
    # ==========================================================================
    def rebuild_active_system(self):
        if not self.active_selection:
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
            self.banner_info.setText("<b>当前状态:</b> 未选择拟合元素组分（展示完整数据全谱）。请点击上方【打开元素周期表】选择分峰元素。")
            self.btn_fit.setEnabled(False)
            self.btn_fit.setToolTip("请先在上方打开元素周期表勾选拟合元素与化学态！")

            self.dynamic_spinboxes.clear()
            while self.param_layout.count():
                item = self.param_layout.takeAt(0)
                w = item.widget()
                if w: w.deleteLater()

            if self.raw_x is not None and len(self.raw_x) > 0:
                self.reset_to_full_range()
            else:
                self.update_region()
            return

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
        self.btn_fit.setEnabled(True)
        self.btn_fit.setToolTip("")

        info_parts = []
        min_list, max_list = [], []

        for sym, keys in self.active_selection.items():
            mod = ALL_ELEMENT_MODULES[sym]
            names = [mod.SPECIES_DEFINITIONS[k]["name"] for k in keys if k in mod.SPECIES_DEFINITIONS]
            info_parts.append(f"<b>【{sym}】</b> {', '.join(names)}")
            d_min, d_max = mod.DEFAULT_RANGE
            min_list.append(d_min)
            max_list.append(d_max)

        self.banner_info.setText("<b>当前分析组分与化学态:</b> " + " &nbsp;|&nbsp; ".join(info_parts))

        if min_list and max_list:
            self.spin_range_min.blockSignals(True)
            self.spin_range_max.blockSignals(True)
            self.spin_range_min.setValue(min(min_list))
            self.spin_range_max.setValue(max(max_list))
            self.spin_range_min.blockSignals(False)
            self.spin_range_max.blockSignals(False)

        self.dynamic_spinboxes.clear()
        while self.param_layout.count():
            item = self.param_layout.takeAt(0)
            widget = item.widget()
            if widget: widget.deleteLater()

        for sym, keys in self.active_selection.items():
            mod = ALL_ELEMENT_MODULES[sym]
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

        self.update_region()

    def reset_to_full_range(self):
        if self.raw_x is None or len(self.raw_x) == 0:
            return
        d_min = float(np.floor(np.min(self.raw_x)))
        d_max = float(np.ceil(np.max(self.raw_x)))
        self.spin_range_min.blockSignals(True)
        self.spin_range_max.blockSignals(True)
        self.spin_range_min.setValue(d_min)
        self.spin_range_max.setValue(d_max)
        self.spin_range_min.blockSignals(False)
        self.spin_range_max.blockSignals(False)
        self.update_region()

    # ==========================================================================
    # 电荷校正交互逻辑
    # ==========================================================================
    def apply_charge_correction(self):
        if self.raw_x_original is None: return
        delta_e = float(self.spin_charge_shift.value())
        self.raw_x = self.raw_x_original - delta_e
        self.update_region()

    def quick_c1s_calibration(self):
        val, ok = QInputDialog.getDouble(
            self, "C 1s 电荷校正定标", 
            "请输入该样品当前测得的 C 1s (sp3 C-C) 结合能峰位 (eV):", 
            284.80, 250.0, 320.0, 2
        )
        if ok:
            delta_e = val - 284.80
            self.spin_charge_shift.setValue(delta_e)

    # ==========================================================================
    # 多模式 Shirley 背景交互逻辑
    # ==========================================================================
    def on_bg_mode_changed(self, index):
        if index == 2:
            self.btn_pick_anchor.setEnabled(True)
            self.btn_clear_anchors.setEnabled(True)
            if not self.custom_bg_anchors and self.fit_x is not None and len(self.fit_x) > 5:
                self.custom_bg_anchors = [
                    (float(self.fit_x[-1]), float(self.fit_y[-1])),
                    (float(self.fit_x[0]), float(self.fit_y[0]))
                ]
            self.lbl_anchor_status.setText(f"已设置 {len(self.custom_bg_anchors)} 个锚点 (左键点选/右键删除)")
        else:
            self.btn_pick_anchor.setChecked(False)
            self.btn_pick_anchor.setEnabled(False)
            self.btn_clear_anchors.setEnabled(False)
            if index == 0:
                self.lbl_anchor_status.setText("模式: 自动寻找鞍点双阶梯非弹性散射")
            elif index == 1:
                self.lbl_anchor_status.setText("模式: 标准自洽单端迭代 Shirley")
            elif index == 3:
                self.lbl_anchor_status.setText("模式: Linear 简单线性基线")
        self.update_region()

    def on_pick_mode_toggled(self, checked):
        if checked:
            self.btn_pick_anchor.setStyleSheet("background-color: #ea580c; color: white; font-weight: bold; font-size: 11px; padding: 4px;")
            self.btn_pick_anchor.setText("🔴 点选模式中 (图上左键点击)")
        else:
            self.btn_pick_anchor.setStyleSheet("font-size: 11px; padding: 4px;")
            self.btn_pick_anchor.setText("🖱 开启图上点选")

    def on_canvas_click(self, event):
        if self.combo_bg_mode.currentIndex() != 2 or not self.btn_pick_anchor.isChecked():
            return
        if event.inaxes != self.ax or event.xdata is None or event.ydata is None:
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
            self.lbl_anchor_status.setText(f"已设置 {len(self.custom_bg_anchors)} 个锚点 (左键加/右键删)")
            self.update_region()

        elif event.button == 3:
            if self.custom_bg_anchors:
                distances = [abs(pt[0] - x_click) for pt in self.custom_bg_anchors]
                min_idx = int(np.argmin(distances))
                self.custom_bg_anchors.pop(min_idx)
                self.lbl_anchor_status.setText(f"已设置 {len(self.custom_bg_anchors)} 个锚点 (左键加/右键删)")
                self.update_region()

    def clear_bg_anchors(self):
        self.custom_bg_anchors.clear()
        if self.fit_x is not None and len(self.fit_x) > 5:
            self.custom_bg_anchors = [
                (float(self.fit_x[-1]), float(self.fit_y[-1])),
                (float(self.fit_x[0]), float(self.fit_y[0]))
            ]
        self.lbl_anchor_status.setText(f"已重置为两端点 ({len(self.custom_bg_anchors)} 个)")
        self.update_region()

    def open_periodic_table(self):
        dlg = PeriodicTableDialog(self.active_selection, self)
        if dlg.exec() == dlg.DialogCode.Accepted:
            res = dlg.get_result()
            self.active_selection = res if res else {}
            self.rebuild_active_system()

    # ==========================================================================
    # 数据导入调度逻辑 (委托给 xps_importer.py 独立模块)
    # ==========================================================================
    def update_dataset_combobox(self):
        if not self.loaded_datasets:
            self.combo_dataset.blockSignals(True)
            self.combo_dataset.clear()
            self.combo_dataset.addItem("无可用数据")
            self.combo_dataset.blockSignals(False)
            return

        self.combo_dataset.blockSignals(True)
        self.combo_dataset.clear()
        for idx, item in enumerate(self.loaded_datasets):
            self.combo_dataset.addItem(f"{idx+1}. {item['name']}")
        self.combo_dataset.setCurrentIndex(0)
        self.combo_dataset.blockSignals(False)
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
            QMessageBox.critical(self, "读取错误", f"文件解析发生异常:\n{str(e)}")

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
        idx = self.combo_dataset.currentIndex()
        if idx < 0 or idx >= len(self.loaded_datasets): return

        data_item = self.loaded_datasets[idx]
        x = np.asarray(data_item["x"], dtype=np.float64)
        y = np.asarray(data_item["y"], dtype=np.float64)

        sort_idx = np.argsort(x)[::-1]
        self.raw_x_original = x[sort_idx]
        self.raw_y = y[sort_idx]

        delta_e = float(self.spin_charge_shift.value())
        self.raw_x = self.raw_x_original - delta_e

        d_min = float(np.floor(np.min(self.raw_x)))
        d_max = float(np.ceil(np.max(self.raw_x)))
        self.spin_range_min.setRange(min(0.0, d_min - 50.0), max(1500.0, d_max + 50.0))
        self.spin_range_max.setRange(min(0.0, d_min - 50.0), max(1500.0, d_max + 50.0))

        if not self.active_selection:
            self.spin_range_min.blockSignals(True)
            self.spin_range_max.blockSignals(True)
            self.spin_range_min.setValue(d_min)
            self.spin_range_max.setValue(d_max)
            self.spin_range_min.blockSignals(False)
            self.spin_range_max.blockSignals(False)

        self.custom_bg_anchors.clear()
        self.update_region()

    def update_region(self):
        if self.raw_x is None: return
        min_be, max_be = self.spin_range_min.value(), self.spin_range_max.value()
        mask = (self.raw_x >= min_be) & (self.raw_x <= max_be)
        self.fit_x = np.asarray(self.raw_x[mask], dtype=np.float64)
        self.fit_y = np.asarray(self.raw_y[mask], dtype=np.float64)

        if len(self.fit_x) > 5:
            win = self.spin_bg_window.value()
            off = float(self.spin_bg_offset.value())
            bg_mode_idx = self.combo_bg_mode.currentIndex()

            try:
                self.fit_bg = calculate_background(
                    bg_mode_idx, self.fit_x, self.fit_y,
                    window=win, bg_offset=off, anchors=self.custom_bg_anchors
                )
            except Exception:
                self.fit_bg = np.linspace(self.fit_y[-1], self.fit_y[0], len(self.fit_y))

            self.plot_preview()
        else:
            self.ax.clear()
            self.canvas.draw()

    def plot_preview(self):
        self.ax.clear()
        is_full_spectrum = not bool(self.active_selection)
        curve_color = '#0284c7' if is_full_spectrum else '#888888'
        curve_label = 'Raw Data (Full Spectrum)' if is_full_spectrum else 'Raw Data'

        self.ax.plot(self.fit_x, self.fit_y, color=curve_color, linewidth=1.2, alpha=0.85, label=curve_label)
        if self.fit_bg is not None and len(self.fit_bg) == len(self.fit_x):
            self.ax.plot(self.fit_x, self.fit_bg, color='#f59e0b', linestyle='--', linewidth=1.8, label='Background')

        if self.combo_bg_mode.currentIndex() == 2 and self.custom_bg_anchors:
            ax_x = [pt[0] for pt in self.custom_bg_anchors]
            ax_y = [pt[1] for pt in self.custom_bg_anchors]
            self.ax.scatter(ax_x, ax_y, color='#e11d48', s=45, marker='D', zorder=6, label='BG Anchors')

        self.ax.set_xlabel('Binding Energy (eV)', fontsize=12, fontweight='bold')
        self.ax.set_ylabel('Intensity (a.u.)', fontsize=12, fontweight='bold')
        self.ax.invert_xaxis()
        self.ax.set_yticks([])
        self.ax.legend(frameon=False, loc='upper left')
        self.canvas.draw()

    # ==========================================================================
    # 通用动态拟合计算调度引擎
    # ==========================================================================
    def run_fit(self):
        if not self.active_selection:
            QMessageBox.warning(self, "提示", "当前未选择拟合元素！\n请先点击【打开元素周期表选择拟合组分】配置分析物种。")
            return

        if self.fit_x is None or len(self.fit_x) < 10: return

        selected_shape_name = self.combo_line_shape.currentText()
        active_peak_func = get_line_shape_func(selected_shape_name)

        y_net_raw = np.maximum(self.fit_y - self.fit_bg, 0.0)
        y_net = apply_boundary_taper(self.fit_x, y_net_raw)
        
        max_y = float(np.max(y_net))
        h_upper_limit = max(max_y * 3.0, 100.0)

        species_list = []
        p0 = []
        bounds_lower = []
        bounds_upper = []

        for sym, keys in self.active_selection.items():
            mod = ALL_ELEMENT_MODULES[sym]
            for key in keys:
                if key not in mod.SPECIES_DEFINITIONS: continue
                spec = mod.SPECIES_DEFINITIONS[key]
                s_type = spec["type"]
                prefix = f"{sym}_{key}_"

                sp_pos = self.dynamic_spinboxes[prefix + "pos"]
                sp_fwhm = self.dynamic_spinboxes[prefix + "fwhm"]
                
                pos_val = np.clip(sp_pos.value(), sp_pos.minimum(), sp_pos.maximum())
                fwhm_val = np.clip(sp_fwhm.value(), sp_fwhm.minimum(), sp_fwhm.maximum())
                h_init = np.clip(max_y * (0.25 if "sat" in s_type else 0.70), 1e-4, h_upper_limit * 0.9)

                species_list.append({"sym": sym, "key": key, "spec": spec, "type": s_type})

                if s_type == "singlet":
                    p0.extend([pos_val, h_init, fwhm_val])
                    bounds_lower.extend([sp_pos.minimum(), 0.0, sp_fwhm.minimum()])
                    bounds_upper.extend([sp_pos.maximum(), h_upper_limit, sp_fwhm.maximum()])

                elif s_type == "doublet_p":
                    sp_split = self.dynamic_spinboxes[prefix + "split"]
                    sp_ffac = self.dynamic_spinboxes[prefix + "fwhm_fac"]
                    split_val = np.clip(sp_split.value(), sp_split.minimum(), sp_split.maximum())
                    ffac_val = np.clip(sp_ffac.value(), sp_ffac.minimum(), sp_ffac.maximum())

                    p0.extend([pos_val, h_init, fwhm_val, split_val, ffac_val])
                    bounds_lower.extend([sp_pos.minimum(), 0.0, sp_fwhm.minimum(), sp_split.minimum(), sp_ffac.minimum()])
                    bounds_upper.extend([sp_pos.maximum(), h_upper_limit, sp_fwhm.maximum(), sp_split.maximum(), sp_ffac.maximum()])

                # 并入 doublet_f
                elif s_type in ("doublet_p_fe", "doublet_p_p", "doublet_d", "doublet_f", "satellite_p", "satellite_p_fe"):
                    sp_split = self.dynamic_spinboxes[prefix + "split"]
                    split_val = np.clip(sp_split.value(), sp_split.minimum(), sp_split.maximum())

                    p0.extend([pos_val, h_init, fwhm_val, split_val])
                    bounds_lower.extend([sp_pos.minimum(), 0.0, sp_fwhm.minimum(), sp_split.minimum()])
                    bounds_upper.extend([sp_pos.maximum(), h_upper_limit, sp_fwhm.maximum(), sp_split.maximum()])

                elif s_type == "fe3_mult":
                    sp_shift = self.dynamic_spinboxes[prefix + "mult_shift"]
                    sp_ratio = self.dynamic_spinboxes[prefix + "mult_ratio"]
                    sp_split = self.dynamic_spinboxes[prefix + "split"]

                    m_shift = np.clip(sp_shift.value(), sp_shift.minimum(), sp_shift.maximum())
                    m_ratio = np.clip(sp_ratio.value(), sp_ratio.minimum(), sp_ratio.maximum())
                    split_val = np.clip(sp_split.value(), sp_split.minimum(), sp_split.maximum())

                    p0.extend([pos_val, h_init, fwhm_val, m_shift, m_ratio, split_val])
                    bounds_lower.extend([sp_pos.minimum(), 0.0, sp_fwhm.minimum(), sp_shift.minimum(), sp_ratio.minimum(), sp_split.minimum()])
                    bounds_upper.extend([sp_pos.maximum(), h_upper_limit, sp_fwhm.maximum(), sp_shift.maximum(), sp_ratio.maximum(), sp_split.maximum()])

        def dynamic_composite_model(x_data, *params):
            idx = 0
            y_model = np.zeros_like(x_data, dtype=np.float64)
            for item in species_list:
                y_sub, _, n_consumed = evaluate_atomic_component(
                    item["type"], x_data, params[idx:], item["spec"], peak_func=active_peak_func
                )
                y_model += y_sub
                idx += n_consumed
            return y_model

        try:
            popt, _ = curve_fit(dynamic_composite_model, self.fit_x, y_net, p0=p0, bounds=(bounds_lower, bounds_upper))

            trapz = get_trapz_func()
            peaks_plot = []
            legend_custom_handles = []
            
            legend_custom_handles.append(Line2D([0], [0], color='#94a3b8', lw=1.2, label='Raw Data'))
            legend_custom_handles.append(Line2D([0], [0], color='#eab308', lw=1.5, label='Shirley BG'))
            legend_custom_handles.append(Line2D([0], [0], color='#0f766e', lw=2.0, label='Total Fit'))

            export_headers = ["Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit"]
            export_columns = [self.fit_x, self.fit_y, self.fit_bg]

            y_total_net = np.zeros_like(self.fit_x, dtype=np.float64)
            report_sections = [
                "===== XPS 自由组装分峰结果 =====",
                f"• 当前使用线型: {selected_shape_name}",
                f"• 当前背景模式: {self.combo_bg_mode.currentText()}"
            ]
            evaluated_components = []

            idx = 0
            for item in species_list:
                spec = item["spec"]
                sym = item["sym"]
                s_type = item["type"]

                y_comp, subpeaks, n_consumed = evaluate_atomic_component(
                    s_type, self.fit_x, popt[idx:], spec, peak_func=active_peak_func
                )
                y_total_net += y_comp

                evaluated_components.append({
                    "sym": sym,
                    "key": item["key"],
                    "spec": spec,
                    "subpeaks": subpeaks,
                    "type": s_type
                })

                for sub_y, suffix, c_e, c_f, sub_pos in subpeaks:
                    peaks_plot.append((sub_y + self.fit_bg, c_e, c_f))
                    export_headers.append(f"{sym}_{item['key']}{suffix}")
                    export_columns.append(sub_y + self.fit_bg)

                if s_type == "fe3_mult":
                    c_edge, c_fill = spec.get("color_mult", ('#be185d', '#f472b6'))
                else:
                    c_edge, c_fill = spec.get("color", ('#0284c7', '#38bdf8'))

                patch_handle = mpatches.Patch(facecolor=c_fill, edgecolor=c_edge, alpha=0.6, label=spec["name"])
                legend_custom_handles.append(patch_handle)

                main_pos = subpeaks[0][4]
                report_sections.append(f"• {spec['name']}: {main_pos:.2f} eV (FWHM: {popt[idx+2]:.2f} eV)")

                idx += n_consumed

            y_total = y_total_net + self.fit_bg
            export_columns.insert(3, y_total)

            _, quant_report = calculate_valence_ratios(evaluated_components, self.fit_x, trapz)
            report_sections.append(quant_report)

            self.last_fit_context = {
                "x": self.fit_x,
                "y_raw": self.fit_y,
                "y_bg": self.fit_bg,
                "y_total": y_total,
                "charge_shift": self.spin_charge_shift.value(),
                "line_shape": selected_shape_name,
                "bg_mode": self.combo_bg_mode.currentText(),
                "evaluated_components": evaluated_components,
                "quant_report": quant_report,
                "report_text": "\n".join(report_sections),
                "export_headers": export_headers,
                "export_columns": export_columns,
                "active_selection": self.active_selection,
                "trapz_func": trapz,
            }

            # ====================== 绘图渲染 ======================
            self.ax.clear()
            self.ax.plot(self.fit_x, self.fit_y, color='#94a3b8', linewidth=1.2, zorder=1)
            self.ax.plot(self.fit_x, self.fit_bg, color='#eab308', linewidth=1.5, zorder=2)
            self.ax.plot(self.fit_x, y_total, color='#0f766e', linewidth=2.0, zorder=3)

            for y_peak_abs, edge_c, fill_c in peaks_plot:
                self.ax.plot(self.fit_x, y_peak_abs, color=edge_c, linewidth=1.0, zorder=4)
                self.ax.fill_between(self.fit_x, self.fit_bg, y_peak_abs, color=fill_c, alpha=0.5, zorder=3)

            self.ax.legend(handles=legend_custom_handles, loc='upper left', frameon=False, fontsize=9.5)

            self.ax.set_xlabel('Binding Energy (eV)', fontsize=12, fontweight='bold')
            self.ax.set_ylabel('Intensity (a.u.)', fontsize=12, fontweight='bold')
            self.ax.invert_xaxis()
            self.ax.set_yticks([])
            for spine in self.ax.spines.values(): spine.set_linewidth(1.5)

            self.figure.tight_layout()
            self.canvas.draw()
            self.result_text.setText("\n".join(report_sections))

        except Exception as e:
            QMessageBox.critical(self, "拟合未收敛", f"优化未收敛，请检查数据或调整参数初值。\n错误详情: {str(e)}")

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