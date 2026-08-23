import sys
import io
import numpy as np
from scipy.optimize import curve_fit
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QFileDialog, QComboBox, QDoubleSpinBox, QSpinBox,
    QGroupBox, QFormLayout, QTextEdit, QMessageBox
)
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

# 设置 Matplotlib 字体与样式
plt.rcParams['font.sans-serif'] = ['Arial', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def pseudo_voigt(x, pos, height, fwhm, eta=0.10):
    """ Pseudo-Voigt 峰形函数 (高斯与洛伦兹混合) """
    sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
    gamma = fwhm / 2.0
    gauss = height * np.exp(-((x - pos) ** 2) / (2 * sigma ** 2))
    lorentz = height * (gamma ** 2) / ((x - pos) ** 2 + gamma ** 2)
    return (1 - eta) * gauss + eta * lorentz

def compute_iterative_shirley_bg(x, y, max_iters=30, tol=1e-5, window=7, bg_offset=0.0):
    """ 多重循环迭代 Shirley 背景扣除算法 """
    idx = np.argsort(x)  # 升序排列结合能
    x_s = x[idx]
    y_s = y[idx]
    
    # 端点多点平均，防止边缘噪声尖峰拉低背景
    w = max(1, min(window, len(y_s) // 4))
    l_val = np.mean(y_s[:w])   # 低结合能端 Intensity
    r_val = np.mean(y_s[-w:])  # 高结合能端 Intensity
    
    # 初始猜想：线性背景
    b_s = np.linspace(l_val, r_val, len(x_s))
    
    # Shirley 循环迭代收敛
    for _ in range(max_iters):
        b_old = b_s.copy()
        y_active = np.maximum(y_s - b_s, 0)
        
        # 从高结合能 (Right) 到低结合能 (Left) 累加积分
        cum = np.cumsum(y_active[::-1])[::-1]
        tot = cum[0]
        
        if tot > 0:
            b_s = r_val + (l_val - r_val) * (cum / tot)
        else:
            b_s = np.linspace(l_val, r_val, len(x_s))
            
        if np.max(np.abs(b_s - b_old)) < tol:
            break
            
    # 人为微调背景偏移量
    b_s += bg_offset

    bg = np.zeros_like(y)
    bg[idx] = b_s
    return bg

def fe2p_6peak_constrained_model(x, fe2_pos, fe2_h, fe3_pos, fe3_h, sat1_pos, sat1_h, split,
                                 fwhm_fe2, fwhm_fe3, fwhm_sat1, fwhm_sat2, 
                                 ratio_12, fwhm_12_factor, sat2_h_ratio):
    """
    Fe 2p 六峰严格物理约束模型：
    - 主峰: Fe2+ 2p3/2, Fe3+ 2p3/2, Fe2+ 2p1/2, Fe3+ 2p1/2
    - 卫星峰: Sat1 (2p3/2 Sat), Sat2 (2p1/2 Sat)
    """
    fwhm_fe2_12 = fwhm_fe2 * fwhm_12_factor
    fwhm_fe3_12 = fwhm_fe3 * fwhm_12_factor

    # 1. 2p3/2 主峰
    y_fe2_32 = pseudo_voigt(x, fe2_pos, fe2_h, fwhm_fe2)
    y_fe3_32 = pseudo_voigt(x, fe3_pos, fe3_h, fwhm_fe3)

    # 2. 2p1/2 主峰 (根据自旋轨道裂分能 split 与展宽因子导出)
    y_fe2_12 = pseudo_voigt(x, fe2_pos + split, fe2_h * ratio_12, fwhm_fe2_12)
    y_fe3_12 = pseudo_voigt(x, fe3_pos + split, fe3_h * ratio_12, fwhm_fe3_12)

    # 3. 2p3/2 与 2p1/2 双卫星峰
    y_sat1 = pseudo_voigt(x, sat1_pos, sat1_h, fwhm_sat1)                            
    y_sat2 = pseudo_voigt(x, sat1_pos + split, sat1_h * sat2_h_ratio, fwhm_sat2)    

    return y_fe2_32 + y_fe3_32 + y_fe2_12 + y_fe3_12 + y_sat1 + y_sat2


class XPSFitterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("XPS 自动分峰工具 (Fe 2p 物理约束矫正版)")
        self.resize(1280, 840)

        self.raw_x = None
        self.raw_y = None
        self.raw_matrix = None
        self.fit_x = None
        self.fit_y = None
        self.fit_bg = None

        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        left_panel = QVBoxLayout()

        # 1. 数据加载
        file_group = QGroupBox("1. 数据加载")
        file_layout = QVBoxLayout()
        btn_layout = QHBoxLayout()
        
        self.btn_load = QPushButton("读取文件")
        self.btn_load.clicked.connect(self.load_file)
        self.btn_paste = QPushButton("粘贴剪贴板")
        self.btn_paste.clicked.connect(self.load_from_clipboard)
        
        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_paste)

        self.combo_dataset = QComboBox()
        self.combo_dataset.addItems(["数据集 A (列1, 列2)", "数据集 B (列3, 列4)"])
        self.combo_dataset.currentIndexChanged.connect(self.switch_dataset)

        file_layout.addLayout(btn_layout)
        file_layout.addWidget(self.combo_dataset)
        file_group.setLayout(file_layout)
        left_panel.addWidget(file_group)

        # 2. 结合能区间设定与背景控制
        region_group = QGroupBox("2. 区间与背景控制")
        region_layout = QFormLayout()

        self.spin_range_min = QDoubleSpinBox()
        self.spin_range_min.setRange(690.0, 750.0)
        self.spin_range_min.setValue(706.0)
        self.spin_range_min.valueChanged.connect(self.update_region)

        self.spin_range_max = QDoubleSpinBox()
        self.spin_range_max.setRange(690.0, 750.0)
        self.spin_range_max.setValue(736.0)
        self.spin_range_max.valueChanged.connect(self.update_region)

        self.spin_bg_window = QSpinBox()
        self.spin_bg_window.setRange(1, 20)
        self.spin_bg_window.setValue(7)
        self.spin_bg_window.valueChanged.connect(self.update_region)

        self.spin_bg_offset = QDoubleSpinBox()
        self.spin_bg_offset.setRange(-5000.0, 5000.0)
        self.spin_bg_offset.setSingleStep(10.0)
        self.spin_bg_offset.setValue(0.0)
        self.spin_bg_offset.valueChanged.connect(self.update_region)

        region_layout.addRow("Min BE (eV):", self.spin_range_min)
        region_layout.addRow("Max BE (eV):", self.spin_range_max)
        region_layout.addRow("端点平滑点数:", self.spin_bg_window)
        region_layout.addRow("背景上下平移:", self.spin_bg_offset)
        region_group.setLayout(region_layout)
        left_panel.addWidget(region_group)

        # 3. 峰位 (BE) 物理初值 (约束 Fe2+ 在 709.3 eV 附近)
        pos_group = QGroupBox("3. 峰位 (BE) 预设 (eV)")
        pos_layout = QFormLayout()

        self.spin_pos_fe2_init = QDoubleSpinBox()
        self.spin_pos_fe2_init.setRange(708.5, 710.5)
        self.spin_pos_fe2_init.setSingleStep(0.1)
        self.spin_pos_fe2_init.setValue(709.3)  # 设定标准 Fe2+ 物理位置初值

        self.spin_pos_fe3_init = QDoubleSpinBox()
        self.spin_pos_fe3_init.setRange(710.8, 712.0)
        self.spin_pos_fe3_init.setSingleStep(0.1)
        self.spin_pos_fe3_init.setValue(711.4)  # 锁死 Fe3+ 初值 711.4 eV

        self.spin_pos_sat1_init = QDoubleSpinBox()
        self.spin_pos_sat1_init.setRange(715.2, 720.0)
        self.spin_pos_sat1_init.setSingleStep(0.2)
        self.spin_pos_sat1_init.setValue(716.2)  # Sat1 物理峰位

        self.spin_split_init = QDoubleSpinBox()
        self.spin_split_init.setRange(13.0, 14.5)
        self.spin_split_init.setSingleStep(0.05)
        self.spin_split_init.setValue(13.62)

        pos_layout.addRow("Fe²⁺ 2p3/2 初值:", self.spin_pos_fe2_init)
        pos_layout.addRow("Fe³⁺ 2p3/2 初值:", self.spin_pos_fe3_init)
        pos_layout.addRow("Sat1 卫星峰初值:", self.spin_pos_sat1_init)
        pos_layout.addRow("裂分能 (Split):", self.spin_split_init)
        pos_group.setLayout(pos_layout)
        left_panel.addWidget(pos_group)

        # 4. 半峰宽 (FWHM) 约束
        fwhm_group = QGroupBox("4. 半峰宽 (FWHM) 约束 (eV)")
        fwhm_layout = QFormLayout()

        self.spin_fwhm_fe2 = QDoubleSpinBox()
        self.spin_fwhm_fe2.setRange(1.0, 4.0)
        self.spin_fwhm_fe2.setValue(1.90)  # 微调：压低 Fe2+ FWHM 防止其吞噬 Fe3+ 面积

        self.spin_fwhm_fe3 = QDoubleSpinBox()
        self.spin_fwhm_fe3.setRange(1.0, 4.0)
        self.spin_fwhm_fe3.setValue(2.50)  # 微调：允许 Fe3+ 适度展宽覆盖 711-712 eV

        self.spin_fwhm_sat1 = QDoubleSpinBox()
        self.spin_fwhm_sat1.setRange(2.5, 8.0)
        self.spin_fwhm_sat1.setValue(4.50)

        self.spin_fwhm_sat2 = QDoubleSpinBox()
        self.spin_fwhm_sat2.setRange(2.5, 9.0)
        self.spin_fwhm_sat2.setValue(5.50)

        fwhm_layout.addRow("Fe²⁺ FWHM:", self.spin_fwhm_fe2)
        fwhm_layout.addRow("Fe³⁺ FWHM:", self.spin_fwhm_fe3)
        fwhm_layout.addRow("Sat1 FWHM:", self.spin_fwhm_sat1)
        fwhm_layout.addRow("Sat2 FWHM:", self.spin_fwhm_sat2)
        fwhm_group.setLayout(fwhm_layout)
        left_panel.addWidget(fwhm_group)

        # 5. 执行运算
        fit_group = QGroupBox("5. 执行运算")
        fit_layout = QVBoxLayout()
        
        self.btn_fit = QPushButton("开始高精度分峰")
        self.btn_fit.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 10px; border-radius: 4px;")
        self.btn_fit.clicked.connect(self.run_fit)

        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        
        fit_layout.addWidget(self.btn_fit)
        fit_layout.addWidget(self.result_text)
        fit_group.setLayout(fit_layout)
        left_panel.addWidget(fit_group)

        left_widget = QWidget()
        left_widget.setLayout(left_panel)
        left_widget.setFixedWidth(360)
        main_layout.addWidget(left_widget)

        self.figure, self.ax = plt.subplots(figsize=(7, 5.5), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas)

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

        fe2_pos_init = self.spin_pos_fe2_init.value()
        fe3_pos_init = self.spin_pos_fe3_init.value()
        sat1_pos_init = self.spin_pos_sat1_init.value()
        split_init = self.spin_split_init.value()

        fwhm_fe2_in = self.spin_fwhm_fe2.value()
        fwhm_fe3_in = self.spin_fwhm_fe3.value()
        fwhm_sat1_in = self.spin_fwhm_sat1.value()
        fwhm_sat2_in = self.spin_fwhm_sat2.value()

        # 初始参数设定
        p0 = [fe2_pos_init, max_y * 0.45, fe3_pos_init, max_y * 0.55, sat1_pos_init, max_y * 0.20, split_init,
              fwhm_fe2_in, fwhm_fe3_in, fwhm_sat1_in, fwhm_sat2_in, 0.65, 1.30, 0.75]

        # ===== 核心修正：严格限制 Fe2+ 上限在 709.60 eV =====
        bounds_lower = [
            708.8, 0.0,            # Fe2+ pos (下限 708.8 eV)
            710.8, 0.0,            # Fe3+ pos (下限 710.8 eV)
            715.2, 0.0,            # Sat1 pos (下限 715.2 eV)
            13.40,                 # Split
            1.4, 1.8, 3.0, 3.5,    # FWHM 下限
            0.45, 1.10, 0.30       # 协同因子
        ]
        
        bounds_upper = [
            709.6, max_y * 1.5,    # 【关键修正】Fe2+ 上限卡死在 709.60 eV，防止漂移至 710.16 eV 抢占 Fe3+ 面积！
            711.8, max_y * 1.5,    # Fe3+ 上限 711.80 eV
            718.5, max_y * 0.6,    # Sat1 上限 718.50 eV
            13.85,                 # Split
            2.3, 2.8, 7.0, 8.0,    # FWHM 上限 (限制 Fe2+ 展宽 <= 2.3 eV)
            0.95, 1.60, 1.20       # 协同因子
        ]

        try:
            popt, _ = curve_fit(fe2p_6peak_constrained_model, self.fit_x, y_net, p0=p0, bounds=(bounds_lower, bounds_upper))

            fe2_pos, fe2_h, fe3_pos, fe3_h, sat1_pos, sat1_h, split, fwhm_fe2, fwhm_fe3, fwhm_sat1, fwhm_sat2, ratio_12, fwhm_12_factor, sat2_h_ratio = popt
            
            fwhm_fe2_12 = fwhm_fe2 * fwhm_12_factor
            fwhm_fe3_12 = fwhm_fe3 * fwhm_12_factor

            # 计算各个分峰子曲线
            y_fe2_32 = pseudo_voigt(self.fit_x, fe2_pos, fe2_h, fwhm_fe2)
            y_fe3_32 = pseudo_voigt(self.fit_x, fe3_pos, fe3_h, fwhm_fe3)
            y_fe2_12 = pseudo_voigt(self.fit_x, fe2_pos + split, fe2_h * ratio_12, fwhm_fe2_12)
            y_fe3_12 = pseudo_voigt(self.fit_x, fe3_pos + split, fe3_h * ratio_12, fwhm_fe3_12)
            y_sat1   = pseudo_voigt(self.fit_x, sat1_pos, sat1_h, fwhm_sat1)
            y_sat2   = pseudo_voigt(self.fit_x, sat1_pos + split, sat1_h * sat2_h_ratio, fwhm_sat2)

            y_total = y_fe2_32 + y_fe3_32 + y_fe2_12 + y_fe3_12 + y_sat1 + y_sat2 + self.fit_bg

            # 积分计算 Fe2+/Fe3+ 相对占比
            trapz_func = getattr(np, 'trapezoid', getattr(np, 'trapz', None))
            area_fe2 = trapz_func(y_fe2_32, self.fit_x)
            area_fe3 = trapz_func(y_fe3_32, self.fit_x)
            pct_fe2 = (area_fe2 / (area_fe2 + area_fe3)) * 100
            pct_fe3 = 100.0 - pct_fe2

            # 绘图
            self.ax.clear()
            self.ax.plot(self.fit_x, self.fit_y, color='#94a3b8', linewidth=1.2, zorder=1, label='Raw Data')
            self.ax.plot(self.fit_x, self.fit_bg, color='#eab308', linewidth=1.5, zorder=2, label='Shirley BG')
            self.ax.plot(self.fit_x, y_total, color='#0f766e', linewidth=2.0, zorder=3, label='Total Fit')

            peaks_config = [
                (y_fe2_32, '#0284c7', '#38bdf8'), 
                (y_fe3_32, '#ea580c', '#fb923c'), 
                (y_sat1,   '#059669', '#34d399'), 
                (y_fe2_12, '#0284c7', '#38bdf8'), 
                (y_fe3_12, '#ea580c', '#fb923c'),
                (y_sat2,   '#059669', '#34d399')
            ]

            for y_peak, edge_c, fill_c in peaks_config:
                y_abs = y_peak + self.fit_bg
                self.ax.plot(self.fit_x, y_abs, color=edge_c, linewidth=1.0, zorder=4)
                self.ax.fill_between(self.fit_x, self.fit_bg, y_abs, color=fill_c, alpha=0.5, zorder=3)

            # 标注拟合数值
            self.ax.text(fe2_pos, np.max(y_fe2_32 + self.fit_bg) + max_y*0.04, f'{fe2_pos:.2f}', color='#0284c7', fontsize=10, ha='center', fontweight='bold')
            self.ax.text(fe3_pos, np.max(y_fe3_32 + self.fit_bg) + max_y*0.04, f'{fe3_pos:.2f}', color='#ea580c', fontsize=10, ha='center', fontweight='bold')
            self.ax.text(sat1_pos, np.max(y_sat1 + self.fit_bg) + max_y*0.04, f'{sat1_pos:.2f}', color='#059669', fontsize=10, ha='center', fontweight='bold')

            self.ax.set_xlabel('Binding Energy (eV)', fontsize=12, fontweight='bold')
            self.ax.set_ylabel('Intensity (a.u.)', fontsize=12, fontweight='bold')
            self.ax.invert_xaxis()
            self.ax.set_yticks([])
            
            for spine in self.ax.spines.values():
                spine.set_linewidth(1.5)

            self.figure.tight_layout()
            self.canvas.draw()

            res_str = (
                f"===== 拟合结果 (物理约束矫正版) =====\n\n"
                f"• Fe²⁺ 2p3/2: {fe2_pos:.2f} eV (FWHM: {fwhm_fe2:.2f})\n"
                f"• Fe³⁺ 2p3/2: {fe3_pos:.2f} eV (FWHM: {fwhm_fe3:.2f})\n"
                f"• Sat1 (2p3/2): {sat1_pos:.2f} eV (FWHM: {fwhm_sat1:.2f})\n"
                f"• 裂分能 (Split): {split:.2f} eV\n"
                f"• Sat2 (2p1/2): {sat1_pos+split:.2f} eV (FWHM: {fwhm_sat2:.2f})\n\n"
                f"==== 价态相对占比 ====\n"
                f"• Fe²⁺ 相对占比: {pct_fe2:.1f} %\n"
                f"• Fe³⁺ 相对占比: {pct_fe3:.1f} %\n"
            )
            self.result_text.setText(res_str)

        except Exception as e:
            QMessageBox.critical(self, "拟合未收敛", f"优化未收敛，请检查数据或调整参数初值。\n错误详情: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = XPSFitterApp()
    window.show()
    sys.exit(app.exec())