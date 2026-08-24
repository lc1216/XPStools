"""
xps_database/elements/mo.py - Mo 3d 物理规范与模型
"""
import numpy as np
from ..common import pseudo_voigt, get_trapz_func

def mo3d_single_model(x, mo6_pos, mo6_h, split, fwhm_mo6):
    y_mo6_52 = pseudo_voigt(x, mo6_pos, mo6_h, fwhm_mo6)
    y_mo6_32 = pseudo_voigt(x, mo6_pos + split, mo6_h * 0.6667, fwhm_mo6)
    return y_mo6_52 + y_mo6_32

def mo3d_single_postprocess(x, y_raw, bg, popt):
    mo6_pos, mo6_h, split, fwhm_mo6 = popt
    y_mo6_52 = pseudo_voigt(x, mo6_pos, mo6_h, fwhm_mo6)
    y_mo6_32 = pseudo_voigt(x, mo6_pos + split, mo6_h * 0.6667, fwhm_mo6)
    y_total = y_mo6_52 + y_mo6_32 + bg

    trapz = get_trapz_func()
    area_total = trapz(y_mo6_52 + y_mo6_32, x)

    peaks_plot = [
        (y_mo6_52 + bg, '#0284c7', '#38bdf8'), (y_mo6_32 + bg, '#0284c7', '#93c5fd')
    ]
    labels_info = [
        (mo6_pos, np.max(y_mo6_52 + bg), f'{mo6_pos:.2f} $\\mathrm{{(Mo^{{6+}})}}$', '#0284c7'),
        (mo6_pos + split, np.max(y_mo6_32 + bg), f'{mo6_pos+split:.2f}', '#0284c7')
    ]
    report = (
        f"===== Mo 3d 拟合结果 (Mo⁶⁺ 单相标准物理约束) =====\n\n"
        f"• Mo⁶⁺ 3d5/2: {mo6_pos:.2f} eV (FWHM: {fwhm_mo6:.2f} eV)\n"
        f"• Mo⁶⁺ 3d3/2: {mo6_pos+split:.2f} eV (锁定 0.667× 面积比, 等宽)\n"
        f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n"
        f"• 总吸收峰面积: {area_total:.1f}\n"
    )
    export_headers = ["Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit", "Mo6+_3d5_2", "Mo6+_3d3_2"]
    export_columns = [x, y_raw, bg, y_total, y_mo6_52 + bg, y_mo6_32 + bg]
    return y_total, peaks_plot, labels_info, report, export_headers, export_columns

def mo3d_dual_model(x, mo5_pos, mo5_h, mo6_pos, mo6_h, split, fwhm_mo5, fwhm_mo6):
    y_mo5_52 = pseudo_voigt(x, mo5_pos, mo5_h, fwhm_mo5)
    y_mo5_32 = pseudo_voigt(x, mo5_pos + split, mo5_h * 0.6667, fwhm_mo5)
    y_mo6_52 = pseudo_voigt(x, mo6_pos, mo6_h, fwhm_mo6)
    y_mo6_32 = pseudo_voigt(x, mo6_pos + split, mo6_h * 0.6667, fwhm_mo6)
    return y_mo5_52 + y_mo5_32 + y_mo6_52 + y_mo6_32

def mo3d_dual_postprocess(x, y_raw, bg, popt):
    mo5_pos, mo5_h, mo6_pos, mo6_h, split, fwhm_mo5, fwhm_mo6 = popt
    y_mo5_52 = pseudo_voigt(x, mo5_pos, mo5_h, fwhm_mo5)
    y_mo5_32 = pseudo_voigt(x, mo5_pos + split, mo5_h * 0.6667, fwhm_mo5)
    y_mo6_52 = pseudo_voigt(x, mo6_pos, mo6_h, fwhm_mo6)
    y_mo6_32 = pseudo_voigt(x, mo6_pos + split, mo6_h * 0.6667, fwhm_mo6)
    y_total = y_mo5_52 + y_mo5_32 + y_mo6_52 + y_mo6_32 + bg

    trapz = get_trapz_func()
    area_mo5 = trapz(y_mo5_52, x)
    area_mo6 = trapz(y_mo6_52, x)
    pct_mo5 = (area_mo5 / (area_mo5 + area_mo6)) * 100.0
    pct_mo6 = 100.0 - pct_mo5

    peaks_plot = [
        (y_mo5_52 + bg, '#ea580c', '#fb923c'), (y_mo5_32 + bg, '#ea580c', '#fdba74'),
        (y_mo6_52 + bg, '#0284c7', '#38bdf8'), (y_mo6_32 + bg, '#0284c7', '#93c5fd')
    ]
    labels_info = [
        (mo5_pos, np.max(y_mo5_52 + bg), f'{mo5_pos:.2f} $\\mathrm{{(Mo^{{5+}})}}$', '#ea580c'),
        (mo6_pos, np.max(y_mo6_52 + bg), f'{mo6_pos:.2f} $\\mathrm{{(Mo^{{6+}})}}$', '#0284c7')
    ]
    report = (
        f"===== Mo 3d 拟合结果 (Mo⁵⁺/Mo⁶⁺ 双相标准物理约束) =====\n\n"
        f"• Mo⁵⁺ 3d5/2: {mo5_pos:.2f} eV (FWHM: {fwhm_mo5:.2f} eV)\n"
        f"• Mo⁵⁺ 3d3/2: {mo5_pos+split:.2f} eV (锁定 0.667× 面积比)\n"
        f"• Mo⁶⁺ 3d5/2: {mo6_pos:.2f} eV (FWHM: {fwhm_mo6:.2f} eV)\n"
        f"• Mo⁶⁺ 3d3/2: {mo6_pos+split:.2f} eV (锁定 0.667× 面积比)\n"
        f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n\n"
        f"==== 价态相对占比 ====\n"
        f"• Mo⁵⁺ 相对占比: {pct_mo5:.1f} %\n"
        f"• Mo⁶⁺ 相对占比: {pct_mo6:.1f} %\n"
    )
    export_headers = [
        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
        "Mo5+_3d5_2", "Mo5+_3d3_2", "Mo6+_3d5_2", "Mo6+_3d3_2"
    ]
    export_columns = [x, y_raw, bg, y_total, y_mo5_52 + bg, y_mo5_32 + bg, y_mo6_52 + bg, y_mo6_32 + bg]
    return y_total, peaks_plot, labels_info, report, export_headers, export_columns

def mo3d_triple_model(x, mo4_pos, mo4_h, mo5_pos, mo5_h, mo6_pos, mo6_h, split, fwhm_mo4, fwhm_mo5, fwhm_mo6):
    y_mo4_52 = pseudo_voigt(x, mo4_pos, mo4_h, fwhm_mo4)
    y_mo4_32 = pseudo_voigt(x, mo4_pos + split, mo4_h * 0.6667, fwhm_mo4)
    y_mo5_52 = pseudo_voigt(x, mo5_pos, mo5_h, fwhm_mo5)
    y_mo5_32 = pseudo_voigt(x, mo5_pos + split, mo5_h * 0.6667, fwhm_mo5)
    y_mo6_52 = pseudo_voigt(x, mo6_pos, mo6_h, fwhm_mo6)
    y_mo6_32 = pseudo_voigt(x, mo6_pos + split, mo6_h * 0.6667, fwhm_mo6)
    return y_mo4_52 + y_mo4_32 + y_mo5_52 + y_mo5_32 + y_mo6_52 + y_mo6_32

def mo3d_triple_postprocess(x, y_raw, bg, popt):
    mo4_pos, mo4_h, mo5_pos, mo5_h, mo6_pos, mo6_h, split, fwhm_mo4, fwhm_mo5, fwhm_mo6 = popt
    y_mo4_52 = pseudo_voigt(x, mo4_pos, mo4_h, fwhm_mo4)
    y_mo4_32 = pseudo_voigt(x, mo4_pos + split, mo4_h * 0.6667, fwhm_mo4)
    y_mo5_52 = pseudo_voigt(x, mo5_pos, mo5_h, fwhm_mo5)
    y_mo5_32 = pseudo_voigt(x, mo5_pos + split, mo5_h * 0.6667, fwhm_mo5)
    y_mo6_52 = pseudo_voigt(x, mo6_pos, mo6_h, fwhm_mo6)
    y_mo6_32 = pseudo_voigt(x, mo6_pos + split, mo6_h * 0.6667, fwhm_mo6)
    y_total = y_mo4_52 + y_mo4_32 + y_mo5_52 + y_mo5_32 + y_mo6_52 + y_mo6_32 + bg

    trapz = get_trapz_func()
    area_mo4 = trapz(y_mo4_52, x)
    area_mo5 = trapz(y_mo5_52, x)
    area_mo6 = trapz(y_mo6_52, x)
    tot = area_mo4 + area_mo5 + area_mo6
    pct_mo4 = (area_mo4 / tot) * 100.0
    pct_mo5 = (area_mo5 / tot) * 100.0
    pct_mo6 = 100.0 - pct_mo4 - pct_mo5

    peaks_plot = [
        (y_mo4_52 + bg, '#059669', '#34d399'), (y_mo4_32 + bg, '#059669', '#6ee7b7'),
        (y_mo5_52 + bg, '#ea580c', '#fb923c'), (y_mo5_32 + bg, '#ea580c', '#fdba74'),
        (y_mo6_52 + bg, '#0284c7', '#38bdf8'), (y_mo6_32 + bg, '#0284c7', '#93c5fd')
    ]
    labels_info = [
        (mo4_pos, np.max(y_mo4_52 + bg), f'{mo4_pos:.2f} $\\mathrm{{(Mo^{{4+}})}}$', '#059669'),
        (mo5_pos, np.max(y_mo5_52 + bg), f'{mo5_pos:.2f} $\\mathrm{{(Mo^{{5+}})}}$', '#ea580c'),
        (mo6_pos, np.max(y_mo6_52 + bg), f'{mo6_pos:.2f} $\\mathrm{{(Mo^{{6+}})}}$', '#0284c7')
    ]
    report = (
        f"===== Mo 3d 拟合结果 (Mo⁴⁺/Mo⁵⁺/Mo⁶⁺ 物理约束版) =====\n\n"
        f"• Mo⁴⁺ 3d5/2: {mo4_pos:.2f} eV (FWHM: {fwhm_mo4:.2f} eV)\n"
        f"• Mo⁵⁺ 3d5/2: {mo5_pos:.2f} eV (FWHM: {fwhm_mo5:.2f} eV)\n"
        f"• Mo⁶⁺ 3d5/2: {mo6_pos:.2f} eV (FWHM: {fwhm_mo6:.2f} eV)\n"
        f"• 自旋轨道裂分能 (Split): {split:.2f} eV\n\n"
        f"==== 价态相对占比 ====\n"
        f"• Mo⁴⁺ 相对占比: {pct_mo4:.1f} %\n"
        f"• Mo⁵⁺ 相对占比: {pct_mo5:.1f} %\n"
        f"• Mo⁶⁺ 相对占比: {pct_mo6:.1f} %\n"
    )
    export_headers = [
        "Binding_Energy_eV", "Raw_Intensity", "Shirley_Background", "Total_Fit",
        "Mo4+_3d5_2", "Mo4+_3d3_2", "Mo5+_3d5_2", "Mo5+_3d3_2", "Mo6+_3d5_2", "Mo6+_3d3_2"
    ]
    export_columns = [
        x, y_raw, bg, y_total, 
        y_mo4_52 + bg, y_mo4_32 + bg, y_mo5_52 + bg, y_mo5_32 + bg, y_mo6_52 + bg, y_mo6_32 + bg
    ]
    return y_total, peaks_plot, labels_info, report, export_headers, export_columns

CONFIG = {
    "Mo 3d (单一价态: Mo⁶⁺ 单相 2 峰)": {
        "range_default": (226.0, 240.0),
        "model_func": mo3d_single_model,
        "postprocess_func": mo3d_single_postprocess,
        "ui_groups": [
            {
                "title": "3. Mo 3d 单相峰位预设 (eV)",
                "params": [
                    {"id": "mo6_pos", "label": "Mo⁶⁺ 3d5/2 初值:", "val": 232.80, "min": 231.5, "max": 234.0, "step": 0.05},
                    {"id": "split", "label": "裂分能 (Split):", "val": 3.14, "min": 3.10, "max": 3.20, "step": 0.01},
                ]
            },
            {
                "title": "4. Mo 3d 半峰宽 (FWHM) 约束",
                "params": [
                    {"id": "fwhm_mo6", "label": "Mo⁶⁺ FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.5, "step": 0.05},
                ]
            }
        ],
        "fit_bounds": lambda max_y, p_dict: (
            [p_dict["mo6_pos"], max_y * 0.90, p_dict["split"], p_dict["fwhm_mo6"]],
            [231.5, 0.0, 3.10, 0.70],
            [234.0, max_y * 1.5, 3.20, 2.50]
        )
    },

    "Mo 3d (混合价态: Mo⁵⁺ / Mo⁶⁺ 双相 4 峰)": {
        "range_default": (226.0, 240.0),
        "model_func": mo3d_dual_model,
        "postprocess_func": mo3d_dual_postprocess,
        "ui_groups": [
            {
                "title": "3. Mo 3d 混合双相峰位预设 (eV)",
                "params": [
                    {"id": "mo5_pos", "label": "Mo⁵⁺ 3d5/2 初值:", "val": 231.50, "min": 230.2, "max": 232.4, "step": 0.05},
                    {"id": "mo6_pos", "label": "Mo⁶⁺ 3d5/2 初值:", "val": 232.85, "min": 232.2, "max": 233.8, "step": 0.05},
                    {"id": "split", "label": "裂分能 (Split):", "val": 3.14, "min": 3.10, "max": 3.20, "step": 0.01},
                ]
            },
            {
                "title": "4. Mo 3d 半峰宽 (FWHM) 约束",
                "params": [
                    {"id": "fwhm_mo5", "label": "Mo⁵⁺ FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.5, "step": 0.05},
                    {"id": "fwhm_mo6", "label": "Mo⁶⁺ FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.5, "step": 0.05},
                ]
            }
        ],
        "fit_bounds": lambda max_y, p_dict: (
            [p_dict["mo5_pos"], max_y * 0.40, p_dict["mo6_pos"], max_y * 0.60, p_dict["split"], p_dict["fwhm_mo5"], p_dict["fwhm_mo6"]],
            [230.2, 0.0, 232.2, 0.0, 3.10, 0.70, 0.70],
            [232.4, max_y * 1.5, 233.8, max_y * 1.5, 3.20, 2.50, 2.50]
        )
    },

    "Mo 3d (全价态体系: Mo⁴⁺ / Mo⁵⁺ / Mo⁶⁺ 6 峰)": {
        "range_default": (225.0, 240.0),
        "model_func": mo3d_triple_model,
        "postprocess_func": mo3d_triple_postprocess,
        "ui_groups": [
            {
                "title": "3. Mo 3d 全价态峰位预设 (eV)",
                "params": [
                    {"id": "mo4_pos", "label": "Mo⁴⁺ 3d5/2 初值:", "val": 229.30, "min": 228.5, "max": 230.5, "step": 0.05},
                    {"id": "mo5_pos", "label": "Mo⁵⁺ 3d5/2 初值:", "val": 231.50, "min": 230.6, "max": 232.4, "step": 0.05},
                    {"id": "mo6_pos", "label": "Mo⁶⁺ 3d5/2 初值:", "val": 232.85, "min": 232.4, "max": 234.0, "step": 0.05},
                    {"id": "split", "label": "裂分能 (Split):", "val": 3.14, "min": 3.10, "max": 3.20, "step": 0.01},
                ]
            },
            {
                "title": "4. Mo 3d 半峰宽 (FWHM) 约束",
                "params": [
                    {"id": "fwhm_mo4", "label": "Mo⁴⁺ FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.5, "step": 0.05},
                    {"id": "fwhm_mo5", "label": "Mo⁵⁺ FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.5, "step": 0.05},
                    {"id": "fwhm_mo6", "label": "Mo⁶⁺ FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.5, "step": 0.05},
                ]
            }
        ],
        "fit_bounds": lambda max_y, p_dict: (
            [p_dict["mo4_pos"], max_y * 0.20, p_dict["mo5_pos"], max_y * 0.35, p_dict["mo6_pos"], max_y * 0.55, 
             p_dict["split"], p_dict["fwhm_mo4"], p_dict["fwhm_mo5"], p_dict["fwhm_mo6"]],
            [228.5, 0.0, 230.6, 0.0, 232.4, 0.0, 3.10, 0.70, 0.70, 0.70],
            [230.5, max_y * 1.5, 232.4, max_y * 1.5, 234.0, max_y * 1.5, 3.20, 2.50, 2.50, 2.50]
        )
    }
}