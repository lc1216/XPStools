import sys
import io
import os
import numpy as np
from scipy.optimize import curve_fit
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QFileDialog, QComboBox, QDoubleSpinBox, QSpinBox,
    QGroupBox, QFormLayout, QTextEdit, QMessageBox, QStackedWidget
)
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

# 设置 Matplotlib 字体与科研绘图样式
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['mathtext.fontset'] = 'stix'  # 启用高质量科研公式字体

def pseudo_voigt(x, pos, height, fwhm, eta=0.10):
    """ Pseudo-Voigt 峰形函数 (高斯与洛伦兹混合) """
    sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
    gamma = fwhm / 2.0
    gauss = height * np.exp(-((x - pos) ** 2) / (2 * sigma ** 2))
    lorentz = height * (gamma ** 2) / ((x - pos) ** 2 + gamma ** 2)
    return (1 - eta) * gauss + eta * lorentz

def compute_iterative_shirley_bg(x, y, max_iters=30, tol=1e-5, window=7, bg_offset=0.0):
    """ 多重循环迭代 Shirley 背景扣除算法 """
    idx = np.argsort(x)
    x_s = x[idx]
    y_s = y[idx]
    
    w = max(1, min(window, len(y_s) // 4))
    l_val = np.mean(y_s[:w])
    r_val = np.mean(y_s[-w:])
    
    b_s = np.linspace(l_val, r_val, len(x_s))
    
    for _ in range(max_iters):
        b_old = b_s.copy()
        y_active = np.maximum(y_s - b_s, 0)
        cum = np.cumsum(y_active[::-1])[::-1]
        tot = cum[0]
        
        if tot > 0:
            b_s = r_val + (l_val - r_val) * (cum / tot)
        else:
            b_s = np.linspace(l_val, r_val, len(x_s))
            
        if np.max(np.abs(b_s - b_old)) < tol:
            break
            
    b_s += bg_offset
    bg = np.zeros_like(y)
    bg[idx] = b_s
    return bg

# ==================== 物理约束拟合模型 ====================

def fe2p_6peak_constrained_model(x, fe2_pos, fe2_h, fe3_pos, fe3_h, sat1_pos, sat1_h, split,
                                 fwhm_fe2, fwhm_fe3, fwhm_sat1, fwhm_sat2, 
                                 ratio_12, fwhm_12_factor, sat2_h_ratio):
    fwhm_fe2_12 = fwhm_fe2 * fwhm_12_factor
    fwhm_fe3_12 = fwhm_fe3 * fwhm_12_factor

    y_fe2_32 = pseudo_voigt(x, fe2_pos, fe2_h, fwhm_fe2)
    y_fe3_32 = pseudo_voigt(x, fe3_pos, fe3_h, fwhm_fe3)
    y_fe2_12 = pseudo_voigt(x, fe2_pos + split, fe2_h * ratio_12, fwhm_fe2_12)
    y_fe3_12 = pseudo_voigt(x, fe3_pos + split, fe3_h * ratio_12, fwhm_fe3_12)
    y_sat1   = pseudo_voigt(x, sat1_pos, sat1_h, fwhm_sat1)                            
    y_sat2   = pseudo_voigt(x, sat1_pos + split, sat1_h * sat2_h_ratio, fwhm_sat2)    

    return y_fe2_32 + y_fe3_32 + y_fe2_12 + y_fe3_12 + y_sat1 + y_sat2

def p2p_2peak_single_model(x, p_pos, p_h, split, fwhm_p):
    """ 单一含磷物种 (2 峰: 2p3/2 + 2p1/2) """
    y_p_32 = pseudo_voigt(x, p_pos, p_h, fwhm_p)
    y_p_12 = pseudo_voigt(x, p_pos + split, p_h * 0.5, fwhm_p)
    return y_p_32 + y_p_12

def p2p_4peak_dual_model(x, p1_pos, p1_h, p2_pos, p2_h, split, fwhm_p1, fwhm_p2):
    """ 双含磷物种 (4 峰: PO4 双峰 + P2O7 双峰) """
    y_p1_32 = pseudo_voigt(x, p1_pos, p1_h, fwhm_p1)
    y_p1_12 = pseudo_voigt(x, p1_pos + split, p1_h * 0.5, fwhm_p1)
    y_p2_32 = pseudo_voigt(x, p2_pos, p2_h, fwhm_p2)
    y_p2_12 = pseudo_voigt(x, p2_pos + split, p2_h * 0.5, fwhm_p2)
    return y_p1_32 + y_p1_12 + y_p2_32 + y_p2_12


class XPSFitterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("XPS 多元素自动分峰分析系统 (Fe 2p / P 2p 物理约束与完整数据导出版)")
        self.resize(1340, 900)

        self.raw_x = None
        self.raw_y = None
        self.raw_matrix = None
        self.fit_x = None
        self.fit_y = None
        self.fit_bg = None
        
        # 保存最近一次成功的拟合结果用于导出
        self.last_fit_export_data = None

        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        left_panel = QVBoxLayout()

        # 1. 数据加载与模式选择
        file_group = QGroupBox("1. 数据加载与分析轨道")
        file_layout = QVBoxLayout()
        
        self.combo_element = QComboBox()
        self.combo_element.addItems([
            "Fe 2p (Fe²⁺ / Fe³⁺ / Satellites)", 
            "P 2p (单一物种: PO₄³⁻ 单相 2 峰)", 
            "P 2p (混合物种: PO₄³⁻ + P₂O₇⁴⁻ 双相 4 峰)"
        ])
        self.combo_element.currentIndexChanged.connect(self.switch_element_mode)

        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("读取数据文件")
        self.btn_load.clicked.connect(self.load_file)
        self.btn_paste = QPushButton("粘贴剪贴板")
        self.btn_paste.clicked.connect(self.load_from_clipboard)
        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_paste)

        self.combo_dataset = QComboBox()
        self.combo_dataset.addItems(["数据集 A (列1, 列2)", "数据集 B (列3, 列4)"])
        self.combo_dataset.currentIndexChanged.connect(self.switch_dataset)

        file_layout.addWidget(self.combo_element)
        file_layout.addLayout(btn_layout)
        file_layout.addWidget(self.combo_dataset)
        file_group.setLayout(file_layout)
        left_panel.addWidget(file_group)

        # 2. 结合能区间设定与背景控制
        region_group = QGroupBox("2. 区间与背景控制")
        region_layout = QFormLayout()

        self.spin_range_min = QDoubleSpinBox()
        self.spin_range_min.setRange(100.0, 900.0)
        self.spin_range_min.setValue(706.0)
        self.spin_range_min.valueChanged.connect(self.update_region)

        self.spin_range_max = QDoubleSpinBox()
        self.spin_range_max.setRange(100.0, 900.0)
        self.spin_range_max.setValue(736.0)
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

        region_layout.addRow("Min BE (eV):", self.spin_range_min)
        region_layout.addRow("Max BE (eV):", self.spin_range_max)
        region_layout.addRow("端点平滑点数:", self.spin_bg_window)
        region_layout.addRow("背景上下平移:", self.spin_bg_offset)
        region_group.setLayout(region_layout)
        left_panel.addWidget(region_group)

        # 3. 参数配置面板
        self.stacked_params = QStackedWidget()

        # [页 0] Fe 2p 参数页
        page_fe = QWidget()
        layout_fe = QVBoxLayout(page_fe)
        layout_fe.setContentsMargins(0, 0, 0, 0)
        
        pos_fe_group = QGroupBox("3. Fe 2p 峰位 (BE) 预设 (eV)")
        pos_fe_layout = QFormLayout()
        self.spin_fe2_pos = QDoubleSpinBox()
        self.spin_fe2_pos.setRange(708.5, 710.5); self.spin_fe2_pos.setValue(709.3)
        self.spin_fe3_pos = QDoubleSpinBox()
        self.spin_fe3_pos.setRange(710.8, 712.5); self.spin_fe3_pos.setValue(711.4)
        self.spin_sat1_pos = QDoubleSpinBox()
        self.spin_sat1_pos.setRange(715.0, 720.0); self.spin_sat1_pos.setValue(716.2)
        self.spin_fe_split = QDoubleSpinBox()
        self.spin_fe_split.setRange(13.0, 14.5); self.spin_fe_split.setValue(13.62)
        pos_fe_layout.addRow("Fe²⁺ 2p3/2 初值:", self.spin_fe2_pos)
        pos_fe_layout.addRow("Fe³⁺ 2p3/2 初值:", self.spin_fe3_pos)
        pos_fe_layout.addRow("Sat1 卫星峰初值:", self.spin_sat1_pos)
        pos_fe_layout.addRow("裂分能 (Split):", self.spin_fe_split)
        pos_fe_group.setLayout(pos_fe_layout)

        fwhm_fe_group = QGroupBox("4. Fe 2p 半峰宽 (FWHM) 约束")
        fwhm_fe_layout = QFormLayout()
        self.spin_fe2_fwhm = QDoubleSpinBox()
        self.spin_fe2_fwhm.setRange(1.0, 4.0); self.spin_fe2_fwhm.setValue(1.90)
        self.spin_fe3_fwhm = QDoubleSpinBox()
        self.spin_fe3_fwhm.setRange(1.0, 4.0); self.spin_fe3_fwhm.setValue(2.50)
        self.spin_sat1_fwhm = QDoubleSpinBox()
        self.spin_sat1_fwhm.setRange(2.5, 8.0); self.spin_sat1_fwhm.setValue(4.50)
        self.spin_sat2_fwhm = QDoubleSpinBox()
        self.spin_sat2_fwhm.setRange(2.5, 9.0); self.spin_sat2_fwhm.setValue(5.50)
        fwhm_fe_layout.addRow("Fe²⁺ FWHM:", self.spin_fe2_fwhm)
        fwhm_fe_layout.addRow("Fe³⁺ FWHM:", self.spin_fe3_fwhm)
        fwhm_fe_layout.addRow("Sat1 FWHM:", self.spin_sat1_fwhm)
        fwhm_fe_layout.addRow("Sat2 FWHM:", self.spin_sat2_fwhm)
        fwhm_fe_group.setLayout(fwhm_fe_layout)

        layout_fe.addWidget(pos_fe_group)
        layout_fe.addWidget(fwhm_fe_group)
        self.stacked_params.addWidget(page_fe)

        # [页 1] P 2p 单物种 (2 峰) 参数页
        page_p_single = QWidget()
        layout_p_s = QVBoxLayout(page_p_single)
        layout_p_s.setContentsMargins(0, 0, 0, 0)

        pos_ps_group = QGroupBox("3. P 2p 单相峰位预设 (eV)")
        pos_ps_layout = QFormLayout()
        self.spin_ps_pos = QDoubleSpinBox()
        self.spin_ps_pos.setRange(131.0, 136.0); self.spin_ps_pos.setSingleStep(0.05); self.spin_ps_pos.setValue(133.20)
        self.spin_ps_split = QDoubleSpinBox()
        self.spin_ps_split.setRange(0.80, 0.90); self.spin_ps_split.setSingleStep(0.01); self.spin_ps_split.setValue(0.84)
        pos_ps_layout.addRow("PO₄³⁻ 2p3/2 初值:", self.spin_ps_pos)
        pos_ps_layout.addRow("裂分能 (Split):", self.spin_ps_split)
        pos_ps_group.setLayout(pos_ps_layout)

        fwhm_ps_group = QGroupBox("4. P 2p 半峰宽 (FWHM) 约束")
        fwhm_ps_layout = QFormLayout()
        self.spin_ps_fwhm = QDoubleSpinBox()
        self.spin_ps_fwhm.setRange(0.6, 2.5); self.spin_ps_fwhm.setSingleStep(0.05); self.spin_ps_fwhm.setValue(1.25)
        fwhm_ps_layout.addRow("PO₄³⁻ FWHM (eV):", self.spin_ps_fwhm)
        fwhm_ps_group.setLayout(fwhm_ps_layout)

        layout_p_s.addWidget(pos_ps_group)
        layout_p_s.addWidget(fwhm_ps_group)
        self.stacked_params.addWidget(page_p_single)

        # [页 2] P 2p 双物种 (4 峰) 参数页
        page_p_dual = QWidget()
        layout_p_d = QVBoxLayout(page_p_dual)
        layout_p_d.setContentsMargins(0, 0, 0, 0)

        pos_pd_group = QGroupBox("3. P 2p 混合双相峰位预设 (eV)")
        pos_pd_layout = QFormLayout()
        self.spin_pd_p1_pos = QDoubleSpinBox()
        self.spin_pd_p1_pos.setRange(131.0, 134.5); self.spin_pd_p1_pos.setSingleStep(0.05); self.spin_pd_p1_pos.setValue(133.15)
        self.spin_pd_p2_pos = QDoubleSpinBox()
        self.spin_pd_p2_pos.setRange(133.0, 136.0); self.spin_pd_p2_pos.setSingleStep(0.05); self.spin_pd_p2_pos.setValue(134.00)
        self.spin_pd_split = QDoubleSpinBox()
        self.spin_pd_split.setRange(0.80, 0.90); self.spin_pd_split.setSingleStep(0.01); self.spin_pd_split.setValue(0.84)
        pos_pd_layout.addRow("PO₄³⁻ 2p3/2 初值:", self.spin_pd_p1_pos)
        pos_pd_layout.addRow("P₂O₇⁴⁻ 2p3/2 初值:", self.spin_pd_p2_pos)
        pos_pd_layout.addRow("裂分能 (Split):", self.spin_pd_split)
        pos_pd_group.setLayout(pos_pd_layout)

        fwhm_pd_group = QGroupBox("4. P 2p 半峰宽 (FWHM) 约束")
        fwhm_pd_layout = QFormLayout()
        self.spin_pd_p1_fwhm = QDoubleSpinBox()
        self.spin_pd_p1_fwhm.setRange(0.6, 2.5); self.spin_pd_p1_fwhm.setSingleStep(0.05); self.spin_pd_p1_fwhm.setValue(1.15)
        self.spin_pd_p2_fwhm = QDoubleSpinBox()
        self.spin_pd_p2_fwhm.setRange(0.6, 2.5); self.spin_pd_p2_fwhm.setSingleStep(0.05); self.spin_pd_p2_fwhm.setValue(1.20)
        fwhm_pd_layout.addRow("PO₄³⁻ FWHM (eV):", self.spin_pd_p1_fwhm)
        fwhm_pd_layout.addRow("P₂O₇⁴⁻ FWHM (eV):", self.spin_pd_p2_fwhm)
        fwhm_pd_group.setLayout(fwhm_pd_layout)

        layout_p_d.addWidget(pos_pd_group)
        layout_p_d.addWidget(fwhm_pd_group)
        self.stacked_params.addWidget(page_p_dual)

        left_panel.addWidget(self.stacked_params)

        # 4. 执行运算与数据导出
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
        left_widget.setFixedWidth(380)
        main_layout.addWidget(left_widget)

        self.figure, self.ax = plt.subplots(figsize=(7.5, 5.5), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas)

    def switch_element_mode(self):
        mode = self.combo_element.currentIndex()
        self.stacked_params.setCurrentIndex(mode)
        if mode == 0:    # Fe 2p
            self.spin_range_min.setValue(706.0)
            self.spin_range_max.setValue(736.0)
        else:            # P 2p (单相或双相)
            self.spin_range_min.setValue(128.0)
            self.spin_range_max.setValue(138.0)
        self.update_region()

    def process_data_matrix(self, matrix):
        self.raw_matrix = matrix
        self.switch_dataset()

    def load_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "选择数据文件", "", "Text Files (*.txt *.dat *.csv);;All Files (*)")
        if file_path:
            try:
                data = np.loadtxt(file_path)
                self.process_data_matrix(data)
            except Exception as e:
                QMessageBox.critical(self, "读取错误", f"文件解析失败: {str(e)}")

    def load_from_clipboard(self):
        clipboard = QApplication.clipboard().text().strip()
        if clipboard:
            try:
                data = np.loadtxt(io.StringIO(clipboard))
                self.process_data_matrix(data)
            except Exception as e:
                QMessageBox.critical(self, "解析错误", f"剪贴板格式不正确: {str(e)}")

    def switch_dataset(self):
        if self.raw_matrix is None: return
        mode = self.combo_dataset.currentIndex()
        if mode == 0:
            x, y = self.raw_matrix[:, 0], self.raw_matrix[:, 1]
        else:
            if self.raw_matrix.shape[1] < 4: return
            x, y = self.raw_matrix[:, 2], self.raw_matrix[:, 3]

        sort_idx = np.argsort(x)[::-1]
        self.raw_x, self.raw_y = x[sort_idx], y[sort_idx]
        self.update_region()

    def update_region(self):
        if self.raw_x is None: return
        min_be, max_be = self.spin_range_min.value(), self.spin_range_max.value()
        mask = (self.raw_x >= min_be) & (self.raw_x <= max_be)
        self.fit_x, self.fit_y = self.raw_x[mask], self.raw_y[mask]

        if len(self.fit_x) > 5:
            win = self.spin_bg_window.value()
            off = self.spin_bg_offset.value()
            self.fit_bg = compute_iterative_shirley_bg(self.fit_x, self.fit_y, window=win, bg_offset=off)
            self.plot_preview()

    def plot_preview(self):
        self.ax.clear()
        self.ax.plot(self.fit_x, self.fit_y, color='#888888', linewidth=1.0, alpha=0.7, label='Raw Data')
        self.ax.plot(self.fit_x, self.fit_bg, color='#f59e0b', linestyle='-', linewidth=2.0, label='Iterative Shirley BG')
        self.ax.set_xlabel('Binding Energy (eV)', fontsize=12, fontweight='bold')
        self.ax.set_ylabel('Intensity (a.u.)', fontsize=12, fontweight='bold')
        self.ax.invert_xaxis()
        self.ax.set_yticks([])
        self.ax.legend(frameon=False)
        self.canvas.draw()

    def run_fit(self):
        if self.fit_x is None or len(self.fit_x) < 10: return

        y_net = np.maximum(self.fit_y - self.fit_bg, 0)
        max_y = np.max(y_net)
        elem_mode = self.combo_element.currentIndex()

        trapz_func = getattr(np, 'trapezoid', getattr(np, 'trapz', None))

        try:
            if elem_mode == 0:  # ================= Fe 2p 拟合 =================
                fe2_pos_init = self.spin_fe2_pos.value()
                fe3_pos_init = self.spin_fe3_pos.value()
                sat1_pos_init = self.spin_sat1_pos.value()
                split_init = self.spin_fe_split.value()

                fwhm_fe2_in = self.spin_fe2_fwhm.value()
                fwhm_fe3_in = self.spin_fe3_fwhm.value()
                fwhm_sat1_in = self.spin_sat1_fwhm.value()
                fwhm_sat2_in = self.spin_sat2_fwhm.value()

                p0 = [fe2_pos_init, max_y * 0.45, fe3_pos_init, max_y * 0.55, sat1_pos_init, max_y * 0.20, split_init,
                      fwhm_fe2_in, fwhm_fe3_in, fwhm_sat1_in, fwhm_sat2_in, 0.65, 1.30, 0.75]

                bounds_lower = [708.8, 0.0, 710.8, 0.0, 715.2, 0.0, 13.40, 1.4, 1.8, 3.0, 3.5, 0.45, 1.10, 0.30]
                bounds_upper = [709.6, max_y * 1.5, 711.8, max_y * 1.5, 718.5, max_y * 0.6, 13.85, 2.3, 2.8, 7.0, 8.0, 0.95, 1.60, 1.20]

                popt, _ = curve_fit(fe2p_6peak_constrained_model, self.fit_x, y_net, p0=p0, bounds=(bounds_lower, bounds_upper))
                fe2_pos, fe2_h, fe3_pos, fe3_h, sat1_pos, sat1_h, split, fwhm_fe2, fwhm_fe3, fwhm_sat1, fwhm_sat2, ratio_12, fwhm_12_factor, sat2_h_ratio = popt
                
                fwhm_fe2_12 = fwhm_fe2 * fwhm_12_factor
                fwhm_fe3_12 = fwhm_fe3 * fwhm_12_factor

                y_fe2_32 = pseudo_voigt(self.fit_x, fe2_pos, fe2_h, fwhm_fe2)
                y_fe3_32 = pseudo_voigt(self.fit_x, fe3_pos, fe3_h, fwhm_fe3)
                y_fe2_12 = pseudo_voigt(self.fit_x, fe2_pos + split, fe2_h * ratio_12, fwhm_fe2_12)
                y_fe3_12 = pseudo_voigt(self.fit_x, fe3_pos + split, fe3_h * ratio_12, fwhm_fe3_12)
                y_sat1   = pseudo_voigt(self.fit_x, sat1_pos, sat1_h, fwhm_sat1)
                y_sat2   = pseudo_voigt(self.fit_x, sat1_pos + split, sat1_h * sat2_h_ratio, fwhm_sat2)

                y_total = y_fe2_32 + y_fe3_32 + y_fe2_12 + y_fe3_12 + y_sat1 + y_sat2 + self.fit_bg

                # 计算叠加背底后的绝对分峰数据 (未扣除背底)
                y_fe2_32_abs = y_fe2_32 + self.fit_bg
                y_fe3_32_abs = y_fe3_32 + self.fit_bg
                y_sat1_abs   = y_sat1 + self.fit_bg
                y_fe2_12_abs = y_fe2_12 + self.fit_bg
                y_fe3_12_abs = y_fe3_12 + self.fit_bg
                y_sat2_abs   = y_sat2 + self.fit_bg

                area_fe2 = trapz_func(y_fe2_32, self.fit_x)
                area_fe3 = trapz_func(y_fe3_32, self.fit_x)
                pct_fe2 = (area_fe2 / (area_fe2 + area_fe3)) * 100
                pct_fe3 = 100.0 - pct_fe2

                peaks_config = [
                    (y_fe2_32, '#0284c7', '#38bdf8'), (y_fe3_32, '#ea580c', '#fb923c'), 
                    (y_sat1,   '#059669', '#34d399'), (y_fe2_12, '#0284c7', '#38bdf8'), 
                    (y_fe3_12, '#ea580c', '#fb923c'), (y_sat2,   '#059669', '#34d399')
                ]

                labels_info = [
                    (fe2_pos, np.max(y_fe2_32_abs), f'{fe2_pos:.2f} $\\mathrm{{(Fe^{{2+}})}}$', '#0284c7'),
                    (fe3_pos, np.max(y_fe3_32_abs), f'{fe3_pos:.2f} $\\mathrm{{(Fe^{{3+}})}}$', '#ea580c'),
                    (sat1_pos, np.max(y_sat1_abs), f'{sat1_pos:.2f} (Sat)', '#059669')
                ]

                # 记录导出结构：分峰全部导出为带背底的绝对强度
                self.last_fit_export_data = {
                    "headers": [
                        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
                        "Fe2+_2p3_2", "Fe3+_2p3_2", "Sat1_2p3_2", "Fe2+_2p1_2", "Fe3+_2p1_2", "Sat2_2p1_2"
                    ],
                    "columns": [
                        self.fit_x, self.fit_y, self.fit_bg, y_total,
                        y_fe2_32_abs, y_fe3_32_abs, y_sat1_abs, y_fe2_12_abs, y_fe3_12_abs, y_sat2_abs
                    ]
                }

                res_str = (
                    f"===== Fe 2p 拟合结果 (物理约束版) =====\n\n"
                    f"• Fe²⁺ 2p3/2: {fe2_pos:.2f} eV (FWHM: {fwhm_fe2:.2f})\n"
                    f"• Fe³⁺ 2p3/2: {fe3_pos:.2f} eV (FWHM: {fwhm_fe3:.2f})\n"
                    f"• Sat1 (2p3/2): {sat1_pos:.2f} eV (FWHM: {fwhm_sat1:.2f})\n"
                    f"• 裂分能 (Split): {split:.2f} eV\n"
                    f"• Sat2 (2p1/2): {sat1_pos+split:.2f} eV (FWHM: {fwhm_sat2:.2f})\n\n"
                    f"==== 价态相对占比 ====\n"
                    f"• Fe²⁺ 相对占比: {pct_fe2:.1f} %\n"
                    f"• Fe³⁺ 相对占比: {pct_fe3:.1f} %\n"
                )

            elif elem_mode == 1:  # ================= P 2p 单物种 (2 峰) =================
                p_pos_in = self.spin_ps_pos.value()
                split_in = self.spin_ps_split.value()
                fwhm_p_in = self.spin_ps_fwhm.value()

                p0 = [p_pos_in, max_y * 0.90, split_in, fwhm_p_in]
                bounds_lower = [132.0, 0.0, 0.83, 0.70]
                bounds_upper = [134.5, max_y * 1.5, 0.88, 1.80]

                popt, _ = curve_fit(p2p_2peak_single_model, self.fit_x, y_net, p0=p0, bounds=(bounds_lower, bounds_upper))
                p_pos, p_h, split, fwhm_p = popt

                y_p_32 = pseudo_voigt(self.fit_x, p_pos, p_h, fwhm_p)
                y_p_12 = pseudo_voigt(self.fit_x, p_pos + split, p_h * 0.5, fwhm_p)
                y_total = y_p_32 + y_p_12 + self.fit_bg

                # 计算叠加背底后的绝对分峰数据 (未扣除背底)
                y_p_32_abs = y_p_32 + self.fit_bg
                y_p_12_abs = y_p_12 + self.fit_bg

                area_total = trapz_func(y_p_32 + y_p_12, self.fit_x)

                peaks_config = [
                    (y_p_32, '#0284c7', '#38bdf8'), # PO4 2p3/2
                    (y_p_12, '#0284c7', '#93c5fd')  # PO4 2p1/2
                ]

                labels_info = [
                    (p_pos, np.max(y_p_32_abs), f'{p_pos:.2f} $\\mathrm{{(PO_4^{{3-}})}}$', '#0284c7')
                ]

                self.last_fit_export_data = {
                    "headers": [
                        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
                        "PO4_2p3_2", "PO4_2p1_2"
                    ],
                    "columns": [
                        self.fit_x, self.fit_y, self.fit_bg, y_total,
                        y_p_32_abs, y_p_12_abs
                    ]
                }

                res_str = (
                    f"===== P 2p 拟合结果 (单相标准物理约束) =====\n\n"
                    f"• PO₄³⁻ 2p3/2: {p_pos:.2f} eV (FWHM: {fwhm_p:.2f} eV)\n"
                    f"• PO₄³⁻ 2p1/2: {p_pos+split:.2f} eV (锁定 0.5× 面积比)\n"
                    f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n"
                    f"• 总吸收峰面积: {area_total:.1f}\n"
                )

            else:  # ================= P 2p 双物种 (4 峰) =================
                p1_pos_in = self.spin_pd_p1_pos.value()
                p2_pos_in = self.spin_pd_p2_pos.value()
                split_in = self.spin_pd_split.value()
                fwhm_p1_in = self.spin_pd_p1_fwhm.value()
                fwhm_p2_in = self.spin_pd_p2_fwhm.value()

                p0 = [p1_pos_in, max_y * 0.60, p2_pos_in, max_y * 0.40, split_in, fwhm_p1_in, fwhm_p2_in]
                bounds_lower = [132.2, 0.0, 133.3, 0.0, 0.83, 0.70, 0.70]
                bounds_upper = [133.6, max_y * 1.5, 134.9, max_y * 1.5, 0.88, 1.80, 1.80]

                popt, _ = curve_fit(p2p_4peak_dual_model, self.fit_x, y_net, p0=p0, bounds=(bounds_lower, bounds_upper))
                p1_pos, p1_h, p2_pos, p2_h, split, fwhm_p1, fwhm_p2 = popt

                y_p1_32 = pseudo_voigt(self.fit_x, p1_pos, p1_h, fwhm_p1)
                y_p1_12 = pseudo_voigt(self.fit_x, p1_pos + split, p1_h * 0.5, fwhm_p1)
                y_p2_32 = pseudo_voigt(self.fit_x, p2_pos, p2_h, fwhm_p2)
                y_p2_12 = pseudo_voigt(self.fit_x, p2_pos + split, p2_h * 0.5, fwhm_p2)

                y_total = y_p1_32 + y_p1_12 + y_p2_32 + y_p2_12 + self.fit_bg

                # 计算叠加背底后的绝对分峰数据 (未扣除背底)
                y_p1_32_abs = y_p1_32 + self.fit_bg
                y_p1_12_abs = y_p1_12 + self.fit_bg
                y_p2_32_abs = y_p2_32 + self.fit_bg
                y_p2_12_abs = y_p2_12 + self.fit_bg

                area_p1 = trapz_func(y_p1_32 + y_p1_12, self.fit_x)
                area_p2 = trapz_func(y_p2_32 + y_p2_12, self.fit_x)
                pct_p1 = (area_p1 / (area_p1 + area_p2)) * 100
                pct_p2 = 100.0 - pct_p1

                peaks_config = [
                    (y_p1_32, '#0284c7', '#38bdf8'), # PO4 2p3/2
                    (y_p1_12, '#0284c7', '#93c5fd'), # PO4 2p1/2
                    (y_p2_32, '#7c3aed', '#a78bfa'), # P2O7 2p3/2
                    (y_p2_12, '#7c3aed', '#c4b5fd')  # P2O7 2p1/2
                ]

                labels_info = [
                    (p1_pos, np.max(y_p1_32_abs), f'{p1_pos:.2f} $\\mathrm{{(PO_4^{{3-}})}}$', '#0284c7'),
                    (p2_pos, np.max(y_p2_32_abs), f'{p2_pos:.2f} $\\mathrm{{(P_2O_7^{{4-}})}}$', '#7c3aed')
                ]

                self.last_fit_export_data = {
                    "headers": [
                        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
                        "PO4_2p3_2", "PO4_2p1_2", "P2O7_2p3_2", "P2O7_2p1_2"
                    ],
                    "columns": [
                        self.fit_x, self.fit_y, self.fit_bg, y_total,
                        y_p1_32_abs, y_p1_12_abs, y_p2_32_abs, y_p2_12_abs
                    ]
                }

                res_str = (
                    f"===== P 2p 拟合结果 (双相标准物理约束) =====\n\n"
                    f"• PO₄³⁻ 2p3/2: {p1_pos:.2f} eV (FWHM: {fwhm_p1:.2f} eV)\n"
                    f"• PO₄³⁻ 2p1/2: {p1_pos+split:.2f} eV (锁定 0.5× 面积比)\n"
                    f"• P₂O₇⁴⁻ 2p3/2: {p2_pos:.2f} eV (FWHM: {fwhm_p2:.2f} eV)\n"
                    f"• P₂O₇⁴⁻ 2p1/2: {p2_pos+split:.2f} eV (锁定 0.5× 面积比)\n"
                    f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n\n"
                    f"==== 物种相对占比 ====\n"
                    f"• 正磷酸根 (PO₄³⁻): {pct_p1:.1f} %\n"
                    f"• 焦磷酸根 (P₂O₇⁴⁻): {pct_p2:.1f} %\n"
                )

            # ===== 绘图展示 =====
            self.ax.clear()
            self.ax.plot(self.fit_x, self.fit_y, color='#94a3b8', linewidth=1.2, zorder=1, label='Raw Data')
            self.ax.plot(self.fit_x, self.fit_bg, color='#eab308', linewidth=1.5, zorder=2, label='Shirley BG')
            self.ax.plot(self.fit_x, y_total, color='#0f766e', linewidth=2.0, zorder=3, label='Total Fit')

            for y_peak, edge_c, fill_c in peaks_config:
                y_abs = y_peak + self.fit_bg
                self.ax.plot(self.fit_x, y_abs, color=edge_c, linewidth=1.0, zorder=4)
                self.ax.fill_between(self.fit_x, self.fit_bg, y_abs, color=fill_c, alpha=0.5, zorder=3)

            for pos_x, top_y, text_label, col in labels_info:
                self.ax.text(pos_x, top_y + max_y * 0.04, text_label, color=col, fontsize=10, ha='center', fontweight='bold')

            self.ax.set_xlabel('Binding Energy (eV)', fontsize=12, fontweight='bold')
            self.ax.set_ylabel('Intensity (a.u.)', fontsize=12, fontweight='bold')
            self.ax.invert_xaxis()
            self.ax.set_yticks([])
            
            for spine in self.ax.spines.values():
                spine.set_linewidth(1.5)

            self.figure.tight_layout()
            self.canvas.draw()
            self.result_text.setText(res_str)

        except Exception as e:
            QMessageBox.critical(self, "拟合未收敛", f"优化未收敛，请检查数据或调整参数初值。\n错误详情: {str(e)}")

    def export_data(self):
        """ 导出拟合数据为 CSV 或 TXT 文件 (所有数据列均保留真实背底基线) """
        if self.last_fit_export_data is None:
            QMessageBox.warning(self, "未拟合", "请先点击【开始高精度拟合】计算出结果后再导出数据！")
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self, "导出拟合数据矩阵", "", "CSV 逗号分隔文件 (*.csv);;TXT 制表符分隔文本 (*.txt);;All Files (*)"
        )

        if not file_path:
            return

        try:
            headers = self.last_fit_export_data["headers"]
            columns = self.last_fit_export_data["columns"]
            data_matrix = np.column_stack(columns)

            is_csv = file_path.lower().endswith(".csv") or ("*.csv" in selected_filter and not file_path.lower().endswith(".txt"))
            if is_csv and not file_path.lower().endswith(".csv"):
                file_path += ".csv"
            elif not is_csv and not file_path.lower().endswith(".txt"):
                file_path += ".txt"

            delimiter = "," if is_csv else "\t"
            header_str = delimiter.join(headers)

            np.savetxt(
                file_path, 
                data_matrix, 
                delimiter=delimiter, 
                header=header_str, 
                comments='', 
                fmt='%.4f'
            )

            QMessageBox.information(
                self, "导出成功", 
                f"拟合数据矩阵（包含完整基线背底）已成功导出！\n\n文件格式: {'CSV (Excel 逗号分隔)' if is_csv else 'TXT (Origin 制表符分隔)'}\n保存路径: {file_path}"
            )

        except Exception as e:
            QMessageBox.critical(self, "导出失败", f"写入文件时发生错误: {str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = XPSFitterApp()
    window.show()
    sys.exit(app.exec())