"""
xps_database/elements/fe.py - Fe 2p 物理规范与模型
"""
import numpy as np
from ..common import pseudo_voigt, get_trapz_func

# ----------------- 8 峰工程约束模型 (推荐) -----------------
def fe2p_8peak_model(x, fe2_pos, fe2_h, fe3_pos, fe3_h, fe3_mult_shift, fe3_mult_ratio,
                     sat1_pos, sat1_h, split, fwhm_fe2, fwhm_fe3, fwhm_sat1, fwhm_sat2,
                     ratio_12, fwhm_12_factor, sat2_h_ratio):
    fwhm_fe2_12 = fwhm_fe2 * fwhm_12_factor
    fwhm_fe3_12 = fwhm_fe3 * fwhm_12_factor

    y_fe2_32 = pseudo_voigt(x, fe2_pos, fe2_h, fwhm_fe2)
    y_fe3_32 = pseudo_voigt(x, fe3_pos, fe3_h, fwhm_fe3)
    y_fe3_mult_32 = pseudo_voigt(x, fe3_pos + fe3_mult_shift, fe3_h * fe3_mult_ratio, fwhm_fe3 * 1.05)
    y_sat1 = pseudo_voigt(x, sat1_pos, sat1_h, fwhm_sat1)

    y_fe2_12 = pseudo_voigt(x, fe2_pos + split, fe2_h * ratio_12, fwhm_fe2_12)
    y_fe3_12 = pseudo_voigt(x, fe3_pos + split, fe3_h * ratio_12, fwhm_fe3_12)
    y_fe3_mult_12 = pseudo_voigt(x, fe3_pos + fe3_mult_shift + split, fe3_h * fe3_mult_ratio * ratio_12, fwhm_fe3_12 * 1.05)
    y_sat2 = pseudo_voigt(x, sat1_pos + split, sat1_h * sat2_h_ratio, fwhm_sat2)

    return y_fe2_32 + y_fe3_32 + y_fe3_mult_32 + y_sat1 + y_fe2_12 + y_fe3_12 + y_fe3_mult_12 + y_sat2

def fe2p_8peak_postprocess(x, y_raw, bg, popt):
    fe2_pos, fe2_h, fe3_pos, fe3_h, fe3_mult_shift, fe3_mult_ratio, sat1_pos, sat1_h, split, fwhm_fe2, fwhm_fe3, fwhm_sat1, fwhm_sat2, ratio_12, fwhm_12_factor, sat2_h_ratio = popt
    fwhm_fe2_12 = fwhm_fe2 * fwhm_12_factor
    fwhm_fe3_12 = fwhm_fe3 * fwhm_12_factor

    y_fe2_32 = pseudo_voigt(x, fe2_pos, fe2_h, fwhm_fe2)
    y_fe3_32 = pseudo_voigt(x, fe3_pos, fe3_h, fwhm_fe3)
    y_fe3_mult_32 = pseudo_voigt(x, fe3_pos + fe3_mult_shift, fe3_h * fe3_mult_ratio, fwhm_fe3 * 1.05)
    y_sat1 = pseudo_voigt(x, sat1_pos, sat1_h, fwhm_sat1)

    y_fe2_12 = pseudo_voigt(x, fe2_pos + split, fe2_h * ratio_12, fwhm_fe2_12)
    y_fe3_12 = pseudo_voigt(x, fe3_pos + split, fe3_h * ratio_12, fwhm_fe3_12)
    y_fe3_mult_12 = pseudo_voigt(x, fe3_pos + fe3_mult_shift + split, fe3_h * fe3_mult_ratio * ratio_12, fwhm_fe3_12 * 1.05)
    y_sat2 = pseudo_voigt(x, sat1_pos + split, sat1_h * sat2_h_ratio, fwhm_sat2)

    y_total = y_fe2_32 + y_fe3_32 + y_fe3_mult_32 + y_sat1 + y_fe2_12 + y_fe3_12 + y_fe3_mult_12 + y_sat2 + bg

    trapz = get_trapz_func()
    area_fe2 = trapz(y_fe2_32, x)
    area_fe3 = trapz(y_fe3_32 + y_fe3_mult_32, x)
    pct_fe2 = (area_fe2 / (area_fe2 + area_fe3)) * 100.0
    pct_fe3 = 100.0 - pct_fe2

    peaks_plot = [
        (y_fe2_32 + bg, '#0284c7', '#38bdf8'),
        (y_fe3_32 + bg, '#ea580c', '#fb923c'),
        (y_fe3_mult_32 + bg, '#c2410c', '#fdba74'),
        (y_sat1 + bg,   '#059669', '#34d399'),
        (y_fe2_12 + bg, '#0284c7', '#38bdf8'),
        (y_fe3_12 + bg, '#ea580c', '#fb923c'),
        (y_fe3_mult_12 + bg, '#c2410c', '#fdba74'),
        (y_sat2 + bg,   '#059669', '#34d399')
    ]
    labels_info = [
        (fe2_pos, np.max(y_fe2_32 + bg), f'{fe2_pos:.2f} $\\mathrm{{(Fe^{{2+}})}}$', '#0284c7'),
        (fe3_pos, np.max(y_fe3_32 + bg), f'{fe3_pos:.2f} $\\mathrm{{(Fe^{{3+}})}}$', '#ea580c'),
        (fe3_pos + fe3_mult_shift, np.max(y_fe3_mult_32 + bg), f'{fe3_pos+fe3_mult_shift:.2f}', '#c2410c'),
        (sat1_pos, np.max(y_sat1 + bg), f'{sat1_pos:.2f} (Sat)', '#059669')
    ]
    report = (
        f"===== Fe 2p 拟合结果 (推荐 8 峰工程约束模型) =====\n\n"
        f"• Fe²⁺ 2p3/2: {fe2_pos:.2f} eV (FWHM: {fwhm_fe2:.2f})\n"
        f"• Fe³⁺ 2p3/2 主峰: {fe3_pos:.2f} eV (FWHM: {fwhm_fe3:.2f})\n"
        f"• Fe³⁺ 713 eV 伴峰: {fe3_pos+fe3_mult_shift:.2f} eV (位移: +{fe3_mult_shift:.2f} eV, 面积比: {fe3_mult_ratio:.2f})\n"
        f"• Sat1 卫星峰: {sat1_pos:.2f} eV (FWHM: {fwhm_sat1:.2f})\n"
        f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n"
        f"• Sat2 (2p1/2): {sat1_pos+split:.2f} eV (FWHM: {fwhm_sat2:.2f})\n\n"
        f"==== 价态相对占比 ====\n"
        f"• Fe²⁺ 相对占比: {pct_fe2:.1f} %\n"
        f"• Fe³⁺ 相对占比: {pct_fe3:.1f} %\n"
    )
    export_headers = [
        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
        "Fe2+_2p3_2", "Fe3+_2p3_2_Main", "Fe3+_2p3_2_Mult", "Sat1_2p3_2", 
        "Fe2+_2p1_2", "Fe3+_2p1_2_Main", "Fe3+_2p1_2_Mult", "Sat2_2p1_2"
    ]
    export_columns = [
        x, y_raw, bg, y_total, 
        y_fe2_32 + bg, y_fe3_32 + bg, y_fe3_mult_32 + bg, y_sat1 + bg, 
        y_fe2_12 + bg, y_fe3_12 + bg, y_fe3_mult_12 + bg, y_sat2 + bg
    ]
    return y_total, peaks_plot, labels_info, report, export_headers, export_columns

# ----------------- 常规 6 峰模型 -----------------
def fe2p_6peak_model(x, fe2_pos, fe2_h, fe3_pos, fe3_h, sat1_pos, sat1_h, split,
                     fwhm_fe2, fwhm_fe3, fwhm_sat1, fwhm_sat2, 
                     ratio_12, fwhm_12_factor, sat2_h_ratio):
    fwhm_fe2_12 = fwhm_fe2 * fwhm_12_factor
    fwhm_fe3_12 = fwhm_fe3 * fwhm_12_factor
    y_fe2_32 = pseudo_voigt(x, fe2_pos, fe2_h, fwhm_fe2)
    y_fe3_32 = pseudo_voigt(x, fe3_pos, fe3_h, fwhm_fe3)
    y_fe2_12 = pseudo_voigt(x, fe2_pos + split, fe2_h * ratio_12, fwhm_fe2_12)
    y_fe3_12 = pseudo_voigt(x, fe3_pos + split, fe3_h * ratio_12, fwhm_fe3_12)
    y_sat1   = pseudo_voigt(x, sat1_pos, sat1_h, fwhm_sat1)                            
    y_sat2   = pseudo_voigt(x, sat1_pos + split, sat1_h * sat2_h_ratio, fwhm_sat2)    
    return y_fe2_32 + y_fe3_32 + y_fe2_12 + y_fe3_12 + y_sat1 + y_sat2

def fe2p_6peak_postprocess(x, y_raw, bg, popt):
    fe2_pos, fe2_h, fe3_pos, fe3_h, sat1_pos, sat1_h, split, fwhm_fe2, fwhm_fe3, fwhm_sat1, fwhm_sat2, ratio_12, fwhm_12_factor, sat2_h_ratio = popt
    fwhm_fe2_12 = fwhm_fe2 * fwhm_12_factor
    fwhm_fe3_12 = fwhm_fe3 * fwhm_12_factor

    y_fe2_32 = pseudo_voigt(x, fe2_pos, fe2_h, fwhm_fe2)
    y_fe3_32 = pseudo_voigt(x, fe3_pos, fe3_h, fwhm_fe3)
    y_fe2_12 = pseudo_voigt(x, fe2_pos + split, fe2_h * ratio_12, fwhm_fe2_12)
    y_fe3_12 = pseudo_voigt(x, fe3_pos + split, fe3_h * ratio_12, fwhm_fe3_12)
    y_sat1   = pseudo_voigt(x, sat1_pos, sat1_h, fwhm_sat1)
    y_sat2   = pseudo_voigt(x, sat1_pos + split, sat1_h * sat2_h_ratio, fwhm_sat2)

    y_total = y_fe2_32 + y_fe3_32 + y_fe2_12 + y_fe3_12 + y_sat1 + y_sat2 + bg
    trapz = get_trapz_func()
    area_fe2 = trapz(y_fe2_32, x)
    area_fe3 = trapz(y_fe3_32, x)
    pct_fe2 = (area_fe2 / (area_fe2 + area_fe3)) * 100.0
    pct_fe3 = 100.0 - pct_fe2

    peaks_plot = [
        (y_fe2_32 + bg, '#0284c7', '#38bdf8'), (y_fe3_32 + bg, '#ea580c', '#fb923c'),
        (y_sat1 + bg,   '#059669', '#34d399'), (y_fe2_12 + bg, '#0284c7', '#38bdf8'),
        (y_fe3_12 + bg, '#ea580c', '#fb923c'), (y_sat2 + bg,   '#059669', '#34d399')
    ]
    labels_info = [
        (fe2_pos, np.max(y_fe2_32 + bg), f'{fe2_pos:.2f} $\\mathrm{{(Fe^{{2+}})}}$', '#0284c7'),
        (fe3_pos, np.max(y_fe3_32 + bg), f'{fe3_pos:.2f} $\\mathrm{{(Fe^{{3+}})}}$', '#ea580c'),
        (sat1_pos, np.max(y_sat1 + bg), f'{sat1_pos:.2f} (Sat)', '#059669')
    ]
    report = (
        f"===== Fe 2p 拟合结果 (常规 6 峰模型) =====\n\n"
        f"• Fe²⁺ 2p3/2: {fe2_pos:.2f} eV (FWHM: {fwhm_fe2:.2f})\n"
        f"• Fe³⁺ 2p3/2: {fe3_pos:.2f} eV (FWHM: {fwhm_fe3:.2f})\n"
        f"• Sat1 (2p3/2): {sat1_pos:.2f} eV (FWHM: {fwhm_sat1:.2f})\n"
        f"• 裂分能 (Split): {split:.2f} eV\n"
        f"• Sat2 (2p1/2): {sat1_pos+split:.2f} eV (FWHM: {fwhm_sat2:.2f})\n\n"
        f"==== 价态相对占比 ====\n"
        f"• Fe²⁺ 相对占比: {pct_fe2:.1f} %\n"
        f"• Fe³⁺ 相对占比: {pct_fe3:.1f} %\n"
    )
    export_headers = [
        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
        "Fe2+_2p3_2", "Fe3+_2p3_2", "Sat1_2p3_2", "Fe2+_2p1_2", "Fe3+_2p1_2", "Sat2_2p1_2"
    ]
    export_columns = [x, y_raw, bg, y_total, y_fe2_32 + bg, y_fe3_32 + bg, y_sat1 + bg, y_fe2_12 + bg, y_fe3_12 + bg, y_sat2 + bg]
    return y_total, peaks_plot, labels_info, report, export_headers, export_columns

# ----------------- 模块配置导出 -----------------
CONFIG = {
    "Fe 2p (推荐 8 峰工程模型: 解决 713 eV 多重态下凹)": {
        "range_default": (706.0, 736.0),
        "model_func": fe2p_8peak_model,
        "postprocess_func": fe2p_8peak_postprocess,
        "ui_groups": [
            {
                "title": "3. Fe 2p 峰位预设 (eV)",
                "params": [
                    {"id": "fe2_pos", "label": "Fe²⁺ 2p3/2 初值:", "val": 709.3, "min": 708.5, "max": 710.5, "step": 0.1},
                    {"id": "fe3_pos", "label": "Fe³⁺ 2p3/2 初值:", "val": 711.2, "min": 710.8, "max": 712.5, "step": 0.1},
                    {"id": "fe3_mult_shift", "label": "713 eV 伴峰位移:", "val": 1.90, "min": 1.5, "max": 2.4, "step": 0.05},
                    {"id": "fe3_mult_ratio", "label": "713 eV 伴峰高度比:", "val": 0.30, "min": 0.10, "max": 0.60, "step": 0.02},
                    {"id": "sat1_pos", "label": "Sat1 卫星峰初值:", "val": 715.8, "min": 714.8, "max": 718.0, "step": 0.1},
                    {"id": "split", "label": "裂分能 (Split):", "val": 13.62, "min": 13.0, "max": 14.5, "step": 0.05},
                ]
            },
            {
                "title": "4. Fe 2p 半峰宽 (FWHM) 约束",
                "params": [
                    {"id": "fwhm_fe2", "label": "Fe²⁺ FWHM:", "val": 1.90, "min": 1.0, "max": 3.5, "step": 0.05},
                    {"id": "fwhm_fe3", "label": "Fe³⁺ FWHM:", "val": 2.40, "min": 1.0, "max": 3.5, "step": 0.05},
                    {"id": "fwhm_sat1", "label": "Sat1 FWHM:", "val": 4.20, "min": 2.5, "max": 8.0, "step": 0.1},
                    {"id": "fwhm_sat2", "label": "Sat2 FWHM:", "val": 5.00, "min": 2.5, "max": 9.0, "step": 0.1},
                ]
            }
        ],
        "fit_bounds": lambda max_y, p_dict: (
            [p_dict["fe2_pos"], max_y * 0.40, p_dict["fe3_pos"], max_y * 0.50, p_dict["fe3_mult_shift"], p_dict["fe3_mult_ratio"],
             p_dict["sat1_pos"], max_y * 0.18, p_dict["split"], p_dict["fwhm_fe2"], p_dict["fwhm_fe3"], p_dict["fwhm_sat1"], p_dict["fwhm_sat2"], 0.65, 1.25, 0.70],
            [708.8, 0.0, 710.6, 0.0, 1.60, 0.10, 714.8, 0.0, 13.30, 1.3, 1.6, 2.5, 3.0, 0.45, 1.05, 0.30],
            [709.6, max_y * 1.5, 711.8, max_y * 1.5, 2.30, 0.55, 718.0, max_y * 0.6, 13.90, 2.4, 2.8, 6.5, 7.5, 0.95, 1.50, 1.20]
        )
    },

    "Fe 2p (常规 6 峰模型: Fe²⁺ / Fe³⁺ / Satellites)": {
        "range_default": (706.0, 736.0),
        "model_func": fe2p_6peak_model,
        "postprocess_func": fe2p_6peak_postprocess,
        "ui_groups": [
            {
                "title": "3. Fe 2p 峰位预设 (eV)",
                "params": [
                    {"id": "fe2_pos", "label": "Fe²⁺ 2p3/2 初值:", "val": 709.3, "min": 708.5, "max": 710.5, "step": 0.1},
                    {"id": "fe3_pos", "label": "Fe³⁺ 2p3/2 初值:", "val": 711.4, "min": 710.8, "max": 712.5, "step": 0.1},
                    {"id": "sat1_pos", "label": "Sat1 卫星峰初值:", "val": 716.2, "min": 715.0, "max": 720.0, "step": 0.2},
                    {"id": "split", "label": "裂分能 (Split):", "val": 13.62, "min": 13.0, "max": 14.5, "step": 0.05},
                ]
            },
            {
                "title": "4. Fe 2p 半峰宽 (FWHM) 约束",
                "params": [
                    {"id": "fwhm_fe2", "label": "Fe²⁺ FWHM:", "val": 1.90, "min": 1.0, "max": 4.0, "step": 0.05},
                    {"id": "fwhm_fe3", "label": "Fe³⁺ FWHM:", "val": 2.50, "min": 1.0, "max": 4.0, "step": 0.05},
                    {"id": "fwhm_sat1", "label": "Sat1 FWHM:", "val": 4.50, "min": 2.5, "max": 8.0, "step": 0.1},
                    {"id": "fwhm_sat2", "label": "Sat2 FWHM:", "val": 5.50, "min": 2.5, "max": 9.0, "step": 0.1},
                ]
            }
        ],
        "fit_bounds": lambda max_y, p_dict: (
            [p_dict["fe2_pos"], max_y * 0.45, p_dict["fe3_pos"], max_y * 0.55, p_dict["sat1_pos"], max_y * 0.20, p_dict["split"],
             p_dict["fwhm_fe2"], p_dict["fwhm_fe3"], p_dict["fwhm_sat1"], p_dict["fwhm_sat2"], 0.65, 1.30, 0.75],
            [708.8, 0.0, 710.8, 0.0, 715.2, 0.0, 13.40, 1.4, 1.8, 3.0, 3.5, 0.45, 1.10, 0.30],
            [709.6, max_y * 1.5, 711.8, max_y * 1.5, 718.5, max_y * 0.6, 13.85, 2.3, 2.8, 7.0, 8.0, 0.95, 1.60, 1.20]
        )
    }
}