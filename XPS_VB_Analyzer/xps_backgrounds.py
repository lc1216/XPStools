"""
xps_backgrounds.py - XPS 光电子能谱非弹性背景与基线算法库 (同级独立模块)
包含：标准自洽迭代 Shirley、特征双阶梯 Shirley、手动多点锚定 Shirley、Linear 线性背景、Smart 智能基线。
"""
import numpy as np


# ==============================================================================
# 1. 核心非弹性背景算法
# ==============================================================================

def _linear_in_x(x_seg, y_left, y_right):
    """
    在 x 上做线性插值 (而不是在数组下标上)。

    旧写法 np.linspace(l, r, len(x)) 假设 x 等间距；对于非等间距/拼接过的数据，
    画出来的"直线"在 x 上是折线，会导致背景扣除出现台阶。
    """
    if x_seg.size < 2 or x_seg[-1] == x_seg[0]:
        return np.full(x_seg.size, 0.5 * (y_left + y_right), dtype=float)
    return np.interp(x_seg, [x_seg[0], x_seg[-1]], [y_left, y_right])


def compute_iterative_shirley_bg(x, y, max_iters=30, tol=1e-5, window=7, bg_offset=0.0):
    """
    标准两端自洽迭代 Shirley 背景扣除算法 (Iterative Shirley)
    物理假设: 某动能处的非弹性散射背景强度与更高动能区域光电子的总发射面积成正比
    适用于: 主族元素、窄谱区间 (如 C 1s, O 1s, P 2p, S 2p, Cl 2p 等)
    """
    idx = np.argsort(x)
    x_s = x[idx]
    y_s = y[idx]
    
    w = max(1, min(window, len(y_s) // 4))
    l_val = np.mean(y_s[:w])
    r_val = np.mean(y_s[-w:])
    
    b_s = _linear_in_x(x_s, l_val, r_val)
    
    for _ in range(max_iters):
        b_old = b_s.copy()
        y_active = np.maximum(y_s - b_s, 0)
        cum = np.cumsum(y_active[::-1])[::-1]
        tot = cum[0]

        if tot > 0:
            # 用 (cum - cum[-1]) 归一化，使最后一个点严格落在 r_val 上
            # (旧写法 cum/tot 的末点残量会让右端略高于端点均值)
            num = cum - cum[-1]
            den = tot - cum[-1]
            if den > 0:
                b_s = r_val + (l_val - r_val) * (num / den)
            else:
                b_s = np.linspace(l_val, r_val, len(x_s))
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
    多点锚定约束分段 Shirley 背景算法 (Custom Multi-point Anchored Shirley)
    强制基线严格平滑穿过用户指定的控制锚点，相邻锚点间独立计算散射积分
    """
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

        b_seg = _linear_in_x(x_seg, y_left, y_right)

        for _ in range(max_iters):
            b_old = b_seg.copy()
            y_active = np.maximum(y_seg - b_seg, 0)
            cum = np.cumsum(y_active[::-1])[::-1]
            tot = cum[0]

            if tot > 0:
                num = cum - cum[-1]
                den = tot - cum[-1]
                if den > 0:
                    b_seg = y_right + (y_left - y_right) * (num / den)
                else:
                    b_seg = _linear_in_x(x_seg, y_left, y_right)
            else:
                b_seg = _linear_in_x(x_seg, y_left, y_right)

            if np.max(np.abs(b_seg - b_old)) < tol:
                break

        bg_sorted[mask] = b_seg

    bg_sorted += bg_offset
    bg = np.zeros_like(y)
    bg[idx_sort] = bg_sorted
    return bg


def compute_auto_physical_shirley_bg(x, y, window=7, bg_offset=0.0):
    """
    智能特征谷底自适应双阶梯 Shirley 背景算法 (Two-step Physical Shirley)
    自动识别 2p3/2 与 2p1/2 双峰之间的物理鞍点，生成符合两级散射台阶的非对称基线
    适用于: 过渡金属能谱 (如 Fe 2p, V 2p, Mo 3d, Nb 3d, Gd 3d 等)
    """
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


def compute_linear_bg(x, y, window=7, bg_offset=0.0):
    """
    线性背景 (Linear Background)
    在两端均值点之间连一条直线，适用于两端基线高度接近且能损台阶不显著的简单窄谱
    """
    idx = np.argsort(x)
    x_s = x[idx]
    y_s = y[idx]
    
    w = max(1, min(window, len(y_s) // 4))
    l_val = np.mean(y_s[:w])
    r_val = np.mean(y_s[-w:])
    
    b_s = _linear_in_x(x_s, l_val, r_val) + bg_offset
    bg = np.zeros_like(y)
    bg[idx] = b_s
    return bg


# ==============================================================================
# 2. 背景模式注册表与统一计算调度器
# ==============================================================================

AVAILABLE_BACKGROUND_MODES = {
    0: ("自适应特征双阶梯 Shirley (过渡金属推荐)", "auto_physical"),
    1: ("标准自洽迭代 Shirley (主族窄窗推荐)", "iterative_shirley"),
    2: ("手动多点锚定约束 Shirley", "custom_anchored"),
    3: ("Linear 线性基线 (简单平坦谱推荐)", "linear"),
}


def calculate_background(mode_idx, x, y, window=7, bg_offset=0.0, anchors=None):
    """
    统一背景计算调度函数
    """
    if mode_idx == 0:
        return compute_auto_physical_shirley_bg(x, y, window=window, bg_offset=bg_offset)
    elif mode_idx == 1:
        return compute_iterative_shirley_bg(x, y, window=window, bg_offset=bg_offset)
    elif mode_idx == 2:
        if anchors and len(anchors) >= 2:
            return compute_custom_anchored_shirley_bg(x, y, anchors, bg_offset=bg_offset)
        else:
            return compute_auto_physical_shirley_bg(x, y, window=window, bg_offset=bg_offset)
    elif mode_idx == 3:
        return compute_linear_bg(x, y, window=window, bg_offset=bg_offset)
    else:
        return compute_iterative_shirley_bg(x, y, window=window, bg_offset=bg_offset)