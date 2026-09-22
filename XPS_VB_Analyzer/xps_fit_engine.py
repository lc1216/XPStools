"""
xps_fit_engine.py - XPS 极速拟合引擎 (金属解耦双峰 + 轻元素单峰卫星全兼容版)
核心改进:
1. 彻底解决 C_sat_pi 等轻元素单峰伴峰导致的索引溢出与无法收敛问题:
   - 增加对 satellite_single 算子的支持 (消耗 3 个参数 [pos, ratio, fwhm])；
   - 卫星单峰高度受控于 parent_key 主峰 (h = h_parent * ratio)，且严格小于主峰；
2. 保持 Co / Fe 等过渡金属体系的 doublet_p_p (5参数) 与 satellite_p (5参数左右解耦) 逻辑完全不变；
3. 增加对 parent_key 缺失时的智能安全回退，防止任何运行时 KeyError / IndexError。
"""
import numpy as np
from scipy.optimize import curve_fit, differential_evolution
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

from xps_database import ALL_ELEMENT_MODULES, apply_boundary_taper, get_trapz_func, calculate_valence_ratios
from xps_line_shapes import get_line_shape_func, symmetric_pseudo_voigt

# 静态强制锁定每种算子消耗的自由参数量
PARAM_COUNT_MAP = {
    "singlet": 3,
    "satellite_single": 3,   # 单峰卫星: [pos, ratio, fwhm]
    "biesinger_multiplet": 3,
    "doublet_p_fe": 4,
    "doublet_p_p": 5,        # [pos, h_r, fwhm, split, branch_ratio]
    "doublet_d": 4,
    "doublet_d_cs": 4,
    "doublet_d_cs_rev": 4,
    "doublet_d_ce": 4,
    "doublet_f": 4,
    "satellite_p": 5,        # 金属解耦卫星: [pos, ratio_r, fwhm, split, ratio_l]
    "satellite_p_fe": 5,
    "doublet_p": 5,
    "fe3_mult": 6
}


# ==============================================================================
# 0. 原子级分峰物理求值器 (支持主峰动态分支比与单/双卫星峰)
# ==============================================================================
def evaluate_atomic_component(spec_type, x, p, spec_info, peak_func=symmetric_pseudo_voigt):
    col_edge, col_fill = spec_info.get("color", ('#0284c7', '#38bdf8'))
    ffac_default = spec_info.get("ck_broadening", 1.20)

    # 1. 轻元素单峰卫星伴峰 (如 C 的 pi-pi* 伴峰): [pos, h, fwhm]
    if spec_type == "satellite_single":
        pos = float(p[0])
        h = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        y_sub = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        return y_sub, [(y_sub, "_Sat", col_edge, col_fill, pos)], 3

    # 2. 金属主自旋双峰: [pos, h_r, fwhm, split, branch_ratio]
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

    # 3. 金属左右解耦卫星峰: [pos, h_right, fwhm, split, h_left]
    elif spec_type in ("satellite_p", "satellite_p_fe"):
        pos = float(p[0])
        h_right = max(float(p[1]), 0.0)
        fwhm = max(float(p[2]), 0.1)
        split = float(p[3])
        h_left = max(float(p[4]), 0.0)
        ffac = spec_info.get("ck_broadening", 1.15)

        y1 = apply_boundary_taper(x, peak_func(x, pos, h_right, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h_left, max(fwhm * ffac, 0.1)))
        return y1 + y2, [
            (y1, "_Sat_2p3_2", col_edge, col_fill, pos),
            (y2, "_Sat_2p1_2", col_edge, col_fill, pos + split)
        ], 5

    # 4. 常规单峰
    elif spec_type == "singlet":
        pos, h, fwhm = float(p[0]), max(float(p[1]), 0.0), max(float(p[2]), 0.1)
        y_sub = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        return y_sub, [(y_sub, "", col_edge, col_fill, pos)], 3

    # 5. Biesinger 多重态峰簇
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

    # 6. 铁专用主双峰 (doublet_p_fe)
    elif spec_type == "doublet_p_fe":
        pos, h, fwhm, split = float(p[0]), max(float(p[1]), 0.0), max(float(p[2]), 0.1), float(p[3])
        ffac = ffac_default
        r_b = spec_info.get("branching_ratio", 0.50)
        h2 = h * (r_b / max(np.sqrt(ffac), 1e-4))
        
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, max(fwhm * ffac, 0.1)))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    # 7. 铈 Ce 3d 专用算子
    elif spec_type == "doublet_d_ce":
        pos_v, h_v, fwhm_v, split = float(p[0]), max(float(p[1]), 0.0), max(float(p[2]), 0.1), float(p[3])
        r_b = spec_info.get("branching_ratio", 0.75)
        ffac = spec_info.get("ck_broadening", 1.05)
        
        pos_u = pos_v + split
        fwhm_u = max(fwhm_v * ffac, 0.1)
        h_u = h_v * (r_b / max(ffac, 1e-4))

        y_v = apply_boundary_taper(x, peak_func(x, pos_v, h_v, fwhm_v))
        y_u = apply_boundary_taper(x, peak_func(x, pos_u, h_u, fwhm_u))

        return y_v + y_u, [
            (y_v, " (v, 3d5/2)", col_edge, col_fill, pos_v),
            (y_u, " (u, 3d3/2)", col_edge, col_fill, pos_u)
        ], 4

    # 默认兜底
    else:
        n_c = PARAM_COUNT_MAP.get(spec_type, 3)
        pos, h, fwhm = float(p[0]), max(float(p[1]), 0.0), max(float(p[2]), 0.1)
        y_sub = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        return y_sub, [(y_sub, "", col_edge, col_fill, pos)], n_c


# ==============================================================================
# 1. 拟合参数装配器
# ==============================================================================
def assemble_fit_parameters(active_selection, param_values_dict, max_y):
    species_list = []
    p0 = []
    bounds_lower = []
    bounds_upper = []
    h_upper_limit = max(max_y * 4.0, 500.0)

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

            # 判断是否为伴峰
            is_satellite = (s_type in ("satellite_p", "satellite_p_fe", "satellite_single")) or \
                           (spec.get("category") in ("Fe_sat", "Co_sat", "Ni_sat", "C_sat")) or \
                           ("sat" in key.lower())

            species_list.append({
                "sym": sym, "key": key, "spec": spec, "type": s_type,
                "n_params": n_params, "is_sat": is_satellite
            })

            # 3 参数类型 (常规单峰 OR 单峰卫星)
            if n_params == 3:
                if s_type == "satellite_single" or (is_satellite and s_type == "singlet"):
                    # 单峰卫星伴峰: [pos, ratio, fwhm]
                    sat_max = float(spec.get("sat_ratio_max", 0.15))
                    sat_max = min(sat_max, 0.95)
                    ratio_init = np.clip(0.04, 0.005, sat_max - 0.005)
                    p0.extend([pos_val, ratio_init, fwhm_val])
                    bounds_lower.extend([float(pos_cfg["min"]), 0.0, float(fwhm_cfg["min"])])
                    bounds_upper.extend([float(pos_cfg["max"]), sat_max, float(fwhm_cfg["max"])])
                else:
                    h_init = np.clip(max_y * 0.6, 10.0, h_upper_limit * 0.8)
                    p0.extend([pos_val, h_init, fwhm_val])
                    bounds_lower.extend([float(pos_cfg["min"]), 0.0, float(fwhm_cfg["min"])])
                    bounds_upper.extend([float(pos_cfg["max"]), h_upper_limit, float(fwhm_cfg["max"])])

            # 4 参数类型
            elif n_params == 4:
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)
                split_val = float(param_values_dict.get(prefix + "split", split_cfg["val"] if split_cfg else 15.4))
                h_init = np.clip(max_y * 0.65, 10.0, h_upper_limit * 0.8)
                p0.extend([pos_val, h_init, fwhm_val, split_val])
                bounds_lower.extend([float(pos_cfg["min"]), 0.0, float(fwhm_cfg["min"]), float(split_cfg["min"])])
                bounds_upper.extend([float(pos_cfg["max"]), h_upper_limit, float(fwhm_cfg["max"]), float(split_cfg["max"])])

            # 5 参数类型 (金属主双峰 doublet_p_p OR 金属解耦双峰卫星 satellite_p)
            elif n_params == 5:
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)
                split_val = float(param_values_dict.get(prefix + "split", split_cfg["val"] if split_cfg else 15.6))

                if s_type == "doublet_p_p":
                    h_init = np.clip(max_y * 0.65, 10.0, h_upper_limit * 0.8)
                    r_bounds = spec.get("branching_ratio_bounds", (0.45, 0.58))
                    r_init = np.clip(float(spec.get("branching_ratio", 0.52)), r_bounds[0] + 1e-3, r_bounds[1] - 1e-3)
                    
                    p0.extend([pos_val, h_init, fwhm_val, split_val, r_init])
                    bounds_lower.extend([float(pos_cfg["min"]), 0.0, float(fwhm_cfg["min"]), float(split_cfg["min"]), float(r_bounds[0])])
                    bounds_upper.extend([float(pos_cfg["max"]), h_upper_limit, float(fwhm_cfg["max"]), float(split_cfg["max"]), float(r_bounds[1])])

                elif is_satellite:
                    sat_max = float(spec.get("sat_ratio_max", 0.45))
                    sat_max = min(sat_max, 0.95)
                    ratio_r_init = np.clip(0.20, 0.01, sat_max - 0.01)
                    ratio_l_init = np.clip(0.08, 0.005, sat_max - 0.01)
                    
                    p0.extend([pos_val, ratio_r_init, fwhm_val, split_val, ratio_l_init])
                    bounds_lower.extend([float(pos_cfg["min"]), 0.0, float(fwhm_cfg["min"]), float(split_cfg["min"]), 0.0])
                    bounds_upper.extend([float(pos_cfg["max"]), sat_max, float(fwhm_cfg["max"]), float(split_cfg["max"]), sat_max])
                else:
                    ffac_cfg = next((p for p in spec["params"] if p["id"] == "fwhm_fac"), None)
                    ffac_val = float(param_values_dict.get(prefix + "fwhm_fac", ffac_cfg["val"] if ffac_cfg else 1.2))
                    h_init = np.clip(max_y * 0.6, 10.0, h_upper_limit * 0.8)
                    p0.extend([pos_val, h_init, fwhm_val, split_val, ffac_val])
                    bounds_lower.extend([float(pos_cfg["min"]), 0.0, float(fwhm_cfg["min"]), float(split_cfg["min"]), float(ffac_cfg["min"])])
                    bounds_upper.extend([float(pos_cfg["max"]), h_upper_limit, float(fwhm_cfg["max"]), float(split_cfg["max"]), float(ffac_cfg["max"])])

    p0_safe = [
        float(np.clip(val, low + 1e-4, up - 1e-4))
        for val, low, up in zip(p0, bounds_lower, bounds_upper)
    ]

    return species_list, p0_safe, (bounds_lower, bounds_upper)


# ==============================================================================
# 2. 拟合执行与优化核心
# ==============================================================================
def execute_xps_fit(fit_x, fit_y, fit_bg, active_selection, param_values_dict,
                     line_shape_name, bg_mode_name, charge_shift=0.0, algorithm="curve_fit"):
    if fit_x is None or len(fit_x) < 10:
        raise ValueError("有效拟合点数过少 (至少需 10 个有效数据点)")

    active_peak_func = get_line_shape_func(line_shape_name)
    y_net_raw = np.maximum(fit_y - fit_bg, 0.0)
    y_net = apply_boundary_taper(fit_x, y_net_raw)
    max_y = float(np.max(y_net))

    species_list, p0, bounds = assemble_fit_parameters(active_selection, param_values_dict, max_y)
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
                    r_b = float(params[idx + 4])
                    ffac = item["spec"].get("ck_broadening", 1.18)
                    h_l = h_r * (r_b / max(np.sqrt(ffac), 1e-4))
                else:
                    r_b = item["spec"].get("branching_ratio", 0.50)
                    ffac = item["spec"].get("ck_broadening", 1.20)
                    h_l = h_r * (r_b / max(np.sqrt(ffac), 1e-4))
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
                        # 兜底寻找同元素任意非卫星主峰
                        parent_key = next((k for k in main_heights if k.startswith(item["sym"])), None)

                h_parent_r, h_parent_l = main_heights.get(parent_key, (max_y * 0.5, max_y * 0.25))

                if s_type in ("satellite_p", "satellite_p_fe"):
                    ratio_r = p_slice[1]
                    ratio_l = p_slice[4]
                    p_slice[1] = h_parent_r * ratio_r
                    p_slice[4] = h_parent_l * ratio_l
                elif s_type == "satellite_single" or n_p == 3:
                    # 单峰卫星 (如 C pi-pi*): 仅需计算单个峰高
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
            popt_global = np.clip(res.x, [b[0]+1e-4 for b in de_bounds], [b[1]-1e-4 for b in de_bounds])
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
                r_b = float(popt[idx + 4])
                ffac = item["spec"].get("ck_broadening", 1.18)
                h_l = h_r * (r_b / max(np.sqrt(ffac), 1e-4))
            else:
                r_b = item["spec"].get("branching_ratio", 0.50)
                ffac = item["spec"].get("ck_broadening", 1.20)
                h_l = h_r * (r_b / max(np.sqrt(ffac), 1e-4))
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

            h_parent_r, h_parent_l = main_heights_final.get(parent_key, (max_y * 0.5, max_y * 0.25))

            if item["type"] in ("satellite_p", "satellite_p_fe"):
                popt_actual[idx + 1] = h_parent_r * popt[idx + 1]
                popt_actual[idx + 4] = h_parent_l * popt[idx + 4]
            elif item["type"] == "satellite_single" or n_p == 3:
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