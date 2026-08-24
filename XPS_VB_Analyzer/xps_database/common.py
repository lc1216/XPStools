"""
xps_database/common.py - 通用线型函数、背景扣除算法与数学工具
"""
import numpy as np

def pseudo_voigt(x, pos, height, fwhm, eta=0.10):
    """通用 Pseudo-Voigt 峰形函数 (高斯与洛伦兹混合)"""
    sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
    gamma = fwhm / 2.0
    gauss = height * np.exp(-((x - pos) ** 2) / (2 * sigma ** 2))
    lorentz = height * (gamma ** 2) / ((x - pos) ** 2 + gamma ** 2)
    return (1 - eta) * gauss + eta * lorentz

def compute_iterative_shirley_bg(x, y, max_iters=30, tol=1e-5, window=7, bg_offset=0.0):
    """多重循环迭代 Shirley 背景扣除算法 (标准两端模式)"""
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
    """
    多点锚定约束 Shirley 背景算法 (Piecewise Constrained Shirley)
    算法确保生成的迭代背景基线严格穿过用户指定的每一个 (x_anchor, y_anchor) 控制点。
    """
    if len(anchor_points) < 2:
        return compute_iterative_shirley_bg(x, y, max_iters=max_iters, tol=tol, bg_offset=bg_offset)

    idx_sort = np.argsort(x)
    x_sorted = x[idx_sort]
    y_sorted = y[idx_sort]

    # 按 x 升序排列锚点并剔除越界点
    anchors = sorted(anchor_points, key=lambda pt: pt[0])
    x_min_data, x_max_data = x_sorted[0], x_sorted[-1]
    
    # 保证两端边界覆盖
    valid_anchors = []
    for pt in anchors:
        if x_min_data <= pt[0] <= x_max_data:
            valid_anchors.append(pt)
            
    if len(valid_anchors) < 2:
        return compute_iterative_shirley_bg(x, y, max_iters=max_iters, tol=tol, bg_offset=bg_offset)

    # 如果最左/最右没有完全贴合边界，补充边界锚点
    if valid_anchors[0][0] > x_min_data:
        valid_anchors.insert(0, (x_min_data, valid_anchors[0][1]))
    if valid_anchors[-1][0] < x_max_data:
        valid_anchors.append((x_max_data, valid_anchors[-1][1]))

    bg_sorted = np.zeros_like(y_sorted)

    # 分段执行约束 Shirley 迭代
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

def get_trapz_func():
    """获取兼容不同 NumPy 版本的积分函数"""
    return getattr(np, 'trapezoid', getattr(np, 'trapz', None))