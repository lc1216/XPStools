"""
xps_database/quantification.py - XPS 元素相对摩尔比与价态相对含量综合定量计算引擎
1. 元素间原子摩尔比与 Atomic% 定量分析 (基于 Al Ka Scofield RSF 灵敏度因子校正)
2. 元素内部各价态/物种相对占比分析
"""
import numpy as np


# ==============================================================================
# 0. 标准 XPS 相对灵敏度因子库 (RSF / Scofield Factors, 以 C 1s = 1.00 为基准, Al Ka)
# ==============================================================================
DEFAULT_RSF = {
    "C": 1.000,      # C 1s
    "O": 2.930,      # O 1s
    "N": 1.800,      # N 1s
    "B": 0.486,      # B 1s
    "P": 1.190,      # P 2p (若使用 P 2s 则约为 1.48)
    "S": 1.680,      # S 2p
    "Cl": 2.290,     # Cl 2p
    "Si": 0.817,     # Si 2p
    "Sc": 7.500,     # Sc 2p
    "V": 6.370,      # V 2p
    "Mn": 9.170,     # Mn 2p
    "Fe": 10.820,    # Fe 2p
    "Ni": 14.610,    # Ni 2p
    "Mo": 9.500,     # Mo 3d
    "Y": 5.740,      # Y 3d
    "Nb": 8.210,     # Nb 3d
    "In": 13.600,    # In 3d
    "Sn": 15.800,    # Sn 3d
    "Sb": 18.000,    # Sb 3d
    "Cs": 23.000,    # Cs 3d
    "Gd": 28.000,    # Gd 3d (Gd 4d 约为 6.10)
    "Lu": 6.800,     # Lu 4d
    "Bi": 9.130,     # Bi 4f (Al Ka 标准 Scofield 因子)
    "Ce": 24.400,     # Ce 3d (Scofield RSF, Al Ka)
    "Cu": 15.860,    # Cu 2p
    "Au": 17.100,    # Au 4f
    "Ca": 5.130,      # Ca 2p
}


# ==============================================================================
# 1. 价态与物种名称清洗归并
# ==============================================================================
def get_clean_valence_name(key, name):
    """
    根据物种的 key 和 name 提取精简标准的价态/物种分类名称 (用于定量合并)
    """
    # 铁体系
    if "Fe2+" in key: return "Fe2+"
    if "Fe3+" in key: return "Fe3+"
    if "Fe0" in key: return "Fe0"

    # 钙体系
    if "Ca_CO3" in key: return "CaCO3 (碳酸钙)"
    if "Ca_oxide" in key: return "CaO / Ca-OH"
    if "Ca_halide" in key: return "CaF2 / Ca-卤化物"
    if "Ca0" in key: return "Ca0 (金属态)"

    # 镍体系
    if "Ni2+" in key: return "Ni2+"
    if "Ni3+" in key: return "Ni3+"
    if "Ni0" in key: return "Ni0"

    # 锡体系 (标准 Sn 3d)
    if "Sn4+" in key: return "Sn4+"
    if "Sn2+" in key: return "Sn2+"
    if "Sn0" in key: return "Sn0"

    # 铋体系 (新增 Bi 4f 各价态分类)
    if "Bi3+" in key: return "Bi3+"
    if "Bi_suboxide" in key: return "Bi(3-x)+ (亚氧化态)"
    if "Bi0" in key: return "Bi0"

    # 锰体系
    if "Mn2+" in key: return "Mn2+"
    if "Mn3+" in key: return "Mn3+"
    if "Mn4+" in key: return "Mn4+"
    if "Mn0" in key: return "Mn0"

    # 钒体系
    if "V3+" in key: return "V3+"
    if "V4+" in key: return "V4+"
    if "V5+" in key: return "V5+"

    # 钼体系
    if "Mo4" in key: return "Mo4+"
    if "Mo5" in key: return "Mo5+"
    if "Mo6" in key: return "Mo6+"

    # 金体系
    if "Au0" in key: return "Au0 (金属态)"
    if "Au1" in key: return "Au+ (一价态)"
    if "Au3" in key: return "Au3+ (三价态)"

    # 铜体系
    if "Cu2+" in key: return "Cu2+ (CuO / 氧化态)"
    if "Cu1_0" in key: return "Cu+ / Cu0 (低价/金属态)"

    # 铈体系 (按多重态合并为宏观化学价态)
    if "Ce4+" in key: return "Ce4+ (CeO2 晶格态)"
    if "Ce3+" in key: return "Ce3+ (氧缺陷/还原态)"

    # 磷体系
    if "PO4" in key: return "PO4 3- (正磷酸根)"
    if "P2O7" in key: return "P2O7 4- (焦磷酸根)"
    if "P_2s" in key: return "P 2s"

    # 氧体系
    if "O_latt" in key: return "晶格氧 (O_latt)"
    if "O_def" in key: return "缺陷氧 (O_def/OOH)"
    if "O_ads" in key: return "吸附氧 (O_ads/H2O)"

    # 碳体系
    if "C_sp2" in key: return "sp2 C=C"
    if "C_sp3" in key: return "sp3 C-C/C-H"
    if "C_O" in key: return "C-O (醚/羟基)"
    if "C_doub_O" in key: return "C=O (羰基)"
    if "O_C_O" in key: return "O-C=O (羧基/酯)"
    if "C_CO3" in key: return "CO3 2- / -CF2-"
    if "C_sat" in key or "pi" in key: return "π-π* 卫星峰"

    # 硼体系
    if "B_oxide" in key: return "B2O3 / 硼酸盐"
    if "B_BOC" in key: return "B-O-C (亚氧化态)"
    if "B_BN" in key: return "B-N (氮化硼)"
    if "B_BC" in key: return "B-C (碳化/掺杂)"
    if "B0_metal" in key: return "B0 / 金属硼化物"

    # 镥体系
    if "Lu3+" in key: return "Lu3+ (晶格)"
    if "Lu_surface" in key: return "Lu-OH (表面态)"
    if "Lu0" in key: return "Lu0 (金属态)"

    # 氯体系
    if "Cl_inorganic" in key: return "Cl- (无机氯)"
    if "Cl_organic" in key: return "C-Cl (有机氯)"
    if "Cl_perchlorate" in key: return "ClO4- (高氯酸盐)"

    # 铌体系
    if "Nb5+" in key: return "Nb5+ (晶格)"
    if "Nb4+" in key: return "Nb4+ (中间态)"
    if "Nb2+" in key: return "Nb2+ (亚氧化物)"
    if "Nb0" in key: return "Nb0 (金属态)"

    # 氮体系
    if "N_pyridinic" in key: return "Pyridinic N (吡啶氮)"
    if "N_pyrrolic" in key: return "Pyrrolic N (吡咯氮)"
    if "N_graphitic" in key: return "Graphitic N (石墨氮)"
    if "N_oxide" in key: return "N-Oxide (氧化氮)"
    if "N_nitrate" in key: return "NO3- (硝酸盐)"
    if "N_metal" in key: return "Metal-N (金属氮)"

    # 硫体系
    if "S_sulfide" in key: return "S2- (硫化物)"
    if "S_CS" in key: return "C-S / S-S (共价硫)"
    if "S_sulfoxide" in key: return "C-SOx-C (亚砜/砜)"
    if "S_sulfate" in key: return "SO4 2- (硫酸盐)"

    # 硅体系
    if "Si4+" in key: return "Si4+ (SiO2)"
    if "Si0" in key: return "Si0 (金属态)"
    if "Si_C" in key: return "Si-C (碳化物)"
    if "Si_suboxide" in key: return "Six+ (亚氧化物)"
    if "Si_2s" in key: return "Si 2s"

    # 钪体系
    if "Sc3+" in key: return "Sc3+ (晶格)"
    if "Sc_surface" in key: return "Sc-OH (表面态)"
    if "Sc0" in key: return "Sc0 (金属态)"

    # 钇体系
    if "Y3+" in key: return "Y3+ (晶格)"
    if "Y_OH" in key: return "Y-OH (表面态)"
    if "Y0" in key: return "Y0 (金属态)"

    # 铟体系
    if "In3+" in key: return "In3+ (晶格)"
    if "In_OH" in key: return "In-OH (表面态)"
    if "In0" in key: return "In0 (金属态)"

    # 锑体系
    if "Sb3+" in key: return "Sb3+"
    if "Sb5+" in key: return "Sb5+"
    if "Sb0" in key: return "Sb0 (金属态)"

    # 铯 / 钆 体系
    if "Cs" in key: return "Cs+"
    if "Gd" in key: return "Gd3+"

    # 默认回退：截取括号前的名称
    return name.split("(")[0].strip()


# ==============================================================================
# 2. 多元素原子摩尔比与各价态相对含量综合计算
# ==============================================================================
def calculate_valence_ratios(evaluated_components, fit_x, trapz_func):
    """
    综合定量计算函数：
    1. 计算多元素之间的相对原子摩尔比 (Atomic Ratio & At.%)
    2. 计算各元素内部价态/物种的相对百分比
    """
    element_areas = {}

    for comp in evaluated_components:
        sym = comp["sym"]
        key = comp["key"]
        spec = comp["spec"]
        subpeaks = comp["subpeaks"]

        comp_area = 0.0
        for sub_y, _, _, _, _ in subpeaks:
            area = float(abs(trapz_func(sub_y, fit_x)))
            comp_area += area

        clean_name = get_clean_valence_name(key, spec.get("name", key))

        if sym not in element_areas:
            element_areas[sym] = {}

        if clean_name not in element_areas[sym]:
            element_areas[sym][clean_name] = 0.0

        element_areas[sym][clean_name] += comp_area

    report_lines = []
    valence_results = {}

    # 模块 A: 跨元素相对原子比例与摩尔比计算
    elem_total_raw_areas = {}
    elem_atomic_amounts = {}

    for sym, states in element_areas.items():
        raw_area_sum = sum(states.values())
        elem_total_raw_areas[sym] = raw_area_sum
        rsf = DEFAULT_RSF.get(sym, 1.000)
        elem_atomic_amounts[sym] = raw_area_sum / max(rsf, 1e-6)

    total_atomic_amount = sum(elem_atomic_amounts.values())
    total_raw_area = sum(elem_total_raw_areas.values())

    if len(element_areas) >= 2:
        report_lines.append("\n==== 多元素相对原子比例与化学计量比 (Inter-Element Quantification) ====")
        report_lines.append("【各元素原子浓度百分比 (RSF-Corrected Atomic %)】:")
        
        elem_names_list = list(element_areas.keys())
        first_elem = elem_names_list[0]
        base_atomic_amount = elem_atomic_amounts[first_elem]

        molar_ratio_parts = []

        for sym in elem_names_list:
            at_pct = (elem_atomic_amounts[sym] / max(total_atomic_amount, 1e-12)) * 100.0
            area_pct = (elem_total_raw_areas[sym] / max(total_raw_area, 1e-12)) * 100.0
            rsf = DEFAULT_RSF.get(sym, 1.000)
            
            ratio_to_base = elem_atomic_amounts[sym] / max(base_atomic_amount, 1e-12)
            molar_ratio_parts.append(f"{sym} ({ratio_to_base:.2f})")

            report_lines.append(
                f"  • {sym:<3}: 原子占比 (At.%) = {at_pct:>5.2f} % | 面积占比 = {area_pct:>5.2f} % (RSF: {rsf:.3f})"
            )

        report_lines.append(f"\n【元素相对摩尔比 (Normalized to {first_elem})】: " + " : ".join(molar_ratio_parts))
        report_lines.append("-" * 72)

    # 模块 B: 各元素内部价态相对含量占比
    report_lines.append("\n==== 元素内部价态 / 物种相对含量占比 (Intra-Element Valence Distribution) ====")

    for sym, states in element_areas.items():
        total_elem_area = sum(states.values())
        valence_results[sym] = {}
        report_lines.append(f"\n【{sym} 价态相对比例】:")

        if total_elem_area <= 1e-9:
            for state_name in states:
                valence_results[sym][state_name] = {"area": 0.0, "pct": 0.0}
                report_lines.append(f"  • {state_name}: 0.0 %")
            continue

        for state_name, area in states.items():
            pct = (area / total_elem_area) * 100.0
            valence_results[sym][state_name] = {"area": area, "pct": pct}
            report_lines.append(f"  • {state_name}: {pct:.1f} %")

    return valence_results, "\n".join(report_lines)