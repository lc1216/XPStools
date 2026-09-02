"""
xps_fit_engine.py - XPS 多物种物理分峰与拟合优化算法引擎 (与 UI 完全解耦)
职责：
1. 单组件物理峰形求值器 (支持 singlet, doublet_p, doublet_d, doublet_f, 多重态卫星峰等)
2. 约束边界与初值动态装配器
3. 拟合优化算法调度中心 (支持 curve_fit 及后续可扩展的 LM/Nelder-Mead/贝叶斯等算法)
4. 定量结果归并与导出矩阵组装
"""
import numpy as np
from scipy.optimize import curve_fit
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

from xps_database import ALL_ELEMENT_MODULES, apply_boundary_taper, get_trapz_func, calculate_valence_ratios
from xps_line_shapes import get_line_shape_func, symmetric_pseudo_voigt


# ==============================================================================
# 0. 原子级分峰物理求值器
# ==============================================================================
def evaluate_atomic_component(spec_type, x, p, spec_info, peak_func=symmetric_pseudo_voigt):
    """
    通用单组件物理求值器:
    每种 spec_type 严格消费固定数量的参数，并通过注入的 peak_func 计算，两端施加边界平滑收敛约束
    """
    col_edge, col_fill = spec_info.get("color", ('#0284c7', '#38bdf8'))
    r_branch = spec_info.get("branching_ratio", 0.50)
    ffac_default = spec_info.get("ck_broadening", 1.25)

    if spec_type == "singlet":
        pos, h, fwhm = p[0], p[1], p[2]
        y_sub = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        return y_sub, [(y_sub, "", col_edge, col_fill, pos)], 3

    elif spec_type == "doublet_p":
        pos, h, fwhm, split, ffac = p[0], p[1], p[2], p[3], p[4]
        h2 = h * (r_branch / max(ffac, 1e-4))
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm * ffac))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 5

    elif spec_type == "doublet_p_fe":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        ffac = ffac_default
        h2 = h * (r_branch / max(ffac, 1e-4))
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm * ffac))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "doublet_p_p":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        h2 = h * 0.50
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm))
        return y1 + y2, [
            (y1, "_2p3_2", col_edge, col_fill, pos),
            (y2, "_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "doublet_d":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        h2 = h * 0.6667
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm))
        return y1 + y2, [
            (y1, "_3d5_2", col_edge, col_fill, pos),
            (y2, "_3d3_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "doublet_f":
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        h2 = h * 0.75
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm))
        return y1 + y2, [
            (y1, "_4f7_2", col_edge, col_fill, pos),
            (y2, "_4f5_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type in ("satellite_p", "satellite_p_fe"):
        pos, h, fwhm, split = p[0], p[1], p[2], p[3]
        ffac = ffac_default
        h2 = h * (r_branch / max(ffac, 1e-4))
        y1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y2 = apply_boundary_taper(x, peak_func(x, pos + split, h2, fwhm * ffac))
        return y1 + y2, [
            (y1, "_Sat_2p3_2", col_edge, col_fill, pos),
            (y2, "_Sat_2p1_2", col_edge, col_fill, pos + split)
        ], 4

    elif spec_type == "fe3_mult":
        pos, h, fwhm, m_shift, m_ratio, split = p[0], p[1], p[2], p[3], p[4], p[5]
        col_m_e, col_m_f = spec_info.get("color_mult", ('#be185d', '#f472b6'))
        ffac = ffac_default
        h2_main = h * (r_branch / max(ffac, 1e-4))
        h2_mult = (h * m_ratio) * (r_branch / (max(ffac, 1e-4) * 1.05))

        y_m1 = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        y_mm = apply_boundary_taper(x, peak_func(x, pos + m_shift, h * m_ratio, fwhm * 1.05))
        y_s1 = apply_boundary_taper(x, peak_func(x, pos + split, h2_main, fwhm * ffac))
        y_sm = apply_boundary_taper(x, peak_func(x, pos + m_shift + split, h2_mult, fwhm * ffac * 1.05))
        return y_m1 + y_mm + y_s1 + y_sm, [
            (y_m1, "_Main_2p3_2", col_edge, col_fill, pos),
            (y_mm, "_Mult_2p3_2", col_m_e, col_m_f, pos + m_shift),
            (y_s1, "_Main_2p1_2", col_edge, col_fill, pos + split),
            (y_sm, "_Mult_2p1_2", col_m_e, col_m_f, pos + m_shift + split)
        ], 6

    else:
        pos, h, fwhm = p[0], p[1], p[2]
        y_sub = apply_boundary_taper(x, peak_func(x, pos, h, fwhm))
        return y_sub, [(y_sub, "", col_edge, col_fill, pos)], 3


# ==============================================================================
# 1. 拟合参数装配器
# ==============================================================================
def assemble_fit_parameters(active_selection, param_values_dict, max_y):
    """
    根据当前勾选物种与参数字典，装配初值向量 p0、物理约束边界 (bounds_lower, bounds_upper)
    """
    species_list = []
    p0 = []
    bounds_lower = []
    bounds_upper = []
    h_upper_limit = max(max_y * 3.0, 100.0)

    for sym, keys in active_selection.items():
        mod = ALL_ELEMENT_MODULES.get(sym)
        if not mod:
            continue
        for key in keys:
            if key not in mod.SPECIES_DEFINITIONS:
                continue
            spec = mod.SPECIES_DEFINITIONS[key]
            s_type = spec["type"]
            prefix = f"{sym}_{key}_"

            pos_cfg = next((p for p in spec["params"] if p["id"] == "pos"), None)
            fwhm_cfg = next((p for p in spec["params"] if p["id"] == "fwhm"), None)

            pos_val = param_values_dict.get(prefix + "pos", pos_cfg["val"] if pos_cfg else 0.0)
            fwhm_val = param_values_dict.get(prefix + "fwhm", fwhm_cfg["val"] if fwhm_cfg else 1.2)
            h_init = np.clip(max_y * (0.25 if "sat" in s_type else 0.70), 1e-4, h_upper_limit * 0.9)

            species_list.append({"sym": sym, "key": key, "spec": spec, "type": s_type})

            if s_type == "singlet":
                p0.extend([pos_val, h_init, fwhm_val])
                bounds_lower.extend([pos_cfg["min"], 0.0, fwhm_cfg["min"]])
                bounds_upper.extend([pos_cfg["max"], h_upper_limit, fwhm_cfg["max"]])

            elif s_type == "doublet_p":
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)
                ffac_cfg = next((p for p in spec["params"] if p["id"] == "fwhm_fac"), None)
                split_val = param_values_dict.get(prefix + "split", split_cfg["val"])
                ffac_val = param_values_dict.get(prefix + "fwhm_fac", ffac_cfg["val"])

                p0.extend([pos_val, h_init, fwhm_val, split_val, ffac_val])
                bounds_lower.extend([pos_cfg["min"], 0.0, fwhm_cfg["min"], split_cfg["min"], ffac_cfg["min"]])
                bounds_upper.extend([pos_cfg["max"], h_upper_limit, fwhm_cfg["max"], split_cfg["max"], ffac_cfg["max"]])

            elif s_type in ("doublet_p_fe", "doublet_p_p", "doublet_d", "doublet_f", "satellite_p", "satellite_p_fe"):
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)
                split_val = param_values_dict.get(prefix + "split", split_cfg["val"])

                p0.extend([pos_val, h_init, fwhm_val, split_val])
                bounds_lower.extend([pos_cfg["min"], 0.0, fwhm_cfg["min"], split_cfg["min"]])
                bounds_upper.extend([pos_cfg["max"], h_upper_limit, fwhm_cfg["max"], split_cfg["max"]])

            elif s_type == "fe3_mult":
                m_shift_cfg = next((p for p in spec["params"] if p["id"] == "mult_shift"), None)
                m_ratio_cfg = next((p for p in spec["params"] if p["id"] == "mult_ratio"), None)
                split_cfg = next((p for p in spec["params"] if p["id"] == "split"), None)

                m_shift = param_values_dict.get(prefix + "mult_shift", m_shift_cfg["val"])
                m_ratio = param_values_dict.get(prefix + "mult_ratio", m_ratio_cfg["val"])
                split_val = param_values_dict.get(prefix + "split", split_cfg["val"])

                p0.extend([pos_val, h_init, fwhm_val, m_shift, m_ratio, split_val])
                bounds_lower.extend([pos_cfg["min"], 0.0, fwhm_cfg["min"], m_shift_cfg["min"], m_ratio_cfg["min"], split_cfg["min"]])
                bounds_upper.extend([pos_cfg["max"], h_upper_limit, fwhm_cfg["max"], m_shift_cfg["max"], m_ratio_cfg["max"], split_cfg["max"]])

    return species_list, p0, (bounds_lower, bounds_upper)


# ==============================================================================
# 2. 拟合执行与结果组装总调度引擎 (算法扩展核心入口)
# ==============================================================================
def execute_xps_fit(fit_x, fit_y, fit_bg, active_selection, param_values_dict,
                     line_shape_name, bg_mode_name, charge_shift=0.0, algorithm="curve_fit"):
    """
    拟合执行引擎接口:
    支持无缝拔插替换或追加新的优化算法 (如 Levenberg-Marquardt, Nelder-Mead, 差分进化等)
    """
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
        idx = 0
        y_model = np.zeros_like(x_data, dtype=np.float64)
        for item in species_list:
            y_sub, _, n_consumed = evaluate_atomic_component(
                item["type"], x_data, params[idx:], item["spec"], peak_func=active_peak_func
            )
            y_model += y_sub
            idx += n_consumed
        return y_model

    # 算法调度分发中心 (如果未来扩展算法，仅需在此处扩展 elif 即可)
    if algorithm == "curve_fit":
        popt, _ = curve_fit(dynamic_composite_model, fit_x, y_net, p0=p0, bounds=bounds, maxfev=15000)
    else:
        # 预留扩展: 其他数值优化算法分支
        popt, _ = curve_fit(dynamic_composite_model, fit_x, y_net, p0=p0, bounds=bounds)

    # ---------------- 结果解析与定量归并 ----------------
    trapz = get_trapz_func()
    peaks_plot = []
    legend_custom_handles = [
        Line2D([0], [0], color='#94a3b8', lw=1.2, label='Raw Data'),
        Line2D([0], [0], color='#eab308', lw=1.5, label='Background'),
        Line2D([0], [0], color='#0f766e', lw=2.0, label='Total Fit')
    ]

    export_headers = ["Binding_Energy_eV", "Raw_Intensity", "Background", "Total_Fit"]
    export_columns = [fit_x, fit_y, fit_bg]

    y_total_net = np.zeros_like(fit_x, dtype=np.float64)
    report_sections = [
        "===== XPS 物理分峰分析报告 =====",
        f"• 拟合算法: {algorithm}",
        f"• 分峰线型: {line_shape_name}",
        f"• 背景模式: {bg_mode_name}"
    ]
    evaluated_components = []

    idx = 0
    for item in species_list:
        spec = item["spec"]
        sym = item["sym"]
        s_type = item["type"]

        y_comp, subpeaks, n_consumed = evaluate_atomic_component(
            s_type, fit_x, popt[idx:], spec, peak_func=active_peak_func
        )
        y_total_net += y_comp

        evaluated_components.append({
            "sym": sym,
            "key": item["key"],
            "spec": spec,
            "subpeaks": subpeaks,
            "type": s_type
        })

        for sub_y, suffix, c_e, c_f, sub_pos in subpeaks:
            peaks_plot.append((sub_y + fit_bg, c_e, c_f))
            export_headers.append(f"{sym}_{item['key']}{suffix}")
            export_columns.append(sub_y + fit_bg)

        if s_type == "fe3_mult":
            c_edge, c_fill = spec.get("color_mult", ('#be185d', '#f472b6'))
        else:
            c_edge, c_fill = spec.get("color", ('#0284c7', '#38bdf8'))

        legend_custom_handles.append(mpatches.Patch(facecolor=c_fill, edgecolor=c_edge, alpha=0.6, label=spec["name"]))
        main_pos = subpeaks[0][4]
        report_sections.append(f"• {spec['name']}: {main_pos:.2f} eV (FWHM: {popt[idx+2]:.2f} eV)")

        idx += n_consumed

    y_total = y_total_net + fit_bg
    export_columns.insert(3, y_total)

    _, quant_report = calculate_valence_ratios(evaluated_components, fit_x, trapz)
    report_sections.append(quant_report)
    full_report_text = "\n".join(report_sections)

    fit_context = {
        "x": fit_x,
        "y_raw": fit_y,
        "y_bg": fit_bg,
        "y_total": y_total,
        "charge_shift": charge_shift,
        "line_shape": line_shape_name,
        "bg_mode": bg_mode_name,
        "evaluated_components": evaluated_components,
        "quant_report": quant_report,
        "report_text": full_report_text,
        "export_headers": export_headers,
        "export_columns": export_columns,
        "active_selection": active_selection,
        "trapz_func": trapz,
    }

    return {
        "y_total": y_total,
        "peaks_plot": peaks_plot,
        "legend_handles": legend_custom_handles,
        "report_text": full_report_text,
        "fit_context": fit_context
    }