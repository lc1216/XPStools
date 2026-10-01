"""
xps_database/quantification.py - XPS 元素相对摩尔比与价态相对含量综合定量计算引擎 (防乱码标准版)
"""
import numpy as np

from .rsf import load_rsf_table


# ==============================================================================
# 0. 相对灵敏度因子（真源: xps_database/data/rsf.json，按谱线）
# ==============================================================================
# 这里**不再保留内置兜底表**：早期那份 78 个元素的表已被查证为 Scofield 截面比，
# 且混用了"单分支/双线之和"两种口径（3d 金属 2p 少算约 1.5 倍）。留着它只会让
# "数据文件丢失时"退回一张已知有偏的表 —— 与"不允许静默算错"的原则冲突。
# 文件缺失时 rsf 表为空，定量会显式报"缺 RSF 未计入原子量"，而不是给出看似正常的数。
RSF_TABLE = load_rsf_table()
DEFAULT_RSF = RSF_TABLE.as_element_dict()
RSF_REFERENCE = RSF_TABLE.reference
RSF_SOURCE = RSF_TABLE.source


# ==============================================================================
# 1. 价态与物种名称清洗归并 (全兼容无乱码版)
# ==============================================================================
def get_clean_valence_name(key, name, sym=None):
    """
    根据物种的 key 和 name 提取精简标准的价态分类名称 (卫星峰归并入主价态)

    sym: 所属元素符号 (建议传入)。用于把元素专属的判据限制在本元素内 ——
         早期实现用不分元素的大小写子串匹配 (如 "co3" in key.lower())，
         会把 C_CO3 / O_CO3 / Ca_CO3 (碳酸盐) 整族误判成 Co(III)。
    """
    # 钴 (Co) 体系: 卫星峰在定量上严格归并入对应的主价态。
    # 判据必须锚定在钴自身的 key 上: 只用 "co3" in key 会把 C_CO3 / O_CO3 / Ca_CO3
    # (碳酸盐族) 一并吞掉，故只有"调用方声明了 Co"或"key 以 Co 开头"时才适用。
    if sym == "Co" or (sym is None and key.startswith("Co")):
        co_key = key.lower()
        if "co3" in co_key:
            return "Co(III)"
        if "co2" in co_key or "co_sat" in co_key:
            return "Co(II)"
        if "co0" in co_key:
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
    if "O_C_O" in key: return "O-C=O"          # 必须先于 "C_O": "O_C_O" 含子串 "C_O"
    if "C_O" in key: return "C-O"
    if "C_doub_O" in key: return "C=O"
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
def calculate_valence_ratios(evaluated_components, fit_x, trapz_func, rsf_table=None):
    """
    多元素定量 + 元素内价态分布（**按谱线**分组）。

    为什么按谱线分组:
        RSF 是"每根谱线"的物理量（Cu 2p 与 Cu 3p 差好几倍）。若把同一元素不同谱线的面积
        混在一起除以同一个因子，元素比例会系统性偏，且价态分布的分母也被污染。
    规则:
        - 元素原子量 = Σ_谱线 (该谱线总面积 / 该谱线 RSF)；
        - 价态分布只在**同一谱线组内**计算（单一谱线时与旧行为完全一致）；
        - 谱线缺值时回退元素级因子，并在报告里显式标 ⚠（不静默）。
    """
    table = rsf_table if rsf_table is not None else RSF_TABLE

    # ---- 1. 按 (元素, 谱线) 归集面积 ---------------------------------------
    line_areas = {}          # sym -> {line_label -> {state_name -> area}}
    line_subpeak_areas = {}  # sym -> {line_label -> {display_name -> area}}
    line_order = {}          # sym -> [line_label, ...] 保持出现顺序

    for comp in evaluated_components:
        sym = comp["sym"]
        key = comp["key"]
        spec = comp["spec"]

        comp_area = 0.0
        for sub_y, _, _, _, _ in comp["subpeaks"]:
            comp_area += float(abs(trapz_func(sub_y, fit_x)))

        state_name = get_clean_valence_name(key, spec.get("name", key), sym)
        display_name = spec.get("name", key)
        line_label = spec.get("line") or ""

        sym_lines = line_areas.setdefault(sym, {})
        if line_label not in sym_lines:
            sym_lines[line_label] = {}
            line_subpeak_areas.setdefault(sym, {})[line_label] = {}
            line_order.setdefault(sym, []).append(line_label)

        sym_lines[line_label][state_name] = sym_lines[line_label].get(state_name, 0.0) + comp_area
        sub_map = line_subpeak_areas[sym][line_label]
        sub_map[display_name] = sub_map.get(display_name, 0.0) + comp_area

    # ---- 2. 元素原子量（逐谱线用各自的 RSF） ------------------------------
    elem_atomic_amounts = {}
    elem_total_raw_areas = {}
    elem_line_rsf = {}       # sym -> {line_label -> (rsf, note)}

    for sym, per_line in line_areas.items():
        total = 0.0
        amount = 0.0
        notes = {}
        for line_label, states in per_line.items():
            line_sum = sum(states.values())
            total += line_sum
            rsf_value, note = table.factor(sym, line_label or None)
            notes[line_label] = (rsf_value, note)
            if rsf_value is None:
                # 缺 RSF: 不能用 1.0 静默兜底（会让比例悄悄出错），记 0 并在报告里标出
                notes[line_label] = (None, "缺 RSF（该元素未计入原子量）")
                continue
            amount += line_sum / max(rsf_value, 1e-6)
        elem_total_raw_areas[sym] = total
        elem_atomic_amounts[sym] = amount
        elem_line_rsf[sym] = notes

    total_atomic_amount = sum(elem_atomic_amounts.values())
    total_raw_area = sum(elem_total_raw_areas.values())

    # ---- 3. 报告 -----------------------------------------------------------
    report_lines = []
    valence_results = {}

    if len(line_areas) >= 2:
        report_lines.append("\n==== 多元素相对原子比例与化学计量比 (Inter-Element Quantification) ====")
        report_lines.append("【各元素原子浓度百分比 (RSF-Corrected Atomic %)】:")

        elem_names_list = list(line_areas.keys())
        first_elem = elem_names_list[0]
        base_atomic_amount = elem_atomic_amounts[first_elem]
        molar_ratio_parts = []

        for sym in elem_names_list:
            at_pct = (elem_atomic_amounts[sym] / max(total_atomic_amount, 1e-12)) * 100.0
            area_pct = (elem_total_raw_areas[sym] / max(total_raw_area, 1e-12)) * 100.0
            ratio_to_base = elem_atomic_amounts[sym] / max(base_atomic_amount, 1e-12)
            molar_ratio_parts.append(f"{sym} ({ratio_to_base:.2f})")

            report_lines.append(f"  • {sym:<3}: 原子占比 (At.%) = {at_pct:>5.2f} % "
                                f"| 面积占比 = {area_pct:>5.2f} %")
            for line_label in line_order[sym]:
                rsf_value, note = elem_line_rsf[sym][line_label]
                shown = "—" if rsf_value is None else f"{rsf_value:.3f}"
                name = f"{sym} {line_label}" if line_label else sym
                report_lines.append(f"      - {name:<10} 面积 = {sum(line_areas[sym][line_label].values()):>10.1f}"
                                    f" | RSF = {shown} ({note})")

        report_lines.append(f"\n【元素相对摩尔比 (Normalized to {first_elem})】: "
                            + " : ".join(molar_ratio_parts))
        report_lines.append(f"【RSF 基准】: {table.reference or '未声明'}"
                            + (f" | 来源: {table.source}" if table.source else ""))
        report_lines.append("-" * 72)

    report_lines.append("\n==== 元素内部价态 / 物种相对含量占比 (Intra-Element Valence Distribution) ====")

    for sym, per_line in line_areas.items():
        elem_total = sum(sum(states.values()) for states in per_line.values())
        merged_states = {}
        for states in per_line.values():
            for state_name, area in states.items():
                merged_states[state_name] = merged_states.get(state_name, 0.0) + area

        valence_results[sym] = {
            "states": {},
            "total_area": elem_total,
            "atomic_amount": elem_atomic_amounts[sym],
            "lines": {},
        }

        multi_line = len([lbl for lbl in per_line]) > 1
        for line_label in line_order[sym]:
            states = per_line[line_label]
            line_total = sum(states.values())
            rsf_value, note = elem_line_rsf[sym][line_label]
            entry = {
                "area": line_total,
                "rsf": rsf_value,
                "rsf_note": note,
                "states": {},
            }
            for state_name, area in states.items():
                pct = (area / line_total) * 100.0 if line_total > 1e-9 else 0.0
                entry["states"][state_name] = {"area": area, "pct": pct}
            valence_results[sym]["lines"][line_label] = entry

        for state_name, area in merged_states.items():
            pct = (area / elem_total) * 100.0 if elem_total > 1e-9 else 0.0
            valence_results[sym]["states"][state_name] = {"area": area, "pct": pct}

        report_lines.append(f"\n【{sym} 综合化合价态相对比例 (含专属卫星峰归并)】:")

        for line_label in line_order[sym]:
            entry = valence_results[sym]["lines"][line_label]
            title = f"{sym} {line_label} 谱线" if multi_line and line_label else (
                f"{sym} {line_label}" if line_label else sym)
            if not multi_line:
                continue                     # 单谱线不重复打印标题，保持旧报告观感
            report_lines.append(f"  --- [{title}] (面积 {entry['area']:.1f}, "
                                f"RSF {entry['rsf'] if entry['rsf'] is not None else '—'} "
                                f"{entry['rsf_note']}) ---")
            for state_name, st in entry["states"].items():
                report_lines.append(f"  • {state_name}: {st['pct']:.1f} %")

        if not multi_line:
            for line_label in line_order[sym]:
                for state_name, st in valence_results[sym]["lines"][line_label]["states"].items():
                    report_lines.append(f"  • {state_name}: {st['pct']:.1f} %")

        report_lines.append(f"  --- [{sym} 独立子相及卫星伴峰细分贡献] ---")
        for line_label in line_order[sym]:
            for sub_name, s_area in line_subpeak_areas[sym][line_label].items():
                sub_pct = (s_area / elem_total) * 100.0 if elem_total > 1e-9 else 0.0
                report_lines.append(f"    - {sub_name}: {sub_pct:.1f} % (面积: {s_area:.1f})")

    return valence_results, "\n".join(report_lines)