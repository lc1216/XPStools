"""
xps_database/quantification.py - XPS 元素相对摩尔比与价态相对含量综合定量计算引擎 (防乱码标准版)
"""
import numpy as np


# ==============================================================================
# 0. 标准 XPS 相对灵敏度因子库 (RSF / Scofield Factors, 以 C 1s = 1.00 为基准, Al Ka)
# ==============================================================================
DEFAULT_RSF = {
    # 碱金属/碱土金属/主族轻元素与卤素
    "Li": 0.056, "Be": 0.160, "B": 0.486, "C": 1.000, "N": 1.800, "O": 2.930, "F": 4.430,
    "Na": 8.520, "Mg": 0.350, "Al": 0.537, "Si": 0.817, "P": 1.190, "S": 1.680, "Cl": 2.290,
    "Ar": 2.740,      # Ar 2p (离子注入残留/标定)
    "K": 3.970, "Ca": 5.130, "Rb": 4.400, "Sr": 5.370, "Ba": 29.800, "Br": 2.840, "I": 19.100,

    # 3d 过渡金属
    "Sc": 7.500, "Ti": 7.910, "V": 6.370, "Cr": 7.690, "Mn": 9.170, "Fe": 10.820,
    "Co": 12.600, "Ni": 14.610, "Cu": 15.860, "Zn": 18.920,

    # 主族半导体、4d / 5d 重金属与催化贵金属
    "Ga": 10.800, "Ge": 18.200, "As": 1.760, "Se": 2.420, "Y": 5.740, "Zr": 7.040,
    "Nb": 8.210, "Mo": 9.500, "Ru": 12.800, "Rh": 14.200, "Pd": 16.000, "Ag": 18.040,
    "Cd": 19.500, "In": 13.600, "Sn": 15.800, "Sb": 18.000, "Te": 20.000, "Cs": 23.000,
    "Hf": 8.240, "Ta": 8.620, "W": 9.800, "Re": 11.200, "Os": 8.400, "Ir": 13.000,
    "Pt": 15.400, "Au": 17.100, "Hg": 16.200, "Tl": 19.800, "Pb": 22.790, "Bi": 9.130,

    # 镧系稀土全集 (La - Lu)
    "La": 28.500, "Ce": 24.400, "Pr": 26.200, "Nd": 28.100, "Sm": 31.000, "Eu": 33.500,
    "Gd": 28.000, "Tb": 6.100, "Dy": 6.250, "Ho": 6.400, "Er": 6.550, "Tm": 6.700,
    "Yb": 6.750, "Lu": 6.800,

    # 锕系元素
    "Th": 26.800,    # Th 4f
    "U": 33.400,     # U 4f
}


# ==============================================================================
# 1. 价态与物种名称清洗归并 (全兼容无乱码版)
# ==============================================================================
def get_clean_valence_name(key, name):
    """
    根据物种的 key 和 name 提取精简标准的价态分类名称 (卫星峰归并入主价态)
    """
    # 钴 (Co) 体系: 卫星峰在定量上严格归并入对应的主价态
    if "co3" in key.lower():
        return "Co(III)"
    if "co2" in key.lower() or "co_sat" in key.lower():
        return "Co(II)"
    if "co0" in key.lower():
        return "Co(0) (金属态)"

    # 氩体系
    if "Ar_implanted" in key: return "Ar (注入态/刻蚀残留)"
    if "Ar_trapped" in key: return "Ar (孔道捕集态)"

    # Os, Hg, Th, U 体系
    if "Os0" in key: return "Os0"
    if "Os4+" in key: return "Os4+"
    if "Hg0" in key: return "Hg0"
    if "Hg2+" in key: return "Hg2+"
    if "Th4+" in key: return "Th4+"
    if "Th0" in key: return "Th0"
    if "U4+" in key: return "U4+"
    if "U6+" in key: return "U6+"

    # 镧系稀土体系
    if "Pr3+" in key: return "Pr3+"
    if "Pr4+" in key: return "Pr4+"
    if "Nd3+" in key: return "Nd3+"
    if "Nd0" in key: return "Nd0"
    if "Sm3+" in key: return "Sm3+"
    if "Sm2+" in key: return "Sm2+"
    if "Eu3+" in key: return "Eu3+"
    if "Eu2+" in key: return "Eu2+"
    if "Tb3+" in key: return "Tb3+"
    if "Dy3+" in key: return "Dy3+"
    if "Ho3+" in key: return "Ho3+"
    if "Er3+" in key: return "Er3+"
    if "Tm3+" in key: return "Tm3+"
    if "Yb3+" in key: return "Yb3+"
    if "Yb2+" in key: return "Yb2+"
    if "La3+" in key or "La" in key: return "La3+"
    if "Ce4+" in key: return "Ce4+"
    if "Ce3+" in key: return "Ce3+"
    if "Gd" in key: return "Gd3+"
    if "Lu3+" in key: return "Lu3+"

    # 周期表其余元素归并
    if "Be2+" in key: return "Be2+"
    if "Be0" in key: return "Be0"
    if "As3_" in key: return "As3-"
    if "As3+" in key: return "As3+"
    if "Rb" in key: return "Rb+"
    if "Cd2+" in key: return "Cd2+"
    if "Cd0" in key: return "Cd0"
    if "Re0" in key: return "Re0"
    if "Re4+" in key: return "Re4+"
    if "Re7+" in key: return "Re7+"
    if "Tl1+" in key: return "Tl+"
    if "Tl0" in key: return "Tl0"
    if "Sr2+" in key: return "Sr2+"
    if "Sr0" in key: return "Sr0"
    if "Ba2+" in key: return "Ba2+"
    if "Ba0" in key: return "Ba0"
    if "Ga3+" in key: return "Ga3+"
    if "Ga0" in key: return "Ga0"
    if "Se2_" in key: return "Se2-"
    if "Se0" in key: return "Se0"
    if "Se4+" in key: return "Se4+"
    if "Te0" in key: return "Te0"
    if "Te4+" in key: return "Te4+"
    if "Hf4+" in key: return "Hf4+"
    if "Hf0" in key: return "Hf0"
    if "Ir0" in key: return "Ir0"
    if "Ir4+" in key: return "Ir4+"
    if "Rh0" in key: return "Rh0"
    if "Rh3+" in key: return "Rh3+"
    if "Ta5+" in key: return "Ta5+"
    if "Ta0" in key: return "Ta0"
    if "Br_inorganic" in key: return "Br-"
    if "Br_organic" in key: return "C-Br"
    if "I_inorganic" in key: return "I-"
    if "I_iodate" in key: return "IO3-"
    if "Ge4+" in key: return "Ge4+"
    if "Ge0" in key: return "Ge0"
    if "Na" in key: return "Na+" if "salt" in key else "Na0"
    if "Mg2+" in key: return "Mg2+"
    if "Mg0" in key: return "Mg0"
    if "K_ion" in key: return "K+"
    if "Ca_CO3" in key: return "CaCO3"
    if "Ca_oxide" in key: return "CaO"
    if "Ca_halide" in key: return "Ca-卤化物"
    if "Ca0" in key: return "Ca0"
    if "Li_SEI" in key: return "Li2CO3 / Li2O"
    if "Li_fluoride" in key: return "LiF"
    if "Li0" in key: return "Li0"
    if "Ti4+" in key: return "Ti4+"
    if "Ti3+" in key: return "Ti3+"
    if "Ti0" in key: return "Ti0"
    if "Cr3+" in key: return "Cr3+"
    if "Cr6+" in key: return "Cr6+"
    if "Cr0" in key: return "Cr0"
    if "Mn2+" in key: return "Mn2+"
    if "Mn3+" in key: return "Mn3+"
    if "Mn4+" in key: return "Mn4+"
    if "Mn0" in key: return "Mn0"
    if "Fe2+" in key: return "Fe2+"
    if "Fe3+" in key: return "Fe3+"
    if "Fe0" in key: return "Fe0"
    
    if "Ni2+" in key: return "Ni2+"
    if "Ni3+" in key: return "Ni3+"
    if "Ni0" in key: return "Ni0"
    if "Cu2+" in key: return "Cu2+"
    if "Cu1_0" in key: return "Cu+ / Cu0"
    if "Zn2+" in key: return "Zn2+"
    if "Zn0" in key: return "Zn0"
    if "Zr4+" in key: return "Zr4+"
    if "Zr0" in key: return "Zr0"
    if "Ru0" in key: return "Ru0"
    if "Ru4+" in key: return "Ru4+"
    if "Pd0" in key: return "Pd0"
    if "Pd2+" in key: return "Pd2+"
    if "Ag0" in key: return "Ag0"
    if "Ag1" in key: return "Ag+"
    if "W6+" in key: return "W6+"
    if "W4+" in key: return "W4+"
    if "W0" in key: return "W0"
    if "Pt0" in key: return "Pt0"
    if "Pt2+" in key: return "Pt2+"
    if "Pt4+" in key: return "Pt4+"
    if "Au0" in key: return "Au0"
    if "Au1" in key: return "Au+"
    if "Au3" in key: return "Au3+"
    if "Pb2+" in key: return "Pb2+"
    if "Pb0" in key: return "Pb0"
    if "Sn4+" in key: return "Sn4+"
    if "Sn2+" in key: return "Sn2+"
    if "Sn0" in key: return "Sn0"
    if "Bi3+" in key: return "Bi3+"
    if "Bi_suboxide" in key: return "Bi(3-x)+"
    if "Bi0" in key: return "Bi0"
    if "In3+" in key: return "In3+"
    if "In_OH" in key: return "In-OH"
    if "In0" in key: return "In0"
    if "Sb3+" in key: return "Sb3+"
    if "Sb5+" in key: return "Sb5+"
    if "Sb0" in key: return "Sb0"
    if "Mo4" in key: return "Mo4+"
    if "Mo5" in key: return "Mo5+"
    if "Mo6" in key: return "Mo6+"
    if "V3+" in key: return "V3+"
    if "V4+" in key: return "V4+"
    if "V5+" in key: return "V5+"

    if "P_phosphide" in key: return "M-P (金属磷化物)"
    if "P_elemental" in key: return "P0 (单质/黑磷)"
    if "P_covalent_C" in key: return "C-P (共价磷)"
    if "PO4" in key: return "PO4 3- (正磷酸根)"
    if "P2O7" in key: return "P2O7 4- (焦磷酸根)"
    if "P_fluorophosphate" in key: return "P-F / PF6- (氟磷酸盐)"
    if "P_2s" in key: return "P 2s (深能级)"

    if "O_metal_latt" in key: return "金属晶格氧 (M-O)"
    if "O_poly_terminal" in key: return "聚阴离子正磷酸氧 (P-O-M)"
    if "O_poly_bridge" in key: return "聚阴离子焦磷酸桥氧 (P-O-P)"
    if "O_surface_moh" in key: return "表面金属羟基 (M-OH)"
    if "O_CO3" in key: return "碳酸盐氧 (CO3 2-)"
    if "O_organic_C" in key: return "表面碳层氧 (C-O/C=O)"
    if "O_ester" in key: return "羧酸/酯基氧 (O-C=O)"
    if "O_H2O" in key: return "吸附水分子 (H2O_ads)"
    if "O_loss" in key: return "能量损失峰 (Plasmon)"

    if "F_metal" in key: return "LiF / M-F (金属氟)"
    if "F_semi_ionic" in key: return "Semi-ionic C-F (半离子氟)"
    if "F_phosphate" in key: return "LixPOyFz (氟磷酸盐)"
    if "F_organic" in key: return "C-F (PVDF粘结剂)"
    if "F_salt" in key: return "TFSI- / PF6- (电解质盐)"

    if "Al3+" in key: return "Al3+"
    if "Al0" in key: return "Al0"

    if "C_carbide" in key: return "M-C (碳化物)"
    if "C_sp2" in key: return "sp2 C=C"
    if "C_sp3" in key: return "sp3 C-C/H"
    if "C_sp" in key: return "sp C≡C"
    if "C_cyano" in key: return "C≡N (氰基/PBA)"
    if "C_O" in key: return "C-O"
    if "C_doub_O" in key: return "C=O"
    if "O_C_O" in key: return "O-C=O"
    if "C_CO3" in key: return "CO3 2- / -CF2-"
    if "C_CF3" in key: return "-CF3"
    if "C_sat" in key or "pi" in key: return "π-π*"

    if "N_metal" in key: return "Metal-N (金属氮)"
    if "N_cyano_coord" in key: return "M-N≡C (普鲁士蓝配位氰基)"
    if "N_triazine" in key: return "C=N-C (三嗪/亚胺氮)"
    if "N_pyridinic" in key: return "吡啶氮"
    if "N_pyrrolic" in key: return "吡咯氮/胺基/TFSI"
    if "N_graphitic" in key: return "石墨氮/季铵氮"
    if "N_oxide" in key: return "氧化氮 (N-O)"
    if "N_nitrite" in key: return "NO2- (亚硝酸根)"
    if "N_nitrate" in key: return "NO3- (硝酸根)"

    if "S_sulfide" in key: return "S2- (硫化物)"
    if "S_disulfide" in key: return "S2 2- (二硫/多硫末端)"
    if "S_elemental" in key: return "S8 / 桥接硫"
    if "S_CS" in key: return "C-S (共价硫)"
    if "S_sulfoxide" in key: return "SO3 2- / 亚砜"
    if "S_sulfate" in key: return "SO4 2- (硫酸盐)"
    if "S_tfsi" in key: return "TFSI- / FSI- (电解质盐)"

    if "Si4+" in key: return "Si4+"
    if "Si0" in key: return "Si0"
    if "B_oxide" in key: return "B2O3"

    if "Cl_inorganic" in key: return "Cl- (无机氯化物)"
    if "Cl_coord" in key: return "M-Cl (配位/电解质氯)"
    if "Cl_organic" in key: return "C-Cl (有机氯)"
    if "Cl_chlorate" in key: return "ClO3- (氯酸盐)"
    if "Cl_perchlorate" in key: return "ClO4- (高氯酸盐)"

    if "Sc3+" in key: return "Sc3+"
    if "Y3+" in key: return "Y3+"
    if "Cs" in key: return "Cs+"

    return name.split("(")[0].strip()


# ==============================================================================
# 2. 多元素原子摩尔比与各价态相对含量综合计算
# ==============================================================================
def calculate_valence_ratios(evaluated_components, fit_x, trapz_func):
    element_areas = {}
    detailed_subpeak_areas = {}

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
        raw_display_name = spec.get("name", key)

        if sym not in element_areas:
            element_areas[sym] = {}
            detailed_subpeak_areas[sym] = {}

        if clean_name not in element_areas[sym]:
            element_areas[sym][clean_name] = 0.0
        element_areas[sym][clean_name] += comp_area

        if raw_display_name not in detailed_subpeak_areas[sym]:
            detailed_subpeak_areas[sym][raw_display_name] = 0.0
        detailed_subpeak_areas[sym][raw_display_name] += comp_area

    report_lines = []
    valence_results = {}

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

    report_lines.append("\n==== 元素内部价态 / 物种相对含量占比 (Intra-Element Valence Distribution) ====")

    for sym, states in element_areas.items():
        total_elem_area = sum(states.values())
        valence_results[sym] = {}
        report_lines.append(f"\n【{sym} 综合化合价态相对比例 (含专属卫星峰归并)】:")

        if total_elem_area <= 1e-9:
            for state_name in states:
                valence_results[sym][state_name] = {"area": 0.0, "pct": 0.0}
                report_lines.append(f"  • {state_name}: 0.0 %")
            continue

        for state_name, area in states.items():
            pct = (area / total_elem_area) * 100.0
            valence_results[sym][state_name] = {"area": area, "pct": pct}
            report_lines.append(f"  • {state_name}: {pct:.1f} %")

        # 详细子相明细说明
        report_lines.append(f"  --- [{sym} 独立子相及卫星伴峰细分贡献] ---")
        for sub_name, s_area in detailed_subpeak_areas[sym].items():
            sub_pct = (s_area / total_elem_area) * 100.0
            report_lines.append(f"    - {sub_name}: {sub_pct:.1f} % (面积: {s_area:.1f})")

    return valence_results, "\n".join(report_lines)