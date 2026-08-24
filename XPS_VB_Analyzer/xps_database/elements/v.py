"""
xps_database/elements/v.py - V 2p & O 1s 联合物理规范与模型
"""
import numpy as np
from ..common import pseudo_voigt, get_trapz_func

def v2p_o1s_single_sat_model(x, v3_pos, v3_h, sat_pos, sat_h, o_latt_pos, o_latt_h, o_surf_pos, o_surf_h,
                             split, fwhm_v3, fwhm_sat, fwhm_olatt, fwhm_osurf, fwhm_12_factor):
    fwhm_v3_12 = fwhm_v3 * fwhm_12_factor
    y_v3_32 = pseudo_voigt(x, v3_pos, v3_h, fwhm_v3)
    y_v3_12 = pseudo_voigt(x, v3_pos + split, v3_h * 0.5, fwhm_v3_12)
    y_sat   = pseudo_voigt(x, sat_pos, sat_h, fwhm_sat)
    y_olatt = pseudo_voigt(x, o_latt_pos, o_latt_h, fwhm_olatt)
    y_osurf = pseudo_voigt(x, o_surf_pos, o_surf_h, fwhm_osurf)
    return y_v3_32 + y_v3_12 + y_sat + y_olatt + y_osurf

def v2p_o1s_single_sat_postprocess(x, y_raw, bg, popt):
    v3_pos, v3_h, sat_pos, sat_h, o_latt_pos, o_latt_h, o_surf_pos, o_surf_h, split, fwhm_v3, fwhm_sat, fwhm_olatt, fwhm_osurf, fwhm_fac = popt
    fwhm_v3_12 = fwhm_v3 * fwhm_fac

    y_v3_32 = pseudo_voigt(x, v3_pos, v3_h, fwhm_v3)
    y_v3_12 = pseudo_voigt(x, v3_pos + split, v3_h * 0.5, fwhm_v3_12)
    y_sat   = pseudo_voigt(x, sat_pos, sat_h, fwhm_sat)
    y_olatt = pseudo_voigt(x, o_latt_pos, o_latt_h, fwhm_olatt)
    y_osurf = pseudo_voigt(x, o_surf_pos, o_surf_h, fwhm_osurf)

    y_total = y_v3_32 + y_v3_12 + y_sat + y_olatt + y_osurf + bg

    trapz = get_trapz_func()
    area_v3_32 = trapz(y_v3_32, x)

    peaks_plot = [
        (y_v3_32 + bg, '#0284c7', '#38bdf8'), # V3+ 2p3/2
        (y_sat + bg,   '#059669', '#34d399'), # V Sat
        (y_v3_12 + bg, '#0284c7', '#93c5fd'), # V3+ 2p1/2
        (y_olatt + bg, '#e11d48', '#fda4af'), # O 1s Lattice
        (y_osurf + bg, '#d97706', '#fde68a')  # O 1s Surface
    ]
    labels_info = [
        (v3_pos, np.max(y_v3_32 + bg), f'{v3_pos:.2f} $\\mathrm{{(V^{{3+}})}}$', '#0284c7'),
        (v3_pos + split, np.max(y_v3_12 + bg), f'{v3_pos+split:.2f} $\\mathrm{{(2p_{{1/2}})}}$', '#0284c7'),
        (sat_pos, np.max(y_sat + bg), f'{sat_pos:.2f} (Sat)', '#059669'),
        (o_latt_pos, np.max(y_olatt + bg), f'{o_latt_pos:.2f} $\\mathrm{{(O_{{latt}})}}$', '#e11d48')
    ]
    report = (
        f"===== V 2p & O 1s 联合解叠拟合 (V³⁺ 单相 + 卫星峰) =====\n\n"
        f"• V³⁺ 2p3/2: {v3_pos:.2f} eV (FWHM: {fwhm_v3:.2f} eV)\n"
        f"• V³⁺ 2p1/2: {v3_pos+split:.2f} eV (FWHM: {fwhm_v3_12:.2f} eV, 锁定 0.5× 面积比)\n"
        f"• V 卫星峰 (Sat): {sat_pos:.2f} eV (FWHM: {fwhm_sat:.2f} eV)\n"
        f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n\n"
        f"==== 氧物种归属 (O 1s) ====\n"
        f"• 晶格氧 (O_latt): {o_latt_pos:.2f} eV (FWHM: {fwhm_olatt:.2f} eV)\n"
        f"• 表面/吸附氧 (O_surf): {o_surf_pos:.2f} eV (FWHM: {fwhm_osurf:.2f} eV)\n"
        f"• V³⁺ 2p3/2 主峰面积: {area_v3_32:.1f}\n"
    )
    export_headers = [
        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
        "V3+_2p3_2", "V_Sat", "V3+_2p1_2", "O_Lattice_1s", "O_Surface_1s"
    ]
    export_columns = [x, y_raw, bg, y_total, y_v3_32 + bg, y_sat + bg, y_v3_12 + bg, y_olatt + bg, y_osurf + bg]
    return y_total, peaks_plot, labels_info, report, export_headers, export_columns

def v2p_o1s_dual_sat_model(x, v3_pos, v3_h, v4_pos, v4_h, sat_pos, sat_h, o_latt_pos, o_latt_h, o_surf_pos, o_surf_h,
                           split, fwhm_v3, fwhm_v4, fwhm_sat, fwhm_olatt, fwhm_osurf, fwhm_12_factor):
    fwhm_v3_12 = fwhm_v3 * fwhm_12_factor
    fwhm_v4_12 = fwhm_v4 * fwhm_12_factor
    y_v3_32 = pseudo_voigt(x, v3_pos, v3_h, fwhm_v3)
    y_v3_12 = pseudo_voigt(x, v3_pos + split, v3_h * 0.5, fwhm_v3_12)
    y_v4_32 = pseudo_voigt(x, v4_pos, v4_h, fwhm_v4)
    y_v4_12 = pseudo_voigt(x, v4_pos + split, v4_h * 0.5, fwhm_v4_12)
    y_sat   = pseudo_voigt(x, sat_pos, sat_h, fwhm_sat)
    y_olatt = pseudo_voigt(x, o_latt_pos, o_latt_h, fwhm_olatt)
    y_osurf = pseudo_voigt(x, o_surf_pos, o_surf_h, fwhm_osurf)
    return y_v3_32 + y_v3_12 + y_v4_32 + y_v4_12 + y_sat + y_olatt + y_osurf

def v2p_o1s_dual_sat_postprocess(x, y_raw, bg, popt):
    v3_pos, v3_h, v4_pos, v4_h, sat_pos, sat_h, o_latt_pos, o_latt_h, o_surf_pos, o_surf_h, split, fwhm_v3, fwhm_v4, fwhm_sat, fwhm_olatt, fwhm_osurf, fwhm_fac = popt
    fwhm_v3_12 = fwhm_v3 * fwhm_fac
    fwhm_v4_12 = fwhm_v4 * fwhm_fac

    y_v3_32 = pseudo_voigt(x, v3_pos, v3_h, fwhm_v3)
    y_v3_12 = pseudo_voigt(x, v3_pos + split, v3_h * 0.5, fwhm_v3_12)
    y_v4_32 = pseudo_voigt(x, v4_pos, v4_h, fwhm_v4)
    y_v4_12 = pseudo_voigt(x, v4_pos + split, v4_h * 0.5, fwhm_v4_12)
    y_sat   = pseudo_voigt(x, sat_pos, sat_h, fwhm_sat)
    y_olatt = pseudo_voigt(x, o_latt_pos, o_latt_h, fwhm_olatt)
    y_osurf = pseudo_voigt(x, o_surf_pos, o_surf_h, fwhm_osurf)

    y_total = y_v3_32 + y_v3_12 + y_v4_32 + y_v4_12 + y_sat + y_olatt + y_osurf + bg

    trapz = get_trapz_func()
    area_v3_32 = trapz(y_v3_32, x)
    area_v4_32 = trapz(y_v4_32, x)
    pct_v3 = (area_v3_32 / (area_v3_32 + area_v4_32)) * 100.0
    pct_v4 = 100.0 - pct_v3

    peaks_plot = [
        (y_v3_32 + bg, '#0284c7', '#38bdf8'), # V3+ 2p3/2
        (y_v4_32 + bg, '#ea580c', '#fb923c'), # V4+ 2p3/2
        (y_sat + bg,   '#059669', '#34d399'), # V Sat
        (y_v3_12 + bg, '#0284c7', '#93c5fd'), # V3+ 2p1/2
        (y_v4_12 + bg, '#ea580c', '#fdba74'), # V4+ 2p1/2
        (y_olatt + bg, '#e11d48', '#fda4af'), # O 1s Lattice
        (y_osurf + bg, '#d97706', '#fde68a')  # O 1s Surface
    ]
    labels_info = [
        (v3_pos, np.max(y_v3_32 + bg), f'{v3_pos:.2f} $\\mathrm{{(V^{{3+}})}}$', '#0284c7'),
        (v4_pos, np.max(y_v4_32 + bg), f'{v4_pos:.2f} $\\mathrm{{(V^{{4+}})}}$', '#ea580c'),
        (v3_pos + split, np.max(y_v3_12 + bg), f'{v3_pos+split:.2f}', '#0284c7'),
        (sat_pos, np.max(y_sat + bg), f'{sat_pos:.2f} (Sat)', '#059669'),
        (o_latt_pos, np.max(y_olatt + bg), f'{o_latt_pos:.2f} $\\mathrm{{(O_{{latt}})}}$', '#e11d48')
    ]
    report = (
        f"===== V 2p & O 1s 联合解叠拟合 (V³⁺/V⁴⁺ 混合相 + 卫星峰) =====\n\n"
        f"• V³⁺ 2p3/2: {v3_pos:.2f} eV (FWHM: {fwhm_v3:.2f} eV)\n"
        f"• V⁴⁺ 2p3/2: {v4_pos:.2f} eV (FWHM: {fwhm_v4:.2f} eV)\n"
        f"• V³⁺ 2p1/2: {v3_pos+split:.2f} eV (锁定 0.5× 面积比)\n"
        f"• V⁴⁺ 2p1/2: {v4_pos+split:.2f} eV (锁定 0.5× 面积比)\n"
        f"• V 卫星峰 (Sat): {sat_pos:.2f} eV (FWHM: {fwhm_sat:.2f} eV)\n"
        f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n\n"
        f"==== 氧物种归属 (O 1s) ====\n"
        f"• 晶格氧 (O_latt): {o_latt_pos:.2f} eV (FWHM: {fwhm_olatt:.2f} eV)\n"
        f"• 表面/吸附氧 (O_surf): {o_surf_pos:.2f} eV (FWHM: {fwhm_osurf:.2f} eV)\n\n"
        f"==== 钒价态相对占比 ====\n"
        f"• V³⁺ 相对占比: {pct_v3:.1f} %\n"
        f"• V⁴⁺ 相对占比: {pct_v4:.1f} %\n"
    )
    export_headers = [
        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
        "V3+_2p3_2", "V4+_2p3_2", "V_Sat", "V3+_2p1_2", "V4+_2p1_2", "O_Lattice_1s", "O_Surface_1s"
    ]
    export_columns = [x, y_raw, bg, y_total, y_v3_32 + bg, y_v4_32 + bg, y_sat + bg, y_v3_12 + bg, y_v4_12 + bg, y_olatt + bg, y_osurf + bg]
    return y_total, peaks_plot, labels_info, report, export_headers, export_columns

CONFIG = {
    "V 2p & O 1s (V³⁺ + 卫星峰 + 晶格氧/表面氧)": {
        "range_default": (511.0, 535.0),
        "model_func": v2p_o1s_single_sat_model,
        "postprocess_func": v2p_o1s_single_sat_postprocess,
        "ui_groups": [
            {
                "title": "3. V 2p & O 1s 峰位预设 (eV)",
                "params": [
                    {"id": "v3_pos", "label": "V³⁺ 2p3/2 初值:", "val": 516.20, "min": 515.0, "max": 517.5, "step": 0.05},
                    {"id": "sat_pos", "label": "V 卫星峰 (Sat):", "val": 521.20, "min": 519.8, "max": 522.5, "step": 0.05},
                    {"id": "o_latt_pos", "label": "晶格氧 O_latt 初值:", "val": 530.80, "min": 529.5, "max": 531.5, "step": 0.05},
                    {"id": "o_surf_pos", "label": "表面氧 O_surf 初值:", "val": 532.20, "min": 531.6, "max": 533.5, "step": 0.05},
                    {"id": "split", "label": "V 2p 裂分能 (Split):", "val": 7.40, "min": 7.30, "max": 7.50, "step": 0.01},
                ]
            },
            {
                "title": "4. 半峰宽 (FWHM) 约束",
                "params": [
                    {"id": "fwhm_v3", "label": "V³⁺ FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
                    {"id": "fwhm_sat", "label": "V Sat FWHM:", "val": 2.50, "min": 1.5, "max": 5.0, "step": 0.1},
                    {"id": "fwhm_olatt", "label": "O_latt FWHM:", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
                    {"id": "fwhm_osurf", "label": "O_surf FWHM:", "val": 1.60, "min": 0.8, "max": 2.5, "step": 0.05},
                    {"id": "fwhm_fac", "label": "2p1/2 展宽因子:", "val": 1.15, "min": 1.0, "max": 1.4, "step": 0.05},
                ]
            }
        ],
        "fit_bounds": lambda max_y, p_dict: (
            [p_dict["v3_pos"], max_y * 0.15, p_dict["sat_pos"], max_y * 0.05, 
             p_dict["o_latt_pos"], max_y * 0.85, p_dict["o_surf_pos"], max_y * 0.20,
             p_dict["split"], p_dict["fwhm_v3"], p_dict["fwhm_sat"], p_dict["fwhm_olatt"], p_dict["fwhm_osurf"], p_dict["fwhm_fac"]],
            [515.2, 0.0, 519.8, 0.0, 529.5, 0.0, 531.5, 0.0, 7.30, 0.8, 1.2, 0.8, 0.8, 1.05],
            [517.2, max_y * 0.6, 522.6, max_y * 0.3, 531.5, max_y * 1.5, 534.0, max_y * 0.8, 7.50, 2.2, 5.5, 2.2, 2.8, 1.35]
        )
    },

    "V 2p & O 1s (V³⁺ / V⁴⁺ + 卫星峰 + 晶格氧/表面氧)": {
        "range_default": (511.0, 535.0),
        "model_func": v2p_o1s_dual_sat_model,
        "postprocess_func": v2p_o1s_dual_sat_postprocess,
        "ui_groups": [
            {
                "title": "3. V 2p & O 1s 峰位预设 (eV)",
                "params": [
                    {"id": "v3_pos", "label": "V³⁺ 2p3/2 初值:", "val": 516.10, "min": 515.0, "max": 516.8, "step": 0.05},
                    {"id": "v4_pos", "label": "V⁴⁺ 2p3/2 初值:", "val": 517.15, "min": 516.5, "max": 518.2, "step": 0.05},
                    {"id": "sat_pos", "label": "V 卫星峰 (Sat):", "val": 521.20, "min": 519.8, "max": 522.5, "step": 0.05},
                    {"id": "o_latt_pos", "label": "晶格氧 O_latt 初值:", "val": 530.80, "min": 529.5, "max": 531.5, "step": 0.05},
                    {"id": "o_surf_pos", "label": "表面氧 O_surf 初值:", "val": 532.20, "min": 531.6, "max": 533.5, "step": 0.05},
                    {"id": "split", "label": "V 2p 裂分能 (Split):", "val": 7.40, "min": 7.30, "max": 7.50, "step": 0.01},
                ]
            },
            {
                "title": "4. 半峰宽 (FWHM) 约束",
                "params": [
                    {"id": "fwhm_v3", "label": "V³⁺ FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.5, "step": 0.05},
                    {"id": "fwhm_v4", "label": "V⁴⁺ FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
                    {"id": "fwhm_sat", "label": "V Sat FWHM:", "val": 2.50, "min": 1.5, "max": 5.0, "step": 0.1},
                    {"id": "fwhm_olatt", "label": "O_latt FWHM:", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
                    {"id": "fwhm_osurf", "label": "O_surf FWHM:", "val": 1.60, "min": 0.8, "max": 2.5, "step": 0.05},
                    {"id": "fwhm_fac", "label": "2p1/2 展宽因子:", "val": 1.15, "min": 1.0, "max": 1.4, "step": 0.05},
                ]
            }
        ],
        "fit_bounds": lambda max_y, p_dict: (
            [p_dict["v3_pos"], max_y * 0.12, p_dict["v4_pos"], max_y * 0.06, p_dict["sat_pos"], max_y * 0.04, 
             p_dict["o_latt_pos"], max_y * 0.85, p_dict["o_surf_pos"], max_y * 0.20,
             p_dict["split"], p_dict["fwhm_v3"], p_dict["fwhm_v4"], p_dict["fwhm_sat"], p_dict["fwhm_olatt"], p_dict["fwhm_osurf"], p_dict["fwhm_fac"]],
            [515.2, 0.0, 516.4, 0.0, 519.8, 0.0, 529.5, 0.0, 531.5, 0.0, 7.30, 0.8, 0.8, 1.2, 0.8, 0.8, 1.05],
            [516.8, max_y * 0.6, 518.2, max_y * 0.5, 522.6, max_y * 0.3, 531.5, max_y * 1.5, 534.0, max_y * 0.8, 7.50, 2.2, 2.2, 5.5, 2.2, 2.8, 1.35]
        )
    }
}