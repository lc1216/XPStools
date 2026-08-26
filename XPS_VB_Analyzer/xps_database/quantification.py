"""
xps_database/quantification.py - XPS 元素化学态与相对含量定量计算引擎
负责将拟合后的各个原子级子峰、多重态伴峰及卫星峰按物理价态归并，并计算相对摩尔比例。
"""
import numpy as np


def get_clean_valence_name(key, name):
    """
    根据物种的 key 和 name 提取精简标准的价态/物种分类名称 (用于定量合并)
    """
    # 铁体系 (主峰、多重态、卫星峰统一归并)
    if "Fe2+" in key: return "Fe2+"
    if "Fe3+" in key: return "Fe3+"
    if "Fe0" in key: return "Fe0"

    # 锰体系 (主峰、选配多重态伴峰、卫星峰统一归并)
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


def calculate_valence_ratios(evaluated_components, fit_x, trapz_func):
    """
    计算各元素内部价态物种的积分面积与相对百分比
    
    参数:
        evaluated_components: list of dict, 每个元素/物种及其子峰计算结果
        fit_x: np.ndarray, 结合能 X 轴数据
        trapz_func: 数值积分函数 (np.trapezoid 或 np.trapz)
        
    返回:
        valence_results: dict, 按元素分组的各物种绝对面积与占比
        quant_report: str, 格式化后的相对含量定量分析报告文本
    """
    element_areas = {}

    for comp in evaluated_components:
        sym = comp["sym"]
        key = comp["key"]
        spec = comp["spec"]
        subpeaks = comp["subpeaks"]

        # 计算当前物种下所有子峰 (含主峰、伴峰、多重态、双峰) 的净积分面积之和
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

    # 格式化输出报告
    report_lines = ["\n==== 元素价态 / 物种相对含量占比 ===="]
    valence_results = {}

    for sym, states in element_areas.items():
        total_elem_area = sum(states.values())
        valence_results[sym] = {}
        report_lines.append(f"\n【{sym} 相对比例】:")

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