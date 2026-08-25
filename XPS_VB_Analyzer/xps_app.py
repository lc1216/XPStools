"""
xps_app.py - XPS 多元素自动分峰分析系统 (动态多通道数据自适应·周期表多选版)
工作流：1.导入数据(自动识别通道数) -> 2.周期表选组分 -> 3.区间与背景 -> 4.参数精调 -> 5.拟合导出
"""
import sys
import io
import numpy as np
from scipy.optimize import curve_fit
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QFileDialog, QComboBox, QDoubleSpinBox, QSpinBox,
    QGroupBox, QFormLayout, QTextEdit, QMessageBox, QDialog,
    QGridLayout, QCheckBox, QScrollArea, QLabel, QSizePolicy
)
from PyQt6.QtCore import Qt
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

# 从解耦数据库中导入基础算法与通用定量函数
from xps_database import (
    ALL_ELEMENT_MODULES, pseudo_voigt, compute_iterative_shirley_bg, 
    compute_custom_anchored_shirley_bg, get_trapz_func, calculate_valence_ratios
)

# 字体设置
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'PingFang SC', 'Source Han Sans CN', 'DejaVu Sans', 'Arial']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['mathtext.fontset'] = 'stix'


# ==============================================================================
# 0. 原子级分峰计算求值器
# ==============================================================================
def evaluate_atomic_component(spec_type, x, p, spec_info):
    """通用单组件物理求值器 (严格自旋-轨道简并度面积守恒)"""
    col_edge, col_fill = spec_info.get("color", ('#0284c7', '#38bdf8'))

    if spec_type == "singlet":
        pos, h, fwhm = p[0], p[1], p[2]
        y_sub = pseudo_voigt(x, pos, h, fwhm)
        return y_sub, [(y_sub, "", col_edge, col_fill, pos)], 3

    elif spec_type == "doublet_p":
        pos, h, fwhm, split, ffac = p[0], p[1], p[2], p[3], p[4]
        h2 = h * (0.50 / max(ffac, 1e-4))
        y1 = pseudo_voigt(x, pos, h, fwhm)
        y2 = pseudo_voigt(x, pos + split, h2, fwhm * ffac)
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 5

    elif spec_type == "doublet_p_fe":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        ffac = 1.25
        h2 = h * (0.50 / ffac)
        y1 = pseudo_voigt(x, pos, h, fwhm)
        y2 = pseudo_voigt(x, pos + split, h2, fwhm * ffac)
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "doublet_p_p":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        h2 = h * 0.50
        y1 = pseudo_voigt(x, pos, h, fwhm)
        y2 = pseudo_voigt(x, pos + split, h2, fwhm)
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "doublet_d":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        h2 = h * 0.6667
        y1 = pseudo_voigt(x, pos, h, fwhm)
        y2 = pseudo_voigt(x, pos + split, h2, fwhm)
        return y1 + y2, [
            (y1, "_3d5_2", col_edge, col_fill, pos),
            (y2, "_3d3_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "satellite_p":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        ffac = 1.15
        h2 = h * (0.50 / ffac)
        y1 = pseudo_voigt(x, pos, h, fwhm)
        y2 = pseudo_voigt(x, pos + split, h2, fwhm * ffac)
        return y1 + y2, [
            (y1, "_Sat_2p3_2", col_edge, col_fill, pos),
            (y2, "_Sat_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "satellite_p_fe":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        ffac = 1.25
        h2 = h * (0.45 / ffac)
        y1 = pseudo_voigt(x, pos, h, fwhm)
        y2 = pseudo_voigt(x, pos + split, h2, fwhm * ffac)
        return y1 + y2, [
            (y1, "_Sat_2p3_2", col_edge, col_fill, pos),
            (y2, "_Sat_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "fe3_mult":
        pos, h, fwhm, m_shift, m_ratio, split = p[0], p[1], p[2], p[3], p[4], p[5]
        col_m_e, col_m_f = spec_info.get("color_mult", ('#c2410c', '#fdba74'))
        ffac = 1.25
        h2_main = h * (0.50 / ffac)
        h2_mult = (h * m_ratio) * (0.50 / (ffac * 1.05))

        y_m1 = pseudo_voigt(x, pos, h, fwhm)
        y_mm = pseudo_voigt(x, pos + m_shift, h * m_ratio, fwhm * 1.05)
        y_s1 = pseudo_voigt(x, pos + split, h2_main, fwhm * ffac)
        y_sm = pseudo_voigt(x, pos + m_shift + split, h2_mult, fwhm * ffac * 1.05)
        return y_m1 + y_mm + y_s1 + y_sm, [
            (y_m1, "_Main_2p3_2", col_edge, col_fill, pos),
            (y_mm, "_Mult_2p3_2", col_m_e, col_m_f, pos + m_shift),
            (y_s1, "_Main_2p1_2", col_edge, col_fill, pos + split),
            (y_sm, "_Mult_2p1_2", col_m_e, col_m_f, pos + m_shift + split)
        ], 6

    else:
        pos, h, fwhm = p[0], p[1], p[2]
        y_sub = pseudo_voigt(x, pos, h, fwhm)
        return y_sub, [(y_sub, "", col_edge, col_fill, pos)], 3


# ==============================================================================
# 1. 元素具体化学态矩阵网格多选弹窗
# ==============================================================================
class SpeciesSelectionDialog(QDialog):
    def __init__(self, elem_symbol, elem_module, currently_selected_keys, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"配置【{elem_symbol}】({elem_module.ELEMENT_NAME}) 拟合矩阵")
        self.resize(600, 310)
        self.elem_symbol = elem_symbol
        self.elem_module = elem_module
        self.checkboxes = {}
        self.replace_mode = False

        layout = QVBoxLayout(self)
        title_lbl = QLabel(f"<b>请勾选参与拟合的【{elem_symbol}】分峰类型 (支持矩阵自由多选与任意组合)：</b>")
        title_lbl.setStyleSheet("font-size: 13px; color: #0284c7; margin-bottom: 6px;")
        layout.addWidget(title_lbl)

        group = QGroupBox("可选化学态 / 分峰矩阵")
        grid_layout = QGridLayout()
        grid_layout.setHorizontalSpacing(14)
        grid_layout.setVerticalSpacing(10)

        for key, spec in elem_module.SPECIES_DEFINITIONS.items():
            cb = QCheckBox(spec["name"])
            cb.setStyleSheet("font-size: 12px; font-weight: bold; padding: 2px;")
            if key in currently_selected_keys:
                cb.setChecked(True)
            row, col = spec.get("grid_pos", (0, 0))
            grid_layout.addWidget(cb, row, col)
            self.checkboxes[key] = cb

        group.setLayout(grid_layout)
        layout.addWidget(group)

        btn_layout = QHBoxLayout()
        btn_single = QPushButton("仅分析此元素 (单选替换)")
        btn_single.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 7px 12px; border-radius: 4px;")
        btn_single.clicked.connect(self.on_single_confirm)

        btn_append = QPushButton("追加到当前组合 (多元素联合)")
        btn_append.setStyleSheet("background-color: #0d9488; color: white; font-weight: bold; padding: 7px 12px; border-radius: 4px;")
        btn_append.clicked.connect(self.on_append_confirm)

        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_append)
        btn_layout.addWidget(btn_single)
        layout.addLayout(btn_layout)

    def on_single_confirm(self):
        self.replace_mode = True
        self.accept()

    def on_append_confirm(self):
        self.replace_mode = False
        self.accept()

    def get_selected_species(self):
        return [k for k, cb in self.checkboxes.items() if cb.isChecked()]


# ==============================================================================
# 2. 交互式元素周期表对话框
# ==============================================================================
class PeriodicTableDialog(QDialog):
    PTABLE_LAYOUT = [
        ("H", 1, 1), ("He", 1, 18),
        ("Li", 2, 1), ("Be", 2, 2), ("B", 2, 13), ("C", 2, 14), ("N", 2, 15), ("O", 2, 16), ("F", 2, 17), ("Ne", 2, 18),
        ("Na", 3, 1), ("Mg", 3, 2), ("Al", 3, 13), ("Si", 3, 14), ("P", 3, 15), ("S", 3, 16), ("Cl", 3, 17), ("Ar", 3, 18),
        ("K", 4, 1), ("Ca", 4, 2), ("Sc", 4, 3), ("Ti", 4, 4), ("V", 4, 5), ("Cr", 4, 6), ("Mn", 4, 7), ("Fe", 4, 8),
        ("Co", 4, 9), ("Ni", 4, 10), ("Cu", 4, 11), ("Zn", 4, 12), ("Ga", 4, 13), ("Ge", 4, 14), ("As", 4, 15), ("Se", 4, 16), ("Br", 4, 17), ("Kr", 4, 18),
        ("Rb", 5, 1), ("Sr", 5, 2), ("Y", 5, 3), ("Zr", 5, 4), ("Nb", 5, 5), ("Mo", 5, 6), ("Tc", 5, 7), ("Ru", 5, 8),
        ("Rh", 5, 9), ("Pd", 5, 10), ("Ag", 5, 11), ("Cd", 5, 12), ("In", 5, 13), ("Sn", 5, 14), ("Sb", 5, 15), ("Te", 5, 16), ("I", 5, 17), ("Xe", 5, 18),
        ("Cs", 6, 1), ("Ba", 6, 2), ("Hf", 6, 4), ("Ta", 6, 5), ("W", 6, 6), ("Re", 6, 7), ("Os", 6, 8),
        ("Ir", 6, 9), ("Pt", 6, 10), ("Au", 6, 11), ("Hg", 6, 12), ("Tl", 6, 13), ("Pb", 6, 14), ("Bi", 6, 15)
    ]

    def __init__(self, current_selection, parent=None):
        super().__init__(parent)
        self.setWindowTitle("XPS 元素周期表组分配置器")
        self.resize(980, 680)
        self.selected_dict = {elem: list(keys) for elem, keys in current_selection.items()}

        main_layout = QVBoxLayout(self)

        pt_group = QGroupBox("元素周期表 (高亮蓝色元素已录入物理规范，点击配置化学态)")
        pt_layout = QGridLayout()
        pt_layout.setSpacing(4)

        for sym, r, c in self.PTABLE_LAYOUT:
            btn = QPushButton(sym)
            btn.setFixedSize(48, 38)
            if sym in ALL_ELEMENT_MODULES:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #0284c7; color: white; font-weight: bold; 
                        border-radius: 4px; font-size: 13px; border: 1px solid #0369a1;
                    }
                    QPushButton:hover { background-color: #0369a1; }
                """)
                btn.clicked.connect(lambda checked, s=sym: self.on_element_click(s))
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #f1f5f9; color: #94a3b8; 
                        border-radius: 4px; font-size: 12px; border: 1px solid #e2e8f0;
                    }
                """)
                btn.clicked.connect(lambda checked, s=sym: QMessageBox.information(self, "提示", f"元素【{s}】规范正在开发中！"))
            pt_layout.addWidget(btn, r, c)

        pt_group.setLayout(pt_layout)
        main_layout.addWidget(pt_group)

        sel_group = QGroupBox("已选择的 XPS 拟合组分列表 (横向追加展示)")
        sel_layout = QVBoxLayout()
        self.lbl_selected = QLabel()
        self.lbl_selected.setStyleSheet("font-size: 13px; color: #0f172a; padding: 8px; background-color: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px;")
        self.lbl_selected.setWordWrap(True)
        sel_layout.addWidget(self.lbl_selected)
        sel_group.setLayout(sel_layout)
        main_layout.addWidget(sel_group)

        ctrl_layout = QHBoxLayout()
        btn_clear = QPushButton("清空所选")
        btn_clear.clicked.connect(self.clear_selection)
        btn_apply = QPushButton("✔ 确认导入所选组分到拟合系统 (OK)")
        btn_apply.setStyleSheet("background-color: #059669; color: white; font-weight: bold; font-size: 13px; padding: 9px 18px; border-radius: 5px;")
        btn_apply.clicked.connect(self.accept)
        ctrl_layout.addWidget(btn_clear)
        ctrl_layout.addStretch()
        ctrl_layout.addWidget(btn_apply)
        main_layout.addLayout(ctrl_layout)

        self.update_display()

    def on_element_click(self, sym):
        mod = ALL_ELEMENT_MODULES[sym]
        current_keys = self.selected_dict.get(sym, [])
        dlg = SpeciesSelectionDialog(sym, mod, current_keys, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            chosen = dlg.get_selected_species()
            if dlg.replace_mode:
                self.selected_dict.clear()
            if chosen:
                self.selected_dict[sym] = chosen
            else:
                self.selected_dict.pop(sym, None)
            self.update_display()

    def clear_selection(self):
        self.selected_dict.clear()
        self.update_display()

    def update_display(self):
        if not self.selected_dict:
            self.lbl_selected.setText("<span style='color: #64748b;'>当前未选择任何组分，请点击上方高亮元素进行配置</span>")
            return

        text_parts = []
        for sym, keys in self.selected_dict.items():
            mod = ALL_ELEMENT_MODULES[sym]
            names = [mod.SPECIES_DEFINITIONS[k]["name"] for k in keys if k in mod.SPECIES_DEFINITIONS]
            text_parts.append(f"<b>【{sym}】</b> {', '.join(names)}")
        self.lbl_selected.setText(" &nbsp;|&nbsp; ".join(text_parts))

    def get_result(self):
        return self.selected_dict


# ==============================================================================
# 3. XPS 应用程序主界面 (全自动动态多通道解析)
# ==============================================================================
class XPSFitterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("XPS 多元素自动分峰分析系统 (动态多通道自适应版)")
        self.resize(1400, 920)

        self.raw_x = None
        self.raw_y = None
        self.raw_matrix = None
        self.fit_x = None
        self.fit_y = None
        self.fit_bg = None
        self.last_fit_export_data = None
        
        # 默认初始选定 Fe 体系 (推荐 8 峰组合)
        self.active_selection = {
            "Fe": ["Fe2+_main", "Fe2+_sat_doublet", "Fe3+_main", "Fe3+_mult"]
        }
        self.dynamic_spinboxes = {}
        self.custom_bg_anchors = []

        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        # ====================== 左侧控制面板 ======================
        left_panel = QVBoxLayout()

        # 第 1 步：数据加载与动态通道选择
        file_group = QGroupBox("1. 数据加载与通道选择")
        file_layout = QVBoxLayout()
        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("读取数据文件")
        self.btn_load.clicked.connect(self.load_file)
        self.btn_paste = QPushButton("粘贴剪贴板")
        self.btn_paste.clicked.connect(self.load_from_clipboard)
        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_paste)
        file_layout.addLayout(btn_layout)

        # 动态根据导入文件列数填充的下拉选框
        self.combo_dataset = QComboBox()
        self.combo_dataset.addItem("等待加载数据...")
        self.combo_dataset.currentIndexChanged.connect(self.switch_dataset)
        file_layout.addWidget(self.combo_dataset)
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

        # 第 3 步：区间设定与多点背景控制
        region_group = QGroupBox("3. 区间与背景控制 (支持多点锚定)")
        region_layout = QFormLayout()

        self.spin_range_min = QDoubleSpinBox()
        self.spin_range_min.setRange(50.0, 1200.0)
        self.spin_range_min.valueChanged.connect(self.update_region)

        self.spin_range_max = QDoubleSpinBox()
        self.spin_range_max.setRange(50.0, 1200.0)
        self.spin_range_max.valueChanged.connect(self.update_region)

        self.spin_bg_window = QSpinBox()
        self.spin_bg_window.setRange(1, 25)
        self.spin_bg_window.setValue(7)
        self.spin_bg_window.valueChanged.connect(self.update_region)

        self.spin_bg_offset = QDoubleSpinBox()
        self.spin_bg_offset.setRange(-10000.0, 10000.0)
        self.spin_bg_offset.setSingleStep(10.0)
        self.spin_bg_offset.setValue(0.0)
        self.spin_bg_offset.valueChanged.connect(self.update_region)

        self.chk_custom_bg = QCheckBox("启用多点锚定手动背底 (可选)")
        self.chk_custom_bg.setStyleSheet("font-weight: bold; color: #0f766e; margin-top: 4px;")
        self.chk_custom_bg.toggled.connect(self.on_custom_bg_toggled)

        bg_btn_box = QHBoxLayout()
        self.btn_pick_anchor = QPushButton("🖱 开启点选")
        self.btn_pick_anchor.setCheckable(True)
        self.btn_pick_anchor.setStyleSheet("font-size: 11px; padding: 4px;")
        self.btn_pick_anchor.toggled.connect(self.on_pick_mode_toggled)

        self.btn_clear_anchors = QPushButton("清空锚点")
        self.btn_clear_anchors.setStyleSheet("font-size: 11px; padding: 4px;")
        self.btn_clear_anchors.clicked.connect(self.clear_bg_anchors)
        bg_btn_box.addWidget(self.btn_pick_anchor)
        bg_btn_box.addWidget(self.btn_clear_anchors)

        self.lbl_anchor_status = QLabel("状态: 自动端点 Shirley 背景")
        self.lbl_anchor_status.setStyleSheet("font-size: 11px; color: #64748b;")

        region_layout.addRow("Min BE (eV):", self.spin_range_min)
        region_layout.addRow("Max BE (eV):", self.spin_range_max)
        region_layout.addRow("端点平滑点数:", self.spin_bg_window)
        region_layout.addRow("背景上下平移:", self.spin_bg_offset)
        region_layout.addRow(self.chk_custom_bg)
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

        self.btn_export = QPushButton("导出拟合数据 (TXT / CSV)")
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

        # 预览区正上方的紧凑单行状态栏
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

        # Matplotlib 谱图画布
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
    # 数据加载与动态通道生成机制
    # ==========================================================================
    def process_data_matrix(self, matrix):
        """解析任意维度矩阵并动态生成通道列表"""
        if matrix.ndim == 1:
            matrix = matrix.reshape(-1, 1)

        n_cols = matrix.shape[1]
        n_datasets = n_cols // 2

        if n_datasets < 1:
            QMessageBox.critical(self, "数据错误", "导入的数据矩阵列数少于2列，无法构成有效 [BE, Intensity] 谱图数据！")
            return

        self.raw_matrix = matrix

        # 动态重构下拉框选项
        self.combo_dataset.blockSignals(True)
        self.combo_dataset.clear()
        
        for i in range(n_datasets):
            col_x_idx = i * 2 + 1
            col_y_idx = i * 2 + 2
            letter = chr(65 + i) if i < 26 else f"{i+1}"
            self.combo_dataset.addItem(f"数据集 {letter} (列{col_x_idx}, 列{col_y_idx})")

        self.combo_dataset.setCurrentIndex(0)
        self.combo_dataset.blockSignals(False)

        # 自动切换到第 1 组通道
        self.switch_dataset()

    def load_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "选择数据文件", "", "Text Files (*.txt *.dat *.csv);;All Files (*)")
        if file_path:
            try:
                # 兼容任意空白符及逗号分隔
                try:
                    data = np.loadtxt(file_path)
                except Exception:
                    data = np.genfromtxt(file_path, delimiter=None)
                self.process_data_matrix(data)
            except Exception as e:
                QMessageBox.critical(self, "读取错误", f"文件解析失败: {str(e)}")

    def load_from_clipboard(self):
        clipboard = QApplication.clipboard().text().strip()
        if clipboard:
            try:
                try:
                    data = np.loadtxt(io.StringIO(clipboard))
                except Exception:
                    data = np.genfromtxt(io.StringIO(clipboard), delimiter=None)
                self.process_data_matrix(data)
            except Exception as e:
                QMessageBox.critical(self, "解析错误", f"剪贴板格式不正确: {str(e)}")

    def switch_dataset(self):
        """切换当前分析通道，自动剔除空值并排序"""
        if self.raw_matrix is None: return
        idx = self.combo_dataset.currentIndex()
        if idx < 0: return

        col_x = idx * 2
        col_y = idx * 2 + 1

        if col_y >= self.raw_matrix.shape[1]: return

        x_raw = self.raw_matrix[:, col_x]
        y_raw = self.raw_matrix[:, col_y]

        # 自动过滤 NaN 及无效数据
        valid_mask = (~np.isnan(x_raw)) & (~np.isnan(y_raw))
        if not np.any(valid_mask):
            return

        x = x_raw[valid_mask]
        y = y_raw[valid_mask]

        # 按结合能降序排列
        sort_idx = np.argsort(x)[::-1]
        self.raw_x, self.raw_y = x[sort_idx], y[sort_idx]

        # 重置清空手动锚点
        self.custom_bg_anchors.clear()
        self.update_region()

    # ==========================================================================
    # 手动多点背景交互控制函数
    # ==========================================================================
    def on_custom_bg_toggled(self, checked):
        if checked:
            self.btn_pick_anchor.setEnabled(True)
            self.btn_clear_anchors.setEnabled(True)
            if not self.custom_bg_anchors and self.fit_x is not None and len(self.fit_x) > 5:
                self.custom_bg_anchors = [
                    (float(self.fit_x[-1]), float(self.fit_y[-1])),
                    (float(self.fit_x[0]), float(self.fit_y[0]))
                ]
            self.lbl_anchor_status.setText(f"已设置 {len(self.custom_bg_anchors)} 个锚点 (左键加/右键删)")
        else:
            self.btn_pick_anchor.setChecked(False)
            self.lbl_anchor_status.setText("状态: 自动端点 Shirley 背景")
        self.update_region()

    def on_pick_mode_toggled(self, checked):
        if checked:
            self.chk_custom_bg.setChecked(True)
            self.btn_pick_anchor.setStyleSheet("background-color: #ea580c; color: white; font-weight: bold; font-size: 11px; padding: 4px;")
            self.btn_pick_anchor.setText("🔴 点选模式中 (图上点击)")
        else:
            self.btn_pick_anchor.setStyleSheet("font-size: 11px; padding: 4px;")
            self.btn_pick_anchor.setText("🖱 开启点选")

    def on_canvas_click(self, event):
        if not self.chk_custom_bg.isChecked() or not self.btn_pick_anchor.isChecked():
            return
        if event.inaxes != self.ax or event.xdata is None or event.ydata is None:
            return

        x_click, y_click = event.xdata, event.ydata

        if event.button == 1:
            if self.fit_x is not None and len(self.fit_x) > 0:
                idx_nearest = np.argmin(np.abs(self.fit_x - x_click))
                x_anchor = float(self.fit_x[idx_nearest])
                y_anchor = float(y_click)
            else:
                x_anchor, y_anchor = float(x_click), float(y_click)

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
        self.lbl_anchor_status.setText(f"已重置为端点锚点 ({len(self.custom_bg_anchors)} 个)")
        self.update_region()

    def open_periodic_table(self):
        dlg = PeriodicTableDialog(self.active_selection, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = dlg.get_result()
            if not res:
                QMessageBox.warning(self, "提示", "未选择任何元素组分，请重新选择！")
                return
            self.active_selection = res
            self.rebuild_active_system()

    def rebuild_active_system(self):
        """根据周期表所选组分，动态更新结合能范围、顶部横幅与参数面板"""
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
            if widget:
                widget.deleteLater()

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

    def update_region(self):
        if self.raw_x is None: return
        min_be, max_be = self.spin_range_min.value(), self.spin_range_max.value()
        mask = (self.raw_x >= min_be) & (self.raw_x <= max_be)
        self.fit_x, self.fit_y = self.raw_x[mask], self.raw_y[mask]

        if len(self.fit_x) > 5:
            win = self.spin_bg_window.value()
            off = self.spin_bg_offset.value()

            if self.chk_custom_bg.isChecked() and len(self.custom_bg_anchors) >= 2:
                self.fit_bg = compute_custom_anchored_shirley_bg(
                    self.fit_x, self.fit_y, self.custom_bg_anchors, bg_offset=off
                )
            else:
                self.fit_bg = compute_iterative_shirley_bg(
                    self.fit_x, self.fit_y, window=win, bg_offset=off
                )
            self.plot_preview()

    def plot_preview(self):
        self.ax.clear()
        self.ax.plot(self.fit_x, self.fit_y, color='#888888', linewidth=1.0, alpha=0.7, label='Raw Data')
        self.ax.plot(self.fit_x, self.fit_bg, color='#f59e0b', linestyle='-', linewidth=2.0, label='Background')

        if self.chk_custom_bg.isChecked() and self.custom_bg_anchors:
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
        if self.fit_x is None or len(self.fit_x) < 10: return

        y_net = np.maximum(self.fit_y - self.fit_bg, 0)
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

                elif s_type in ("doublet_p_fe", "doublet_p_p", "doublet_d", "satellite_p", "satellite_p_fe"):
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
            y_model = np.zeros_like(x_data)
            for item in species_list:
                y_sub, _, n_consumed = evaluate_atomic_component(item["type"], x_data, params[idx:], item["spec"])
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

            y_total_net = np.zeros_like(self.fit_x)
            report_sections = ["===== XPS 自由组装分峰结果 ====="]
            evaluated_components = []

            idx = 0
            for item in species_list:
                spec = item["spec"]
                sym = item["sym"]
                s_type = item["type"]

                y_comp, subpeaks, n_consumed = evaluate_atomic_component(s_type, self.fit_x, popt[idx:], spec)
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

            self.last_fit_export_data = {
                "headers": export_headers,
                "columns": export_columns
            }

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
        if self.last_fit_export_data is None:
            QMessageBox.warning(self, "未拟合", "请先点击【开始高精度拟合】计算出结果后再导出数据！")
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self, "导出拟合数据矩阵", "", "CSV 逗号分隔文件 (*.csv);;TXT 制表符分隔文本 (*.txt);;All Files (*)"
        )
        if not file_path: return

        try:
            headers = self.last_fit_export_data["headers"]
            columns = self.last_fit_export_data["columns"]
            data_matrix = np.column_stack(columns)

            is_csv = file_path.lower().endswith(".csv") or ("*.csv" in selected_filter and not file_path.lower().endswith(".txt"))
            if is_csv and not file_path.lower().endswith(".csv"): file_path += ".csv"
            elif not is_csv and not file_path.lower().endswith(".txt"): file_path += ".txt"

            delimiter = "," if is_csv else "\t"
            header_str = delimiter.join(headers)

            np.savetxt(file_path, data_matrix, delimiter=delimiter, header=header_str, comments='', fmt='%.4f')
            QMessageBox.information(self, "导出成功", f"拟合数据矩阵（包含完整基线背底）已成功导出！\n\n文件格式: {'CSV' if is_csv else 'TXT'}\n保存路径: {file_path}")

        except Exception as e:
            QMessageBox.critical(self, "导出失败", f"写入文件时发生错误: {str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = XPSFitterApp()
    window.show()
    sys.exit(app.exec())