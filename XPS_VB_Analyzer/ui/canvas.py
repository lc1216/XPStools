import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=6, height=5, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = self.fig.add_subplot(111)
        super().__init__(self.fig)
        
        # 预设标准的学术期刊图表样式
        self.axes.tick_params(direction='in', top=True, right=True)
        self.axes.set_xlabel('Binding Energy (eV)')
        self.axes.set_ylabel('Intensity (a.u.)')
        self.fig.tight_layout()

    def plot_data(self, be, intensity, vbm_info=None):
        self.axes.clear()
        
        # 1. 绘制 XPS 原始谱线
        self.axes.plot(be, intensity, color='black', lw=1.5, label='XPS Raw')
        
        # 2. 绘制费米能级标线（标准能级校准为 0 eV）
        self.axes.axvline(x=0, color='gray', linestyle='--', label='Fermi Level (0 eV)')
        
        # 3. 如果有自适应拟合结果，绘制切线与 VBM 位置
        if vbm_info:
            vbm, k, b, fit_range = vbm_info
            
            # 【核心修改 1】：绘制延长的拟合直线
            # 为了确保切线能完美穿过横轴，我们从拟合区间的最大BE，一直延长绘制到 VBM 之外的右侧
            x_start = max(fit_range) + 0.5
            x_end = min(vbm, min(fit_range)) - 0.5
            extended_be = np.linspace(x_start, x_end, 200)
            extended_intensity = k * extended_be + b
            
            # 绘制延伸的拟合切线
            self.axes.plot(extended_be, extended_intensity, color='red', lw=1.5, linestyle=':', label='Fit Line')
            
            # 【核心修改 2】：在拟合直线与横轴（基线）的交点处标记一个红色圆点
            # 这里的基线位置通常以 I=0（或者你可以在未来校准为背景点强度）计算
            self.axes.scatter(vbm, 0, color='red', s=50, zorder=5, label=f'VBM Intercept: {vbm:.2f} eV')
            
            # 垂直指示线保持
            self.axes.axvline(x=vbm, color='red', linestyle='-.', alpha=0.6)
            
            # 高亮突出显示参与实际拟合的数据段（蓝色粗线）
            fit_mask = (be >= min(fit_range)) & (be <= max(fit_range))
            self.axes.plot(be[fit_mask], intensity[fit_mask], color='blue', lw=2.5, label='Fitted Segment')
            
        # XPS 经典绘图习惯：X轴自左向右递减（高结合能到低结合能）
        self.axes.set_xlim(max(be), min(be))
        self.axes.set_xlabel('Binding Energy (eV)', fontsize=11)
        self.axes.set_ylabel('Intensity (a.u.)', fontsize=11)
        self.axes.legend(frameon=False)
        self.axes.tick_params(direction='in', top=True, right=True)
        self.fig.tight_layout()
        self.draw()