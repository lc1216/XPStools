"""
xps_database/common.py - 通用线型函数、多模式 Shirley 背景扣除算法与两端闭合工具
"""
import numpy as np

def pseudo_voigt(x, pos, height, fwhm, eta=0.10):
    """通用 Pseudo-Voigt 峰形函数 (高斯与洛伦兹混合)"""
    sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
    gamma = fwhm / 2.0
    gauss = height * np.exp(-((x - pos) ** 2) / (2 * sigma ** 2))
    lorentz = height * (gamma ** 2) / ((x - pos) ** 2 + gamma ** 2)
    return (1 - eta) * gauss + eta * lorentz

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

def compute_iterative_shirley_bg(x, y, max_iters=30, tol=1e-5, window=7, bg_offset=0.0):
    """标准两端自洽迭代 Shirley 背景扣除算法"""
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

def compute_custom_anchored_shirley_bg(x, y, anchor_points, max_iters=30, tol=1e-5, bg_offset=0.0):
    """多点锚定约束分段 Shirley 背景算法 (基线严格穿过指定控制点)"""
    if len(anchor_points) < 2:
        return compute_iterative_shirley_bg(x, y, max_iters=max_iters, tol=tol, bg_offset=bg_offset)

    idx_sort = np.argsort(x)
    x_sorted = x[idx_sort]
    y_sorted = y[idx_sort]

    anchors = sorted(anchor_points, key=lambda pt: pt[0])
    x_min_data, x_max_data = x_sorted[0], x_sorted[-1]
    
    valid_anchors = []
    for pt in anchors:
        if x_min_data <= pt[0] <= x_max_data:
            valid_anchors.append(pt)
            
    if len(valid_anchors) < 2:
        return compute_iterative_shirley_bg(x, y, max_iters=max_iters, tol=tol, bg_offset=bg_offset)

    if valid_anchors[0][0] > x_min_data:
        valid_anchors.insert(0, (x_min_data, valid_anchors[0][1]))
    if valid_anchors[-1][0] < x_max_data:
        valid_anchors.append((x_max_data, valid_anchors[-1][1]))

    bg_sorted = np.zeros_like(y_sorted)

    for i in range(len(valid_anchors) - 1):
        x_left, y_left = valid_anchors[i]
        x_right, y_right = valid_anchors[i + 1]

        if i == len(valid_anchors) - 2:
            mask = (x_sorted >= x_left) & (x_sorted <= x_right)
        else:
            mask = (x_sorted >= x_left) & (x_sorted < x_right)

        if not np.any(mask):
            continue

        x_seg = x_sorted[mask]
        y_seg = y_sorted[mask]

        b_seg = np.linspace(y_left, y_right, len(x_seg))

        for _ in range(max_iters):
            b_old = b_seg.copy()
            y_active = np.maximum(y_seg - b_seg, 0)
            cum = np.cumsum(y_active[::-1])[::-1]
            tot = cum[0]

            if tot > 0:
                b_seg = y_right + (y_left - y_right) * (cum / tot)
            else:
                b_seg = np.linspace(y_left, y_right, len(x_seg))

            if np.max(np.abs(b_seg - b_old)) < tol:
                break

        bg_sorted[mask] = b_seg

    bg_sorted += bg_offset
    bg = np.zeros_like(y)
    bg[idx_sort] = bg_sorted
    return bg

def compute_auto_physical_shirley_bg(x, y, window=7, bg_offset=0.0):
    """智能特征谷底自适应双阶梯 Shirley 背景算法"""
    idx_sort = np.argsort(x)
    x_s = x[idx_sort]
    y_s = y[idx_sort]
    
    n_total = len(x_s)
    if n_total < 20:
        return compute_iterative_shirley_bg(x, y, window=window, bg_offset=bg_offset)

    mid_start, mid_end = int(n_total * 0.30), int(n_total * 0.70)
    w_smooth = max(3, window)
    kernel = np.ones(w_smooth) / w_smooth
    y_smooth = np.convolve(y_s, kernel, mode='same')
    
    saddle_rel_idx = np.argmin(y_smooth[mid_start:mid_end])
    saddle_idx = mid_start + saddle_rel_idx
    
    x_saddle = x_s[saddle_idx]
    y_saddle = y_smooth[saddle_idx]
    
    w_edge = max(1, min(window, n_total // 8))
    left_pt = (x_s[0], float(np.mean(y_s[:w_edge])))
    saddle_pt = (x_saddle, float(y_saddle))
    right_pt = (x_s[-1], float(np.mean(y_s[-w_edge:])))
    
    return compute_custom_anchored_shirley_bg(
        x, y, [left_pt, saddle_pt, right_pt], bg_offset=bg_offset
    )

def get_trapz_func():
    """获取兼容不同 NumPy 版本的数值积分函数"""
    return getattr(np, 'trapezoid', getattr(np, 'trapz', None))