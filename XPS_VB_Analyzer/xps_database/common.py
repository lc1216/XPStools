"""
xps_database/common.py - 通用数值工具与向后兼容导入
"""
import numpy as np

# 从独立模块导入线型与基线算法 (保持向后兼容性)
from xps_line_shapes import pseudo_voigt, symmetric_pseudo_voigt, asymmetric_pseudo_voigt
from xps_backgrounds import (
    compute_iterative_shirley_bg,
    compute_custom_anchored_shirley_bg,
    compute_auto_physical_shirley_bg,
    compute_linear_bg
)


def apply_boundary_taper(x, y_net, taper_width=2.5):
    """
    两端严格收敛平滑锥形衰减函数 (Boundary Pinning Taper):
    确保拟合曲线及各个子峰在结合能左右两端点严格平滑归零收敛至基线背景。
    在中间主谱能区保持 100% 原始真实峰形不变。
    """
    x_min = np.min(x)
    x_max = np.max(x)
    span = x_max - x_min
    if span <= 0:
        return y_net
    
    delta = min(taper_width, span * 0.08)
    if delta <= 0:
        return y_net
        
    taper = np.ones_like(x, dtype=float)
    
    # 低结合能端 (x_min 附近)
    left_mask = x <= (x_min + delta)
    if np.any(left_mask):
        t_left = np.clip((x[left_mask] - x_min) / delta, 0.0, 1.0)
        taper[left_mask] = 0.5 * (1.0 - np.cos(np.pi * t_left))
        
    # 高结合能端 (x_max 附近)
    right_mask = x >= (x_max - delta)
    if np.any(right_mask):
        t_right = np.clip((x_max - x[right_mask]) / delta, 0.0, 1.0)
        taper[right_mask] = 0.5 * (1.0 - np.cos(np.pi * t_right))
        
    return y_net * taper


def get_trapz_func():
    """获取兼容不同 NumPy 版本的数值积分函数"""
    return getattr(np, 'trapezoid', getattr(np, 'trapz', None))