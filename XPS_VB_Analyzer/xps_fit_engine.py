"""
xps_fit_engine.py - XPS 极速拟合引擎 (支持 Cs 逆向重叠双峰与参数锁定版)
"""
import numpy as np
import re
from scipy.optimize import curve_fit, differential_evolution
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

from xps_database import ALL_ELEMENT_MODULES, apply_boundary_taper, get_trapz_func, calculate_valence_ratios
from xps_database.registry import (
    SPECIES_TYPES,
    get_species_type,
    is_couplable,
    n_params_for,
    param_count_map,
    required_params,
)
from xps_line_shapes import get_line_shape_func, symmetric_pseudo_voigt

# 参数个数由注册表派生（单一真源）；保留旧名以免调用方大改
PARAM_COUNT_MAP = param_count_map()

# 引擎能真正求值的 type 集合: 除注册表里"预留/无算子"的类型外都可求值。
# 数据库自检用它来判断"声明的 type 是否有算子"，从而拦住静默退化为单峰。
_UNIMPLEMENTED_TYPES = {"doublet_d_cs"}
SUPPORTED_SPECIES_TYPES = frozenset(SPECIES_TYPES) - _UNIMPLEMENTED_TYPES

# 拟合所需的最少有效数据点数（引擎、UI 预览与拟合前校验共用同一阈值）
MIN_FIT_POINTS = 10


def _header_safe_suffix(text, fallback):
    """
    将库中人类可读的子峰后缀 (如 " (v, 3d5/2)") 规范为可安全写入 CSV 表头的 ASCII 片段。
    np.savetxt 不对字段加引号，含逗号/空格的后缀会直接破坏导出的列结构。
    """
    if not text:
        return fallback
    cleaned = "".join(
        ch if (ch.isascii() and (ch.isalnum() or ch == "_")) else "_"
        for ch in str(text)
    )
    while "__" in cleaned:
        cleaned = cleaned.replace("__", "_")
    cleaned = cleaned.strip("_")
    return f"_{cleaned}" if cleaned else fallback


def _spec_param_slot(spec, param_id, n_params):
    """
    某规格参数在引擎 p 向量(该物种那一段)中的下标。

    引擎约定: p = [pos, 高度, 其余参数按 spec 声明顺序]；高度由初值给出、不参与锁定。
    例如 doublet_p: [pos, h, fwhm, split, fwhm_fac]；fe3_mult: [pos, h, fwhm, mult_shift, mult_ratio, split]。
    """
    if param_id == "pos":
        return 0
    others = [p["id"] for p in spec.get("params", []) if p.get("id") != "pos"]
    if param_id not in others:
        return None
    slot = 2 + others.index(param_id)
    return slot if slot < n_params else None


# 支持"高度按父峰比例耦合"的参数布局由注册表给出 (type -> 参数个数)
from xps_database.registry import SPECIES_TYPES as _SPECIES_TYPES


def _is_couplable_satellite(spec_type, n_params):
    """该 type 的参数布局里是否有"比例"槽位（有才能做主峰耦合）。"""
    return is_couplable(spec_type, n_params)


def _resolve_parent_key(spec, key, available_main_keys):
    """
    解析卫星峰的父峰 key（不依赖 active_selection 的字典顺序）。

    1. 规格里显式声明的 parent_key 优先；它没被选入时返回 None（不做模糊猜测）；
    2. 否则按 key 在 "_sat"/"_Sat" 处切开取前缀，在已选主峰里做**排序后**匹配。
    """
    explicit = spec.get("parent_key")
    if explicit:
        return explicit if explicit in available_main_keys else None

    prefix = re.split(r"_[Ss]at", key)[0]
    if prefix == key:
        return None
    candidates = sorted(k for k in available_main_keys if k.startswith(prefix))
    return candidates[0] if candidates else None


def _safe_get_parent_heights(main_heights, parent_key, default_tuple):
    val = main_heights.get(parent_key, default_tuple)
    if isinstance(val, (tuple, list)):
        h_r = float(val[0])
        h_l = float(val[1]) if len(val) > 1 else h_r * 0.5
    else:
        h_r = float(val)
        h_l = h_r * 0.5
    return max(h_r, 1e-4), max(h_l, 1e-4)


# ==============================================================================
# 0. 原子级分峰物理求值器 (支持 Cs 逆向双峰)
# ==============================================================================
def evaluate_atomic_component(spec_type, x, p, spec_info, peak_func=symmetric_pseudo_voigt):
    col_edge, col_fill = spec_info.get("color", ('#0284c7', '#38bdf8'))
    ffac_default = spec_info.get("ck_broadening", 1.15)

    # 1. Cs 专属逆向双峰算子 (以高能端孤立 3d3/2 为基准向低能侧反推 3d5/2)
    if spec_type == "doublet_d_cs_rev":
        pos_3_2 = float(p[0])           # 基准峰位 (~738.4 eV)
        h_3_2 = max(float(p[1]), 0.0)   # 3d3/2 峰高
        fwhm_3_2 = max(float(p[2]), 0.1)# 3d3/2 半峰宽
        split = float(p[3])             # 自旋裂分能 (~13.98 eV)

        # 物理规律: d 轨道自旋简并度为 5/2 : 3/2 = 6 : 4 (面积比 1.50)
        # 逆向关系: Area(3d5/2) = Area(3d3/2) / 0.6667 = 1.50 * Area(3d3/2)
        r_b = spec_info.get("branching_ratio", 0.6667)
        ffac = spec_info.get("ck_broadening", 1.15)
        
        pos_5_2 = pos_3_2 - split       # 位于低结合能侧 (~724.4 eV，与 Fe 重合)
        fwhm_5_2 = max(fwhm_3_2 / ffac, 0.1) # 3d5/2 寿命更长，线宽略窄
        h_5_2 = h_3_2 * (1.0 / max(r_b, 1e-4)) * (fwhm_3_2 / max(fwhm_5_2, 1e-4))

        y_3_2 = apply_boundary_taper(x, peak_func(x, pos_3_2, h_3_2, fwhm_3_2))
        y_5_2 = apply_boundary_taper(x, peak_func(x, pos_5_2, h_5_2, fwhm_5_2))
        
        return y_3_2 + y_5_2, [
            (y_5_2, _header_safe_suffix(" (3d5/2 重叠峰)", "_3d5_2"), col_edge, col_fill, pos_5_2),
            (y_3_2, _header_safe_suffix(" (3d3/2 基准峰)", "_3d3_2"), col_edge, col_fill, pos_3_2)
        ], 4

    # 2. Fe3+ 多重态伴峰算子 (fe3_mult)
    elif spec_type == "fe3_mult":
        pos = float(p[0])
        h = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        mult_shift = float(p[3])
        mult_ratio = float(p[4])
        split = float(p[5])

        ck_fac = float(spec_info.get("ck_broadening", 1.25))
        r_b = float(spec_info.get("branching_ratio", 0.55))
        col_mult_edge, col_mult_fill = spec_info.get("color_mult", ('#be185d', '#f472b6'))

        y1_main = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y1_mult = apply_boundary_taper(x, peak_func(x, pos + mult_shift, h * mult_ratio, max(fwhm * 1.1, 0.1)))

        # branching_ratio = 高BE主峰 : 低BE主峰 的**面积比** → 高度比需乘半峰宽比
        fwhm_hi = max(fwhm * ck_fac, 0.1)
        h2 = h * r_b * (fwhm / fwhm_hi)
        y2_main = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm_hi))
        y2_mult = apply_boundary_taper(x, peak_func(x, pos + split + mult_shift, h2 * mult_ratio,
                                                    max(fwhm_hi * 1.1, 0.1)))

        y_total_comp = y1_main + y1_mult + y2_main + y2_mult
        # 多重态伴峰的后缀可由规格覆盖: fe3_mult 是 Fe/Mn 共用算子，
        # 写死 "_713eV_mult" 会让 Mn 2p (641 eV) 的导出表头出现错误能量标记。
        suffix_v = _header_safe_suffix(spec_info.get("suffix_mult_v"), "_mult_lowBE")
        suffix_u = _header_safe_suffix(spec_info.get("suffix_mult_u"), "_mult_highBE")
        return y_total_comp, [
            (y1_main, "_2p3_2", col_edge, col_fill, pos),
            (y1_mult, suffix_v, col_mult_edge, col_mult_fill, pos + mult_shift),
            (y2_main, "_2p1_2", col_edge, col_fill, pos + split),
            (y2_mult, suffix_u, col_mult_edge, col_mult_fill, pos + split + mult_shift),
        ], 6

    # 3. 单峰 / 单峰卫星
    elif spec_type in ("satellite_single", "singlet"):
        pos = float(p[0])
        h = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        y_sub = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        suffix = "_Sat" if "sat" in spec_type else ""
        return y_sub, [(y_sub, suffix, col_edge, col_fill, pos)], 3

    # 4. 金属动态自旋主双峰 (doublet_p_p)
    elif spec_type == "doublet_p_p":
        pos = float(p[0])
        h = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        split = float(p[3])
        r_b = float(p[4]) if len(p) > 4 else spec_info.get("branching_ratio", 0.50)
        ffac = spec_info.get("ck_broadening", 1.18)

        # r_b = 高BE峰 : 低BE峰 的**面积比** → 高度比须乘半峰宽比 (旧写法 /sqrt(ffac)
        # 使面积比变成 r_b*sqrt(ffac)，Fe 2p 偏高约 12%、Co 2p 约 17%)
        fwhm_hi = max(fwhm * ffac, 0.1)
        h2 = h * r_b * (fwhm / fwhm_hi)
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm_hi))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 5
    # 5. 铁传统主双峰 (doublet_p_fe)
    elif spec_type == "doublet_p_fe":
        pos = float(p[0])
        h = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        split = float(p[3])
        ffac = ffac_default
        r_b = spec_info.get("branching_ratio", 0.55)

        fwhm_hi = max(fwhm * ffac, 0.1)
        h2 = h * r_b * (fwhm / fwhm_hi)
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm_hi))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    # 5b. 通用 d 轨道自旋双峰 (3d / 4d / 5d: 低结合能主峰 j=5/2, 高结合能伴峰 j=3/2)
    #     面积比约定 = 高BE : 低BE = 4 : 6 = 0.6667 (自旋简并度 2j+1 之比)
    elif spec_type in ("doublet_d", "doublet_d_ce"):
        pos = float(p[0])
        h = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        split = float(p[3])
        r_b = float(spec_info.get("branching_ratio", 0.6667))
        ffac = float(spec_info.get("ck_broadening", 1.0))
        fwhm_hi = max(fwhm * ffac, 0.1)
        h_hi = h * r_b * (fwhm / fwhm_hi)          # 面积比 → 高度比

        y_lo = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y_hi = apply_boundary_taper(x, peak_func(x, pos + split, h_hi, fwhm_hi))
        return y_lo + y_hi, [
            (y_lo, _header_safe_suffix(spec_info.get("suffix_v"), "_d5_2"),
             col_edge, col_fill, pos),
            (y_hi, _header_safe_suffix(spec_info.get("suffix_u"), "_d3_2"),
             col_edge, col_fill, pos + split)
        ], 4

    # 5c. 通用 f 轨道自旋双峰 (4f: 低结合能主峰 j=7/2, 高结合能伴峰 j=5/2)
    #     面积比约定 = 高BE : 低BE = 6 : 8 = 0.75
    elif spec_type == "doublet_f":
        pos = float(p[0])
        h = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        split = float(p[3])
        r_b = float(spec_info.get("branching_ratio", 0.75))
        ffac = float(spec_info.get("ck_broadening", 1.0))
        fwhm_hi = max(fwhm * ffac, 0.1)
        h_hi = h * r_b * (fwhm / fwhm_hi)

        y_lo = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y_hi = apply_boundary_taper(x, peak_func(x, pos + split, h_hi, fwhm_hi))
        return y_lo + y_hi, [
            (y_lo, _header_safe_suffix(spec_info.get("suffix_v"), "_f7_2"),
             col_edge, col_fill, pos),
            (y_hi, _header_safe_suffix(spec_info.get("suffix_u"), "_f5_2"),
             col_edge, col_fill, pos + split)
        ], 4

    # 5d. 通用 p 轨道自旋双峰 (2p: 低结合能主峰 j=3/2, 高结合能伴峰 j=1/2)
    #     面积比约定 = 高BE : 低BE = 2 : 4 = 0.5；高BE 伴峰寿命展宽由参数 p[4] (fwhm_fac) 给出
    elif spec_type == "doublet_p":
        pos = float(p[0])
        h = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        split = float(p[3])
        ffac = float(p[4]) if len(p) > 4 else float(spec_info.get("ck_broadening", 1.2))
        r_b = float(spec_info.get("branching_ratio", 0.5))
        fwhm_hi = max(fwhm * max(ffac, 1e-4), 0.1)
        h_hi = h * r_b * (fwhm / fwhm_hi)

        y_lo = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y_hi = apply_boundary_taper(x, peak_func(x, pos + split, h_hi, fwhm_hi))
        return y_lo + y_hi, [
            (y_lo, "_p3_2", col_edge, col_fill, pos),
            (y_hi, "_p1_2", col_edge, col_fill, pos + split)
        ], 5

    # 6. 金属左右解耦双峰卫星 (satellite_p, satellite_p_fe)
    elif spec_type in ("satellite_p", "satellite_p_fe"):
        pos = float(p[0])
        h_right = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        split = float(p[3])
        h_left = max(float(p[4]), 0.0) if len(p) > 4 else h_right * 0.4
        ffac = spec_info.get("ck_broadening", 1.15)

        y1 = apply_boundary_taper(x, peak_func(x, pos, h_right, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h_left, max(fwhm * ffac, 0.1)))
        return y1 + y2, [
            (y1, "_Sat_2p3_2", col_edge, col_fill, pos),
            (y2, "_Sat_2p1_2", col_edge, col_fill, pos + split)
        ], 5

    # 7. Biesinger 多重态
    elif spec_type == "biesinger_multiplet":
        pos_base = float(p[0])
        h_base = max(float(p[1]), 0.0)
        fwhm_base = max(float(p[2]), 0.1)

        mult_configs = spec_info.get("multiplet_peaks", [(0.0, 1.0, fwhm_base)])
        split_2p = float(spec_info.get("split_2p", 15.20))
        ck_fac = float(spec_info.get("ck_broadening", 1.20))
        branch_r = float(spec_info.get("branching_ratio", 0.50))

        y_total_comp = np.zeros_like(x, dtype=np.float64)
        subpeaks = []
        base_ref_w = float(mult_configs[0][2]) if mult_configs[0][2] > 0 else fwhm_base
        scale_w = fwhm_base / max(base_ref_w, 1e-3)

        for i, (d_be, a_ratio, ref_w) in enumerate(mult_configs):
            p_pos = pos_base + float(d_be)
            p_fwhm = max(float(ref_w) * scale_w, 0.1)
            p_h = h_base * float(a_ratio) * (fwhm_base / max(p_fwhm, 1e-3))

            y_3_2 = peak_func(x, p_pos, p_h, p_fwhm)
            subpeaks.append((y_3_2, f"_m{i+1}_2p3_2", col_edge, col_fill, p_pos))
            y_total_comp += y_3_2

            p_pos_1_2 = p_pos + split_2p
            p_fwhm_1_2 = max(p_fwhm * ck_fac, 0.1)
            p_h_1_2 = p_h * (branch_r / max(np.sqrt(ck_fac), 1e-3))

            y_1_2 = peak_func(x, p_pos_1_2, p_h_1_2, p_fwhm_1_2)
            subpeaks.append((y_1_2, f"_m{i+1}_2p1_2", col_edge, col_fill, p_pos_1_2))
            y_total_comp += y_1_2

        y_total_comp = apply_boundary_taper(x, y_total_comp)
        return y_total_comp, subpeaks, 3

    # 默认兜底
    else:
        n_c = n_params_for(spec_type)
        pos, h, fwhm = float(p[0]), max(float(p[1]), 0.0), max(float(p[2]), 0.1)
        y_sub = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        return y_sub, [(y_sub, "", col_edge, col_fill, pos)], n_c


# ==============================================================================
# 1. 拟合参数装配器
# ==============================================================================
def assemble_fit_parameters(active_selection, param_values_dict, max_y, fixed_flags_dict=None):
    if fixed_flags_dict is None:
        fixed_flags_dict = {}

    species_list = []
    p0 = []
    bounds_lower = []
    bounds_upper = []
    param_slots = []            # [{index, key, value}] 用于统一处理“锁定”
    # 高度量纲必须随数据量级缩放: 旧实现写死绝对计数 (上界 500、初值下限 10)，
    # 遇到归一化 a.u. 数据 (max_y≈1) 时初值高度会是数据的 10 倍，优化极易跑到边界。
    h_scale = float(max_y) if float(max_y) > 0 else 1.0
    h_upper_limit = h_scale * 4.0

    def height_init(fraction):
        """高度初值 = 数据量级的固定比例（无绝对计数下限）。"""
        return float(min(max(h_scale * fraction, 0.0), h_upper_limit * 0.8))

    for sym, keys in active_selection.items():
        mod = ALL_ELEMENT_MODULES.get(sym)
        if not mod: continue
        for key in keys:
            if key not in mod.SPECIES_DEFINITIONS: continue
            spec = mod.SPECIES_DEFINITIONS[key]
            s_type = spec["type"]
            n_params = n_params_for(s_type)     # 未注册的 type 直接抛错，不再静默按 3 处理
            prefix = f"{sym}_{key}_"

            pos_cfg = next((p for p in spec["params"] if p["id"] == "pos"), None)
            fwhm_cfg = next((p for p in spec["params"] if p["id"] == "fwhm"), None)

            pos_val = float(param_values_dict.get(prefix + "pos", pos_cfg["val"] if pos_cfg else 0.0))
            fwhm_val = float(param_values_dict.get(prefix + "fwhm", fwhm_cfg["val"] if fwhm_cfg else 1.2))

            # 卫星判定完全依据"库中是否显式声明父峰" + 参数布局是否可耦合，
            # 不再靠 key 里是否含 "sat" 这类关键字猜测（曾导致父峰随勾选顺序漂移）。
            is_satellite = bool(spec.get("parent_key")) and _is_couplable_satellite(s_type, n_params)

            species_list.append({
                "sym": sym, "key": key, "spec": spec, "type": s_type,
                "n_params": n_params, "is_sat": is_satellite
            })

            pos_low, pos_up = float(pos_cfg["min"]), float(pos_cfg["max"])
            fwhm_low, fwhm_up = float(fwhm_cfg["min"]), float(fwhm_cfg["max"])

            # 3 参数类型
            if n_params == 3:
                if s_type == "satellite_single" or (is_satellite and s_type == "singlet"):
                    sat_max = float(spec.get("sat_ratio_max", 0.45))
                    sat_max = min(sat_max, 0.95)
                    ratio_init = np.clip(0.12, 0.005, sat_max - 0.005)
                    p0.extend([pos_val, ratio_init, fwhm_val])
                    bounds_lower.extend([pos_low, 0.0, fwhm_low])
                    bounds_upper.extend([pos_up, sat_max, fwhm_up])
                else:
                    h_init = height_init(0.6)
                    p0.extend([pos_val, h_init, fwhm_val])
                    bounds_lower.extend([pos_low, 0.0, fwhm_low])
                    bounds_upper.extend([pos_up, h_upper_limit, fwhm_up])

            # 4 参数类型 (含 doublet_d_cs_rev 逆向双峰)
            elif n_params == 4:
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)
                split_val = float(param_values_dict.get(prefix + "split", split_cfg["val"] if split_cfg else 13.98))
                split_low, split_up = float(split_cfg["min"]), float(split_cfg["max"])

                # 若为 Cs 逆向基准峰，初值赋予合适高度
                h_init = height_init(0.35 if s_type == "doublet_d_cs_rev" else 0.65)
                p0.extend([pos_val, h_init, fwhm_val, split_val])
                bounds_lower.extend([pos_low, 0.0, fwhm_low, split_low])
                bounds_upper.extend([pos_up, h_upper_limit, fwhm_up, split_up])

            # 5 参数类型
            elif n_params == 5:
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)
                split_val = float(param_values_dict.get(prefix + "split", split_cfg["val"] if split_cfg else 15.6))
                split_low, split_up = float(split_cfg["min"]), float(split_cfg["max"])

                if s_type == "doublet_p_p":
                    h_init = height_init(0.65)
                    r_bounds = spec.get("branching_ratio_bounds", (0.45, 0.58))
                    r_init = np.clip(float(spec.get("branching_ratio", 0.52)), r_bounds[0] + 1e-3, r_bounds[1] - 1e-3)
                    p0.extend([pos_val, h_init, fwhm_val, split_val, r_init])
                    bounds_lower.extend([pos_low, 0.0, fwhm_low, split_low, float(r_bounds[0])])
                    bounds_upper.extend([pos_up, h_upper_limit, fwhm_up, split_up, float(r_bounds[1])])

                elif is_satellite:
                    sat_max = float(spec.get("sat_ratio_max", 0.45))
                    sat_max = min(sat_max, 0.95)
                    ratio_r_init = np.clip(0.20, 0.01, sat_max - 0.01)
                    ratio_l_init = np.clip(0.08, 0.005, sat_max - 0.01)
                    p0.extend([pos_val, ratio_r_init, fwhm_val, split_val, ratio_l_init])
                    bounds_lower.extend([pos_low, 0.0, fwhm_low, split_low, 0.0])
                    bounds_upper.extend([pos_up, sat_max, fwhm_up, split_up, sat_max])
                else:
                    ffac_cfg = next((p for p in spec["params"] if p["id"] == "fwhm_fac"), None)
                    ffac_val = float(param_values_dict.get(prefix + "fwhm_fac", ffac_cfg["val"] if ffac_cfg else 1.2))
                    h_init = height_init(0.6)
                    p0.extend([pos_val, h_init, fwhm_val, split_val, ffac_val])
                    bounds_lower.extend([pos_low, 0.0, fwhm_low, split_low, float(ffac_cfg["min"])])
                    bounds_upper.extend([pos_up, h_upper_limit, fwhm_up, split_up, float(ffac_cfg["max"])])

            # 6 参数类型: Fe3+ 多重态算子 (fe3_mult)
            elif n_params == 6 and s_type == "fe3_mult":
                shift_cfg = next((p for p in spec["params"] if p["id"] == "mult_shift"), None)
                mratio_cfg = next((p for p in spec["params"] if p["id"] == "mult_ratio"), None)
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)

                h_init = height_init(0.5)
                shift_val = float(param_values_dict.get(prefix + "mult_shift", shift_cfg["val"] if shift_cfg else 1.80))
                mratio_val = float(param_values_dict.get(prefix + "mult_ratio", mratio_cfg["val"] if mratio_cfg else 0.35))
                split_val = float(param_values_dict.get(prefix + "split", split_cfg["val"] if split_cfg else 13.55))

                shift_low, shift_up = float(shift_cfg["min"]), float(shift_cfg["max"])
                split_low, split_up = float(split_cfg["min"]), float(split_cfg["max"])

                p0.extend([pos_val, h_init, fwhm_val, shift_val, mratio_val, split_val])
                bounds_lower.extend([pos_low, 0.0, fwhm_low, shift_low, float(mratio_cfg["min"]), split_low])
                bounds_upper.extend([pos_up, h_upper_limit, fwhm_up, shift_up, float(mratio_cfg["max"]), split_up])

            # 登记本物种每个可锁定参数在 p 向量中的位置，交给下方统一收口
            chunk_start = len(p0) - n_params
            for param in spec.get("params", []):
                slot = _spec_param_slot(spec, param["id"], n_params)
                if slot is None:
                    continue
                param_slots.append({
                    "index": chunk_start + slot,
                    "key": prefix + param["id"],
                    "value": float(param_values_dict.get(prefix + param["id"], param["val"])),
                })

    # 统一处理“锁定”: 凡勾选锁定的参数，优化区间收口到 [值 ± 1e-4]。
    # 旧实现只在 pos/fwhm/split/mult_shift 四处调用 apply_fix_bounds，
    # 于是 fwhm_fac、mult_ratio 的“锁定”被静默忽略（UI 却给每个参数都画了复选框）。
    for entry in param_slots:
        if not fixed_flags_dict.get(entry["key"], False):
            continue
        idx = entry["index"]
        bounds_lower[idx] = entry["value"] - 1e-4
        bounds_upper[idx] = entry["value"] + 1e-4

    p0_safe = [
        float(np.clip(val, low + 1e-5, up - 1e-5))
        for val, low, up in zip(p0, bounds_lower, bounds_upper)
    ]
    return species_list, p0_safe, (bounds_lower, bounds_upper)


def build_fit_target(fit_x, fit_y, fit_bg):
    """
    构造拟合目标与 Poisson 权重。

    - 目标 = 两端收敛后的 (原始 - 背景)，**不做负值截断**：`maximum(y-bg, 0)` 会把基线附近的
      负起伏全部抹平，等效于给目标加了一个正偏置（实测纯噪声数据能拟合出 +6 counts 的假峰）；
    - sigma = sqrt(max(y, 1)) 为 Poisson 计数误差，仅用于报告里的约化 χ² 指示，
      **不参与优化**（理由见 execute_xps_fit 内的实测说明）。
    """
    y = np.asarray(fit_y, dtype=np.float64)
    bg = np.asarray(fit_bg, dtype=np.float64)
    y_net = apply_boundary_taper(fit_x, y - bg)
    sigma = np.sqrt(np.maximum(y, 1.0))
    return y_net, sigma


# ==============================================================================
# 2. 拟合执行与优化核心
# ==============================================================================
def execute_xps_fit(fit_x, fit_y, fit_bg, active_selection, param_values_dict,
                     line_shape_name, bg_mode_name, charge_shift=0.0, algorithm="curve_fit",
                     fixed_flags_dict=None):
    if fit_x is None or len(fit_x) < MIN_FIT_POINTS:
        raise ValueError(f"有效拟合点数过少 (至少需 {MIN_FIT_POINTS} 个有效数据点)")

    active_peak_func = get_line_shape_func(line_shape_name)
    y_net, y_sigma = build_fit_target(fit_x, fit_y, fit_bg)
    max_y = float(np.max(y_net))
    if not np.isfinite(max_y) or max_y <= 0.0:
        max_y = float(np.max(np.abs(y_net))) or 1.0

    species_list, p0, bounds = assemble_fit_parameters(
        active_selection, param_values_dict, max_y, fixed_flags_dict=fixed_flags_dict
    )
    if not species_list:
        raise ValueError("当前未配置任何有效的拟合化学态")

    def dynamic_composite_model(x_data, *params):
        main_heights = {}
        idx = 0
        for item in species_list:
            n_p = item["n_params"]
            if not item.get("is_sat", False):
                h_r = max(float(params[idx + 1]), 1e-4)
                if item["type"] == "doublet_p_p":
                    r_b = float(params[idx + 4]) if len(params) > idx + 4 else 0.50
                    ffac = item["spec"].get("ck_broadening", 1.18)
                    h_l = h_r * (r_b / max(np.sqrt(ffac), 1e-4))
                elif item["type"] in ("doublet_p_fe", "doublet_p"):
                    r_b = item["spec"].get("branching_ratio", 0.55)
                    ffac = item["spec"].get("ck_broadening", 1.25)
                    h_l = h_r * (r_b / max(np.sqrt(ffac), 1e-4))
                else:
                    h_l = h_r * 0.5
                main_heights[item["key"]] = (h_r, h_l)
            idx += n_p

        idx = 0
        y_model = np.zeros_like(x_data, dtype=np.float64)
        for item in species_list:
            s_type = item["type"]
            n_p = item["n_params"]
            p_slice = list(params[idx : idx + n_p])

            if item.get("is_sat", False):
                parent_key = _resolve_parent_key(item["spec"], item["key"], main_heights)
                h_parent_r, h_parent_l = _safe_get_parent_heights(
                    main_heights, parent_key, (max_y, max_y * 0.5))

                if s_type in ("satellite_p", "satellite_p_fe") and n_p >= 5:
                    ratio_r = p_slice[1]
                    ratio_l = p_slice[4]
                    p_slice[1] = h_parent_r * ratio_r
                    p_slice[4] = h_parent_l * ratio_l
                elif s_type in ("satellite_single", "singlet") or n_p == 3:
                    ratio = p_slice[1]
                    p_slice[1] = h_parent_r * ratio

            y_sub, _, _ = evaluate_atomic_component(
                s_type, x_data, p_slice, item["spec"], peak_func=active_peak_func
            )
            y_model += y_sub
            idx += n_p
        return y_model

    bounds_lower, bounds_upper = bounds
    popt = None
    de_bounds = list(zip(bounds_lower, bounds_upper))

    def sse(p):
        """DE 与 curve_fit 必须优化同一个目标（不加权残差平方和，见下方说明）。"""
        return float(np.sum((y_net - dynamic_composite_model(fit_x, *p)) ** 2))

    # 拟合使用**不加权**最小二乘: 理论上 Poisson 加权 (1/y) 对计数数据最优，但实测在
    # 本工具的真实场景下反而更差 —— 模型无法完美描述峰尾/基线，加权会把峰形参数
    # (如 2p1/2 展宽因子) 拽去补偿基线失配: 同一基准上不加权恢复 1.143 (真值 1.15)，
    # 加权只恢复 1.038。故仅在报告里用 Poisson 权重给出约化 χ² 作为拟合优度指示。
    try:
        if algorithm == "differential_evolution":
            res = differential_evolution(sse, de_bounds, maxiter=15, popsize=5,
                                         polish=True, seed=42)
            popt = res.x
        elif algorithm == "hybrid_de_lm":
            res = differential_evolution(sse, de_bounds, maxiter=10, popsize=4,
                                         polish=False, seed=42)
            popt_global = np.clip(res.x, [b[0]+1e-5 for b in de_bounds], [b[1]-1e-5 for b in de_bounds])
            popt, _ = curve_fit(dynamic_composite_model, fit_x, y_net, p0=popt_global,
                                bounds=bounds, maxfev=2500)
        else:
            popt, _ = curve_fit(dynamic_composite_model, fit_x, y_net, p0=p0,
                                bounds=bounds, maxfev=2500)
    except Exception as e:
        raise RuntimeError(f"优化求解中断: {str(e)}。建议在左侧微调初值或重置背景。")

    popt_actual = np.copy(popt)
    main_heights_final = {}
    idx = 0
    for item in species_list:
        n_p = item["n_params"]
        if not item.get("is_sat", False):
            h_r = max(float(popt[idx + 1]), 1e-4)
            if item["type"] == "doublet_p_p":
                r_b = float(popt[idx + 4]) if len(popt) > idx + 4 else 0.50
                ffac = item["spec"].get("ck_broadening", 1.18)
                h_l = h_r * (r_b / max(np.sqrt(ffac), 1e-4))
            elif item["type"] in ("doublet_p_fe", "doublet_p"):
                r_b = item["spec"].get("branching_ratio", 0.55)
                ffac = item["spec"].get("ck_broadening", 1.25)
                h_l = h_r * (r_b / max(np.sqrt(ffac), 1e-4))
            else:
                h_l = h_r * 0.5
            main_heights_final[item["key"]] = (h_r, h_l)
        idx += n_p

    idx = 0
    for item in species_list:
        n_p = item["n_params"]
        if item.get("is_sat", False):
            parent_key = _resolve_parent_key(item["spec"], item["key"], main_heights_final)
            h_parent_r, h_parent_l = _safe_get_parent_heights(
                main_heights_final, parent_key, (max_y, max_y * 0.5))

            if item["type"] in ("satellite_p", "satellite_p_fe") and n_p >= 5:
                popt_actual[idx + 1] = h_parent_r * popt[idx + 1]
                popt_actual[idx + 4] = h_parent_l * popt[idx + 4]
            elif item["type"] in ("satellite_single", "singlet") or n_p == 3:
                popt_actual[idx + 1] = h_parent_r * popt[idx + 1]
        idx += n_p

    y_total_net = dynamic_composite_model(fit_x, *popt)
    y_total = y_total_net + fit_bg
    residuals = fit_y - y_total

    ss_res = np.sum(residuals ** 2)
    ss_tot = np.sum((fit_y - np.mean(fit_y)) ** 2)
    r_squared = 1.0 - (ss_res / max(ss_tot, 1e-12))

    # 约化 χ² 采用 Poisson 计数权重 (1/y)：作为"拟合是否在计数噪声范围内"的优度指示，
    # 与优化目标无关（拟合本身用不加权最小二乘，理由见上方说明）。
    weights = 1.0 / np.maximum(y_sigma, 1e-9) ** 2
    chi_squared = np.sum(weights * (residuals ** 2))
    dof = max(len(fit_x) - len(popt), 1)
    red_chi_squared = chi_squared / dof

    trapz = get_trapz_func()
    peaks_plot = []
    legend_custom_handles = [
        Line2D([0], [0], color='#94a3b8', lw=1.2, label='Raw Data'),
        Line2D([0], [0], color='#eab308', lw=1.5, label='Background'),
        Line2D([0], [0], color='#0f766e', lw=2.0, label='Total Fit')
    ]

    export_headers = ["Binding_Energy_eV", "Raw_Intensity", "Background", "Total_Fit", "Residuals"]
    export_columns = [fit_x, fit_y, fit_bg, y_total, residuals]

    report_sections = [
        "===== XPS 物理分峰分析报告 =====",
        f"• 优化算法: {algorithm}",
        f"• 分峰线型: {line_shape_name} | 背景模式: {bg_mode_name}",
        f"• 拟合优度 R² = {r_squared:.5f} | Reduced χ² = {red_chi_squared:.3f}"
    ]
    evaluated_components = []

    idx = 0
    for item in species_list:
        spec = item["spec"]
        sym = item["sym"]
        s_type = item["type"]
        n_p = item["n_params"]

        y_comp, subpeaks, _ = evaluate_atomic_component(
            s_type, fit_x, popt_actual[idx : idx + n_p], spec, peak_func=active_peak_func
        )

        evaluated_components.append({
            "sym": sym, "key": item["key"], "spec": spec,
            "subpeaks": subpeaks, "type": s_type
        })

        for sub_y, suffix, c_e, c_f, sub_pos in subpeaks:
            peaks_plot.append((sub_y + fit_bg, c_e, c_f))
            export_headers.append(f"{sym}_{item['key']}{suffix}")
            export_columns.append(sub_y + fit_bg)

        c_edge, c_fill = spec.get("color", ('#0284c7', '#38bdf8'))
        legend_custom_handles.append(mpatches.Patch(facecolor=c_fill, edgecolor=c_edge, alpha=0.6, label=spec["name"]))

        if item.get("is_sat") and not _resolve_parent_key(spec, item["key"], main_heights_final):
            report_sections.append(
                f"  ⚠ {spec['name']}: 未选入其主峰 ({spec.get('parent_key')})，"
                "已按整体最大强度参考耦合，建议同时选中主峰以获得物理正确的伴峰比例")
        
        main_pos = popt_actual[idx]
        if s_type == "doublet_p_p":
            opt_ratio = popt_actual[idx + 4]
            report_sections.append(f"• {spec['name']}: {main_pos:.2f} eV (FWHM: {popt_actual[idx+2]:.2f} eV, 面积分支比: {opt_ratio:.3f})")
        elif s_type == "doublet_d_cs_rev":
            report_sections.append(f"• {spec['name']}: 基准 3d3/2={main_pos:.2f} eV | 重叠 3d5/2={main_pos-popt_actual[idx+3]:.2f} eV (FWHM: {popt_actual[idx+2]:.2f} eV)")
        elif s_type == "fe3_mult":
            report_sections.append(f"• {spec['name']}: 主峰 {main_pos:.2f} eV (伴峰位移: +{popt_actual[idx+3]:.2f} eV, FWHM: {popt_actual[idx+2]:.2f} eV)")
        else:
            report_sections.append(f"• {spec['name']}: {main_pos:.2f} eV (FWHM: {popt_actual[idx+2]:.2f} eV)")

        idx += n_p

    try:
        _, quant_report = calculate_valence_ratios(evaluated_components, fit_x, trapz)
        report_sections.append(quant_report)
    except Exception as e:
        quant_report = f"定量统计提示: {str(e)}"
        report_sections.append(quant_report)

    full_report_text = "\n".join(report_sections)

    fit_context = {
        "x": fit_x, "y_raw": fit_y, "y_bg": fit_bg, "y_total": y_total,
        "residuals": residuals, "r_squared": r_squared, "red_chi_squared": red_chi_squared,
        "charge_shift": charge_shift, "line_shape": line_shape_name, "bg_mode": bg_mode_name,
        "evaluated_components": evaluated_components, "quant_report": quant_report,
        "report_text": full_report_text, "export_headers": export_headers,
        "export_columns": export_columns, "active_selection": active_selection, "trapz_func": trapz,
    }

    return {
        "y_total": y_total, "residuals": residuals, "r_squared": r_squared,
        "red_chi_squared": red_chi_squared, "peaks_plot": peaks_plot,
        "legend_handles": legend_custom_handles, "report_text": full_report_text,
        "fit_context": fit_context
    }