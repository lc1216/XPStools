"""
xps_database/common.py - 通用数值工具与向后兼容导入
"""
import numpy as np

from xps_line_shapes import pseudo_voigt, symmetric_pseudo_voigt, asymmetric_pseudo_voigt
from xps_backgrounds import (
    compute_iterative_shirley_bg,
    compute_custom_anchored_shirley_bg,
    compute_auto_physical_shirley_bg,
    compute_linear_bg
)


def apply_boundary_taper(x, y_net, taper_width=0.8):
    """
    两端收敛平滑函数：收紧衰减窗口至 0.8 eV，确保高能区特征指纹峰 (如 Ce 3d 的 u''' 916.6 eV)
    不被边缘截断算子误杀或压制为零。
    """
    x_min = np.min(x)
    x_max = np.max(x)
    span = x_max - x_min
    if span <= 0:
        return y_net

    delta = min(taper_width, span * 0.02)
    if delta <= 0:
        return y_net

    taper = np.ones_like(x, dtype=float)

    # 低结合能端 (x_min 极边缘)
    left_mask = x <= (x_min + delta)
    if np.any(left_mask):
        t_left = np.clip((x[left_mask] - x_min) / delta, 0.0, 1.0)
        taper[left_mask] = 0.5 * (1.0 - np.cos(np.pi * t_left))

    # 高结合能端 (x_max 极边缘)
    right_mask = x >= (x_max - delta)
    if np.any(right_mask):
        t_right = np.clip((x_max - x[right_mask]) / delta, 0.0, 1.0)
        taper[right_mask] = 0.5 * (1.0 - np.cos(np.pi * t_right))

    return y_net * taper


def get_trapz_func():
    return getattr(np, 'trapezoid', getattr(np, 'trapz', None))