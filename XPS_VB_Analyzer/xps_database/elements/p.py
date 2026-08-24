"""
xps_database/elements/p.py - P 2p 物理规范与模型
"""
import numpy as np
from ..common import pseudo_voigt, get_trapz_func

def p2p_single_model(x, p_pos, p_h, split, fwhm_p):
    y_p_32 = pseudo_voigt(x, p_pos, p_h, fwhm_p)
    y_p_12 = pseudo_voigt(x, p_pos + split, p_h * 0.5, fwhm_p)
    return y_p_32 + y_p_12

def p2p_single_postprocess(x, y_raw, bg, popt):
    p_pos, p_h, split, fwhm_p = popt
    y_p_32 = pseudo_voigt(x, p_pos, p_h, fwhm_p)
    y_p_12 = pseudo_voigt(x, p_pos + split, p_h * 0.5, fwhm_p)
    y_total = y_p_32 + y_p_12 + bg
    trapz = get_trapz_func()
    area_total = trapz(y_p_32 + y_p_12, x)

    peaks_plot = [(y_p_32 + bg, '#0284c7', '#38bdf8'), (y_p_12 + bg, '#0284c7', '#93c5fd')]
    labels_info = [(p_pos, np.max(y_p_32 + bg), f'{p_pos:.2f} $\\mathrm{{(PO_4^{{3-}})}}$', '#0284c7')]
    report = (
        f"===== P 2p 拟合结果 (单相标准物理约束) =====\n\n"
        f"• PO₄³⁻ 2p3/2: {p_pos:.2f} eV (FWHM: {fwhm_p:.2f} eV)\n"
        f"• PO₄³⁻ 2p1/2: {p_pos+split:.2f} eV (锁定 0.5× 面积比)\n"
        f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n"
        f"• 总吸收峰面积: {area_total:.1f}\n"
    )
    export_headers = ["Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit", "PO4_2p3_2", "PO4_2p1_2"]
    export_columns = [x, y_raw, bg, y_total, y_p_32 + bg, y_p_12 + bg]
    return y_total, peaks_plot, labels_info, report, export_headers, export_columns

def p2p_dual_model(x, p1_pos, p1_h, p2_pos, p2_h, split, fwhm_p1, fwhm_p2):
    y_p1_32 = pseudo_voigt(x, p1_pos, p1_h, fwhm_p1)
    y_p1_12 = pseudo_voigt(x, p1_pos + split, p1_h * 0.5, fwhm_p1)
    y_p2_32 = pseudo_voigt(x, p2_pos, p2_h, fwhm_p2)
    y_p2_12 = pseudo_voigt(x, p2_pos + split, p2_h * 0.5, fwhm_p2)
    return y_p1_32 + y_p1_12 + y_p2_32 + y_p2_12

def p2p_dual_postprocess(x, y_raw, bg, popt):
    p1_pos, p1_h, p2_pos, p2_h, split, fwhm_p1, fwhm_p2 = popt
    y_p1_32 = pseudo_voigt(x, p1_pos, p1_h, fwhm_p1)
    y_p1_12 = pseudo_voigt(x, p1_pos + split, p1_h * 0.5, fwhm_p1)
    y_p2_32 = pseudo_voigt(x, p2_pos, p2_h, fwhm_p2)
    y_p2_12 = pseudo_voigt(x, p2_pos + split, p2_h * 0.5, fwhm_p2)
    y_total = y_p1_32 + y_p1_12 + y_p2_32 + y_p2_12 + bg

    trapz = get_trapz_func()
    area_p1 = trapz(y_p1_32 + y_p1_12, x)
    area_p2 = trapz(y_p2_32 + y_p2_12, x)
    pct_p1 = (area_p1 / (area_p1 + area_p2)) * 100.0
    pct_p2 = 100.0 - pct_p1

    peaks_plot = [
        (y_p1_32 + bg, '#0284c7', '#38bdf8'), (y_p1_12 + bg, '#0284c7', '#93c5fd'),
        (y_p2_32 + bg, '#7c3aed', '#a78bfa'), (y_p2_12 + bg, '#7c3aed', '#c4b5fd')
    ]
    labels_info = [
        (p1_pos, np.max(y_p1_32 + bg), f'{p1_pos:.2f} $\\mathrm{{(PO_4^{{3-}})}}$', '#0284c7'),
        (p2_pos, np.max(y_p2_32 + bg), f'{p2_pos:.2f} $\\mathrm{{(P_2O_7^{{4-}})}}$', '#7c3aed')
    ]
    report = (
        f"===== P 2p 拟合结果 (双相标准物理约束) =====\n\n"
        f"• PO₄³⁻ 2p3/2: {p1_pos:.2f} eV (FWHM: {fwhm_p1:.2f} eV)\n"
        f"• PO₄³⁻ 2p1/2: {p1_pos+split:.2f} eV (锁定 0.5× 面积比)\n"
        f"• P₂O₇⁴⁻ 2p3/2: {p2_pos:.2f} eV (FWHM: {fwhm_p2:.2f} eV)\n"
        f"• P₂O₇⁴⁻ 2p1/2: {p2_pos+split:.2f} eV (锁定 0.5× 面积比)\n"
        f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n\n"
        f"==== 物种相对占比 ====\n"
        f"• 正磷酸根 (PO₄³⁻): {pct_p1:.1f} %\n"
        f"• 焦磷酸根 (P₂O₇⁴⁻): {pct_p2:.1f} %\n"
    )
    export_headers = [
        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
        "PO4_2p3_2", "PO4_2p1_2", "P2O7_2p3_2", "P2O7_2p1_2"
    ]
    export_columns = [x, y_raw, bg, y_total, y_p1_32 + bg, y_p1_12 + bg, y_p2_32 + bg, y_p2_12 + bg]
    return y_total, peaks_plot, labels_info, report, export_headers, export_columns

CONFIG = {
    "P 2p (单一物种: PO₄³⁻ 单相 2 峰)": {
        "range_default": (128.0, 138.0),
        "model_func": p2p_single_model,
        "postprocess_func": p2p_single_postprocess,
        "ui_groups": [
            {
                "title": "3. P 2p 单相峰位预设 (eV)",
                "params": [
                    {"id": "p_pos", "label": "PO₄³⁻ 2p3/2 初值:", "val": 133.20, "min": 131.0, "max": 136.0, "step": 0.05},
                    {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.90, "step": 0.01},
                ]
            },
            {
                "title": "4. P 2p 半峰宽 (FWHM) 约束",
                "params": [
                    {"id": "fwhm_p", "label": "PO₄³⁻ FWHM (eV):", "val": 1.25, "min": 0.6, "max": 2.5, "step": 0.05},
                ]
            }
        ],
        "fit_bounds": lambda max_y, p_dict: (
            [p_dict["p_pos"], max_y * 0.90, p_dict["split"], p_dict["fwhm_p"]],
            [132.0, 0.0, 0.83, 0.70],
            [134.5, max_y * 1.5, 0.88, 1.80]
        )
    },

    "P 2p (混合物种: PO₄³⁻ + P₂O₇⁴⁻ 双相 4 峰)": {
        "range_default": (128.0, 138.0),
        "model_func": p2p_dual_model,
        "postprocess_func": p2p_dual_postprocess,
        "ui_groups": [
            {
                "title": "3. P 2p 混合双相峰位预设 (eV)",
                "params": [
                    {"id": "p1_pos", "label": "PO₄³⁻ 2p3/2 初值:", "val": 133.15, "min": 131.0, "max": 134.5, "step": 0.05},
                    {"id": "p2_pos", "label": "P₂O₇⁴⁻ 2p3/2 初值:", "val": 134.00, "min": 133.0, "max": 136.0, "step": 0.05},
                    {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.90, "step": 0.01},
                ]
            },
            {
                "title": "4. P 2p 半峰宽 (FWHM) 约束",
                "params": [
                    {"id": "fwhm_p1", "label": "PO₄³⁻ FWHM (eV):", "val": 1.15, "min": 0.6, "max": 2.5, "step": 0.05},
                    {"id": "fwhm_p2", "label": "P₂O₇⁴⁻ FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.5, "step": 0.05},
                ]
            }
        ],
        "fit_bounds": lambda max_y, p_dict: (
            [p_dict["p1_pos"], max_y * 0.60, p_dict["p2_pos"], max_y * 0.40, p_dict["split"], p_dict["fwhm_p1"], p_dict["fwhm_p2"]],
            [132.2, 0.0, 133.3, 0.0, 0.83, 0.70, 0.70],
            [133.6, max_y * 1.5, 134.9, max_y * 1.5, 0.88, 1.80, 1.80]
        )
    }
}