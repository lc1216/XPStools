"""
xps_database/quantification.py - XPS 元素价态相对含量与定量分析通用计算模块
"""
import numpy as np

def get_clean_valence_name(key, name):
    """提取精简标准的价态/物种名称 (ASCII 格式)"""
    if "Fe2+" in key: return "Fe2+"
    if "Fe3+" in key: return "Fe3+"
    if "V3+" in key: return "V3+"
    if "V4+" in key: return "V4+"
    if "Mo4" in key: return "Mo4+"
    if "Mo5" in key: return "Mo5+"
    if "Mo6" in key: return "Mo6+"
    if "PO4" in key: return "PO4"
    if "P2O7" in key: return "P2O7"
    if "Cs" in key: return "Cs+"
    if "Gd" in key: return "Gd3+"
    if "In3+" in key: return "In3+ (晶格)"
    if "In_OH" in key: return "In-OH (表面态)"
    if "In0" in key: return "In0 (金属态)"
    if "Sb3+" in key: return "Sb3+"
    if "Sb5+" in key: return "Sb5+"
    if "Sb0" in key: return "Sb0 (金属态)"
    if "C_sp2" in key: return "sp2 C=C"
    if "C_sp3" in key: return "sp3 C-C/C-H"
    if "C_O" in key: return "C-O (醚/羟基)"
    if "C_doub_O" in key: return "C=O (羰基)"
    if "O_C_O" in key: return "O-C=O (羧基/酯)"
    if "C_CO3" in key: return "CO3 2- / -CF2-"
    if "Y3+" in key: return "Y3+ (晶格)"
    if "Y_OH" in key: return "Y-OH (表面态)"
    if "Y0" in key: return "Y0 (金属态)"
    if "S_sulfide" in key: return "S2- (硫化物)"
    if "S_CS" in key: return "C-S / S-S (共价硫)"
    if "S_sulfoxide" in key: return "C-SOx-C (亚砜/砜)"
    if "S_sulfate" in key: return "SO4 2- (硫酸盐)"
    if "Si4+" in key: return "Si4+ (SiO2)"
    if "Si0" in key: return "Si0 (金属态)"
    if "Si_C" in key: return "Si-C (碳化物)"
    if "Si_suboxide" in key: return "Six+ (亚氧化物)"
    if "Si_2s" in key: return "Si 2s"
    if "Sc3+" in key: return "Sc3+ (晶格)"
    if "Sc_surface" in key: return "Sc-OH (表面态)"
    if "Sc0" in key: return "Sc0 (金属态)"
    if "N_pyridinic" in key: return "Pyridinic N (吡啶氮)"
    if "N_pyrrolic" in key: return "Pyrrolic N (吡咯氮)"
    if "N_graphitic" in key: return "Graphitic N (石墨氮)"
    if "N_oxide" in key: return "N-Oxide (氧化氮)"
    if "N_nitrate" in key: return "NO3- (硝酸盐)"
    if "N_metal" in key: return "Metal-N (金属氮)"
    if "Nb5+" in key: return "Nb5+ (晶格)"
    if "Nb4+" in key: return "Nb4+ (中间态)"
    if "Nb2+" in key: return "Nb2+ (亚氧化物)"
    if "Nb0" in key: return "Nb0 (金属态)"
    if "Cl_inorganic" in key: return "Cl- (无机氯)"
    if "Cl_organic" in key: return "C-Cl (有机氯)"
    if "Cl_perchlorate" in key: return "ClO4- (高氯酸盐)"
    if "Lu3+" in key: return "Lu3+ (晶格)"
    if "Lu_surface" in key: return "Lu-OH (表面态)"
    if "Lu0" in key: return "Lu0 (金属态)"
    if "B_oxide" in key: return "B2O3 / 硼酸盐"
    if "B_BOC" in key: return "B-O-C (亚氧化态)"
    if "B_BN" in key: return "B-N (氮化硼)"
    if "B_BC" in key: return "B-C (碳化/掺杂)"
    if "B0_metal" in key: return "B0 / 金属硼化物"
    if "O_latt" in key: return "晶格氧 (O_latt)"
    if "O_def" in key: return "缺陷氧 (O_def/OOH)"
    if "O_ads" in key: return "吸附氧 (O_ads/H2O)"
    return name.split("(")[0].strip()

def calculate_valence_ratios(evaluated_components, x_data, trapz_func):
    """通用 XPS 元素价态相对含量占比计算核心函数"""
    element_valence_areas = {}

    for item in evaluated_components:
        sym = item["sym"]
        key = item["key"]
        spec = item["spec"]
        cat = spec.get("category", "")
        subpeaks = item["subpeaks"]
        s_type = item["type"]

        if s_type == "fe3_mult":
            area_comp = abs(trapz_func(subpeaks[0][0] + subpeaks[1][0], x_data))
        else:
            area_comp = abs(trapz_func(subpeaks[0][0], x_data))

        if not cat.endswith("_sat"):
            v_name = get_clean_valence_name(key, spec["name"])
            element_valence_areas.setdefault(sym, {})
            element_valence_areas[sym][v_name] = element_valence_areas[sym].get(v_name, 0.0) + area_comp

    valence_results = {}
    report_lines = ["\n==== 元素价态 / 物种相对含量占比 ===="]

    for sym, v_dict in element_valence_areas.items():
        tot_elem_area = sum(v_dict.values())
        valence_results[sym] = {}
        if tot_elem_area > 1e-6:
            report_lines.append(f"\n【{sym} 相对比例】:")
            for v_name, v_area in v_dict.items():
                pct = (v_area / tot_elem_area) * 100.0
                valence_results[sym][v_name] = pct
                report_lines.append(f"  • {v_name}: {pct:.1f} %")
        else:
            for v_name in v_dict:
                valence_results[sym][v_name] = 0.0

    return valence_results, "\n".join(report_lines)