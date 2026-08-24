"""
xps_database.py - XPS 元素物理规范、背景算法、数学模型与参数数据库
包含:
1. Fe 2p: 推荐 8 峰工程约束模型 (解决 713 eV 多重态下凹) & 常规 6 峰模型
2. P 2p: 单相 2 峰 & 双相 4 峰
3. V 2p & O 1s: V3+ 单相联合解叠 & V3+/V4+ 双相联合解叠
4. Mo 3d: 单相 2 峰 / 双相 4 峰 / 全价态 6 峰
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
    """多重循环迭代 Shirley 背景扣除算法"""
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

def get_trapz_func():
    return getattr(np, 'trapezoid', getattr(np, 'trapz', None))

# ==============================================================================
# 1. Fe 2p 推荐 8 峰工程约束模型 (解决 713 eV 多重态下凹)
# ==============================================================================
def fe2p_8peak_model(x, fe2_pos, fe2_h, fe3_pos, fe3_h, fe3_mult_shift, fe3_mult_ratio,
                     sat1_pos, sat1_h, split, fwhm_fe2, fwhm_fe3, fwhm_sat1, fwhm_sat2,
                     ratio_12, fwhm_12_factor, sat2_h_ratio):
    fwhm_fe2_12 = fwhm_fe2 * fwhm_12_factor
    fwhm_fe3_12 = fwhm_fe3 * fwhm_12_factor

    # 2p3/2 主峰、713 eV 多重态伴峰、卫星峰
    y_fe2_32 = pseudo_voigt(x, fe2_pos, fe2_h, fwhm_fe2)
    y_fe3_32 = pseudo_voigt(x, fe3_pos, fe3_h, fwhm_fe3)
    y_fe3_mult_32 = pseudo_voigt(x, fe3_pos + fe3_mult_shift, fe3_h * fe3_mult_ratio, fwhm_fe3 * 1.05)
    y_sat1 = pseudo_voigt(x, sat1_pos, sat1_h, fwhm_sat1)

    # 2p1/2 各对应伴峰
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
    area_fe3 = trapz(y_fe3_32 + y_fe3_mult_32, x)  # Fe3+ 总面积包含主峰与 713 eV 多重态伴峰
    pct_fe2 = (area_fe2 / (area_fe2 + area_fe3)) * 100.0
    pct_fe3 = 100.0 - pct_fe2

    peaks_plot = [
        (y_fe2_32 + bg, '#0284c7', '#38bdf8'),       # Fe2+ 2p3/2
        (y_fe3_32 + bg, '#ea580c', '#fb923c'),       # Fe3+ 2p3/2 Main
        (y_fe3_mult_32 + bg, '#c2410c', '#fdba74'),  # Fe3+ 2p3/2 Mult (~713 eV)
        (y_sat1 + bg,   '#059669', '#34d399'),       # Sat1
        (y_fe2_12 + bg, '#0284c7', '#38bdf8'),       # Fe2+ 2p1/2
        (y_fe3_12 + bg, '#ea580c', '#fb923c'),       # Fe3+ 2p1/2 Main
        (y_fe3_mult_12 + bg, '#c2410c', '#fdba74'),  # Fe3+ 2p1/2 Mult
        (y_sat2 + bg,   '#059669', '#34d399')        # Sat2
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
        f"• Fe³⁺ 713 eV 多重态伴峰: {fe3_pos+fe3_mult_shift:.2f} eV (位移: +{fe3_mult_shift:.2f} eV, 面积比: {fe3_mult_ratio:.2f})\n"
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

# ==============================================================================
# 2. Fe 2p 常规 6 峰模型 (保留)
# ==============================================================================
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

# ==============================================================================
# 3. P 2p 模型与后处理函数
# ==============================================================================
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

# ==============================================================================
# 4. V 2p & O 1s 联合解叠模型与后处理函数
# ==============================================================================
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

# ==============================================================================
# 5. Mo 3d 模型与后处理函数
# ==============================================================================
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


# ==============================================================================
# 6. 全局元素规范数据库注册表 (ELEMENT_DATABASE)
# ==============================================================================
ELEMENT_DATABASE = {
    # ------------------ Fe 2p 推荐 8 峰工程模型 ------------------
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

    # ------------------ Fe 2p 常规 6 峰模型 ------------------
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
    },

    # ------------------ P 2p 系列 ------------------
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
    },

    # ------------------ V 2p & O 1s 联合解叠系列 ------------------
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
    },

    # ------------------ Mo 3d 系列 ------------------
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