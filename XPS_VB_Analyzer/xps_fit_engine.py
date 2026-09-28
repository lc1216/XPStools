"""
xps_fit_engine.py - XPS 极速拟合引擎 (支持 Cs 逆向重叠双峰与参数锁定版)
"""
import numpy as np
from scipy.optimize import curve_fit, differential_evolution
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

from xps_database import ALL_ELEMENT_MODULES, apply_boundary_taper, get_trapz_func, calculate_valence_ratios
from xps_line_shapes import get_line_shape_func, symmetric_pseudo_voigt

PARAM_COUNT_MAP = {
    "singlet": 3,
    "satellite_single": 3,
    "biesinger_multiplet": 3,
    "doublet_p_fe": 4,
    "doublet_p_p": 5,
    "doublet_d": 4,
    "doublet_d_cs": 4,
    "doublet_d_cs_rev": 4,   # 逆向 4 参数算子: [pos(3d3/2), h(3d3/2), fwhm, split]
    "doublet_d_ce": 4,
    "doublet_f": 4,
    "satellite_p": 5,
    "satellite_p_fe": 5,
    "doublet_p": 5,
    "fe3_mult": 6
}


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
            (y_5_2, " (3d5/2 重叠峰)", col_edge, col_fill, pos_5_2),
            (y_3_2, " (3d3/2 基准峰)", col_edge, col_fill, pos_3_2)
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

        h2 = h * (r_b / max(np.sqrt(ck_fac), 1e-4))
        y2_main = apply_boundary_taper(x, peak_func(x, pos + split, h2, max(fwhm * ck_fac, 0.1)))
        y2_mult = apply_boundary_taper(x, peak_func(x, pos + split + mult_shift, h2 * mult_ratio, max(fwhm * ck_fac * 1.1, 0.1)))

        y_total_comp = y1_main + y1_mult + y2_main + y2_mult
        return y_total_comp, [
            (y1_main, "_2p3_2", col_edge, col_fill, pos),
            (y1_mult, "_713eV_mult", col_mult_edge, col_mult_fill, pos + mult_shift),
            (y2_main, "_2p1_2", col_edge, col_fill, pos + split),
            (y2_mult, "_727eV_mult", col_mult_edge, col_mult_fill, pos + split + mult_shift),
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

        h2 = h * (r_b / max(np.sqrt(ffac), 1e-4))
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, max(fwhm * ffac, 0.1)))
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

        h2 = h * (r_b / max(np.sqrt(ffac), 1e-4))
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, max(fwhm * ffac, 0.1)))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 4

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
        n_c = PARAM_COUNT_MAP.get(spec_type, 3)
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
    h_upper_limit = max(max_y * 4.0, 500.0)

    def apply_fix_bounds(param_key, val, lower_orig, upper_orig):
        if fixed_flags_dict.get(param_key, False):
            return val - 1e-4, val + 1e-4
        return lower_orig, upper_orig

    for sym, keys in active_selection.items():
        mod = ALL_ELEMENT_MODULES.get(sym)
        if not mod: continue
        for key in keys:
            if key not in mod.SPECIES_DEFINITIONS: continue
            spec = mod.SPECIES_DEFINITIONS[key]
            s_type = spec["type"]
            n_params = PARAM_COUNT_MAP.get(s_type, 3)
            prefix = f"{sym}_{key}_"

            pos_cfg = next((p for p in spec["params"] if p["id"] == "pos"), None)
            fwhm_cfg = next((p for p in spec["params"] if p["id"] == "fwhm"), None)

            pos_val = float(param_values_dict.get(prefix + "pos", pos_cfg["val"] if pos_cfg else 0.0))
            fwhm_val = float(param_values_dict.get(prefix + "fwhm", fwhm_cfg["val"] if fwhm_cfg else 1.2))

            is_satellite = (s_type in ("satellite_p", "satellite_p_fe", "satellite_single")) or \
                           (spec.get("category") in ("Fe_sat", "Co_sat", "Ni_sat", "C_sat")) or \
                           ("sat" in key.lower())

            species_list.append({
                "sym": sym, "key": key, "spec": spec, "type": s_type,
                "n_params": n_params, "is_sat": is_satellite
            })

            pos_low, pos_up = apply_fix_bounds(prefix + "pos", pos_val, float(pos_cfg["min"]), float(pos_cfg["max"]))
            fwhm_low, fwhm_up = apply_fix_bounds(prefix + "fwhm", fwhm_val, float(fwhm_cfg["min"]), float(fwhm_cfg["max"]))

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
                    h_init = np.clip(max_y * 0.6, 10.0, h_upper_limit * 0.8)
                    p0.extend([pos_val, h_init, fwhm_val])
                    bounds_lower.extend([pos_low, 0.0, fwhm_low])
                    bounds_upper.extend([pos_up, h_upper_limit, fwhm_up])

            # 4 参数类型 (含 doublet_d_cs_rev 逆向双峰)
            elif n_params == 4:
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)
                split_val = float(param_values_dict.get(prefix + "split", split_cfg["val"] if split_cfg else 13.98))
                split_low, split_up = apply_fix_bounds(prefix + "split", split_val, float(split_cfg["min"]), float(split_cfg["max"]))

                # 若为 Cs 逆向基准峰，初值赋予合适高度
                h_init = np.clip(max_y * 0.35 if s_type == "doublet_d_cs_rev" else max_y * 0.65, 10.0, h_upper_limit * 0.8)
                p0.extend([pos_val, h_init, fwhm_val, split_val])
                bounds_lower.extend([pos_low, 0.0, fwhm_low, split_low])
                bounds_upper.extend([pos_up, h_upper_limit, fwhm_up, split_up])

            # 5 参数类型
            elif n_params == 5:
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)
                split_val = float(param_values_dict.get(prefix + "split", split_cfg["val"] if split_cfg else 15.6))
                split_low, split_up = apply_fix_bounds(prefix + "split", split_val, float(split_cfg["min"]), float(split_cfg["max"]))

                if s_type == "doublet_p_p":
                    h_init = np.clip(max_y * 0.65, 10.0, h_upper_limit * 0.8)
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
                    h_init = np.clip(max_y * 0.6, 10.0, h_upper_limit * 0.8)
                    p0.extend([pos_val, h_init, fwhm_val, split_val, ffac_val])
                    bounds_lower.extend([pos_low, 0.0, fwhm_low, split_low, float(ffac_cfg["min"])])
                    bounds_upper.extend([pos_up, h_upper_limit, fwhm_up, split_up, float(ffac_cfg["max"])])

            # 6 参数类型: Fe3+ 多重态算子 (fe3_mult)
            elif n_params == 6 and s_type == "fe3_mult":
                shift_cfg = next((p for p in spec["params"] if p["id"] == "mult_shift"), None)
                mratio_cfg = next((p for p in spec["params"] if p["id"] == "mult_ratio"), None)
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)

                h_init = np.clip(max_y * 0.5, 10.0, h_upper_limit * 0.8)
                shift_val = float(param_values_dict.get(prefix + "mult_shift", shift_cfg["val"] if shift_cfg else 1.80))
                mratio_val = float(param_values_dict.get(prefix + "mult_ratio", mratio_cfg["val"] if mratio_cfg else 0.35))
                split_val = float(param_values_dict.get(prefix + "split", split_cfg["val"] if split_cfg else 13.55))

                shift_low, shift_up = apply_fix_bounds(prefix + "mult_shift", shift_val, float(shift_cfg["min"]), float(shift_cfg["max"]))
                split_low, split_up = apply_fix_bounds(prefix + "split", split_val, float(split_cfg["min"]), float(split_cfg["max"]))

                p0.extend([pos_val, h_init, fwhm_val, shift_val, mratio_val, split_val])
                bounds_lower.extend([pos_low, 0.0, fwhm_low, shift_low, float(mratio_cfg["min"]), split_low])
                bounds_upper.extend([pos_up, h_upper_limit, fwhm_up, shift_up, float(mratio_cfg["max"]), split_up])

    p0_safe = [
        float(np.clip(val, low + 1e-5, up - 1e-5))
        for val, low, up in zip(p0, bounds_lower, bounds_upper)
    ]
    return species_list, p0_safe, (bounds_lower, bounds_upper)


# ==============================================================================
# 2. 拟合执行与优化核心
# ==============================================================================
def execute_xps_fit(fit_x, fit_y, fit_bg, active_selection, param_values_dict,
                     line_shape_name, bg_mode_name, charge_shift=0.0, algorithm="curve_fit",
                     fixed_flags_dict=None):
    if fit_x is None or len(fit_x) < 10:
        raise ValueError("有效拟合点数过少 (至少需 10 个有效数据点)")

    active_peak_func = get_line_shape_func(line_shape_name)
    y_net_raw = np.maximum(fit_y - fit_bg, 0.0)
    y_net = apply_boundary_taper(fit_x, y_net_raw)
    max_y = float(np.max(y_net))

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
                parent_key = item["spec"].get("parent_key")
                if not parent_key:
                    k_lower = item["key"].lower()
                    if "fe2" in k_lower: parent_key = "Fe2+_main"
                    elif "fe3" in k_lower: parent_key = "Fe3+_main"
                    elif "co2" in k_lower: parent_key = "Co2+_main"
                    elif "co3" in k_lower: parent_key = "Co3+_main"
                    elif "c_sat" in k_lower or "pi" in k_lower: parent_key = "C_sp2"
                    else:
                        parent_key = next((k for k in main_heights if k.startswith(item["sym"])), None)

                h_parent_r, h_parent_l = _safe_get_parent_heights(main_heights, parent_key, (max_y * 0.5, max_y * 0.25))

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

    try:
        if algorithm == "differential_evolution":
            de_bounds = list(zip(bounds_lower, bounds_upper))
            def de_obj(p):
                return np.sum((y_net - dynamic_composite_model(fit_x, *p)) ** 2)
            res = differential_evolution(de_obj, de_bounds, maxiter=15, popsize=5, polish=True, seed=42)
            popt = res.x
        elif algorithm == "hybrid_de_lm":
            de_bounds = list(zip(bounds_lower, bounds_upper))
            def de_obj(p):
                return np.sum((y_net - dynamic_composite_model(fit_x, *p)) ** 2)
            res = differential_evolution(de_obj, de_bounds, maxiter=10, popsize=4, polish=False, seed=42)
            popt_global = np.clip(res.x, [b[0]+1e-5 for b in de_bounds], [b[1]-1e-5 for b in de_bounds])
            popt, _ = curve_fit(dynamic_composite_model, fit_x, y_net, p0=popt_global, bounds=bounds, maxfev=2500)
        else:
            popt, _ = curve_fit(dynamic_composite_model, fit_x, y_net, p0=p0, bounds=bounds, maxfev=2500)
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
            parent_key = item["spec"].get("parent_key")
            if not parent_key:
                k_lower = item["key"].lower()
                if "fe2" in k_lower: parent_key = "Fe2+_main"
                elif "fe3" in k_lower: parent_key = "Fe3+_main"
                elif "co2" in k_lower: parent_key = "Co2+_main"
                elif "co3" in k_lower: parent_key = "Co3+_main"
                elif "c_sat" in k_lower or "pi" in k_lower: parent_key = "C_sp2"
                else:
                    parent_key = next((k for k in main_heights_final if k.startswith(item["sym"])), None)

            h_parent_r, h_parent_l = _safe_get_parent_heights(main_heights_final, parent_key, (max_y * 0.5, max_y * 0.25))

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

    weights = 1.0 / np.maximum(fit_y, 1.0)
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