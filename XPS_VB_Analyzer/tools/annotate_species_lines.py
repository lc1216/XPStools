# -*- coding: utf-8 -*-
"""给每个物种补 `line` 字段（谱线标注），供按谱线 RSF 定量使用。

规则：用下面的标准芯能级能量表，取与该物种峰位初值最接近、且落在容差内的那条谱线。
- 容差内匹配不到 → 视为"未解析"并报出来（不硬塞）；
- 有意变更后重跑本脚本；docs/elements.md 会显示标注结果供复核。

用法:
    python tools/annotate_species_lines.py [--dry-run]
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from xps_database import ALL_ELEMENT_MODULES  # noqa: E402

ELEMENTS_DIR = os.path.join(ROOT, "xps_database", "data", "elements")
NEAR_TOLERANCE_EV = 30.0    # 化学位移 + 卫星伴峰可达 20 eV 以上，故窗口放宽
RANGE_PAD_EV = 6.0

# 标准芯能级结合能 (eV, Al Kα)；自旋轨道双峰取低结合能分支 (2p3/2, 3d5/2, 4f7/2 …)
LINE_ENERGIES = {
    "Li": {"1s": 54.7}, "Be": {"1s": 111.5}, "B": {"1s": 188.5}, "C": {"1s": 284.8},
    "N": {"1s": 399.5}, "O": {"1s": 530.0}, "F": {"1s": 686.0}, "Na": {"1s": 1071.5},
    "Mg": {"2p": 49.6, "1s": 1303.0},
    "Al": {"2p": 72.9, "2s": 117.8}, "Si": {"2p": 99.4, "2s": 153.5},
    "P": {"2p": 129.9, "2s": 190.0}, "S": {"2p": 164.0, "2s": 232.0},
    "Cl": {"2p": 198.0, "2s": 270.0}, "Ar": {"2p": 241.0}, "K": {"2p": 293.0},
    "Ca": {"2p": 347.0, "2s": 441.0},
    "Sc": {"2p": 398.5}, "Ti": {"2p": 453.8}, "V": {"2p": 512.2}, "Cr": {"2p": 574.3},
    "Mn": {"2p": 638.7}, "Fe": {"2p": 706.8}, "Co": {"2p": 778.3}, "Ni": {"2p": 852.6},
    "Cu": {"2p": 932.6, "3p": 75.0, "3s": 122.0}, "Zn": {"2p": 1022.0},
    "Ga": {"2p": 1116.5}, "Ge": {"2p": 1217.4},
    "As": {"3d": 41.5, "3p": 141.0}, "Se": {"3d": 55.5, "3p": 161.0},
    "Br": {"3d": 69.7, "3p": 182.0}, "Rb": {"3d": 111.5, "3p": 238.0},
    "Sr": {"3d": 133.5, "3p": 269.0}, "Y": {"3d": 156.0, "3p": 300.0},
    "Zr": {"3d": 178.9, "3p": 330.0}, "Nb": {"3d": 202.3, "3p": 360.0},
    "Mo": {"3d": 228.0, "3p": 395.0}, "Ru": {"3d": 280.0, "3p": 462.0},
    "Rh": {"3d": 307.0, "3p": 496.0}, "Pd": {"3d": 335.1, "3p": 532.0},
    "Ag": {"3d": 368.2, "3p": 573.0}, "Cd": {"3d": 405.0, "3p": 618.0},
    "In": {"3d": 443.8, "3p": 665.0, "4d": 16.9}, "Sn": {"3d": 484.9, "4d": 24.0},
    "Sb": {"3d": 528.2, "4d": 33.0}, "Te": {"3d": 572.9, "4d": 40.5},
    "I": {"3d": 619.3, "4d": 50.0}, "Cs": {"3d": 726.0, "4d": 77.0},
    "Ba": {"3d": 779.0, "4d": 90.0},
    "La": {"3d": 835.6, "4d": 103.5}, "Ce": {"3d": 883.0, "4d": 109.0},
    "Pr": {"3d": 933.0, "4d": 115.5}, "Nd": {"3d": 981.0, "4d": 122.0},
    "Sm": {"3d": 1082.0, "4d": 134.5}, "Eu": {"3d": 1126.0, "4d": 140.0},
    "Gd": {"3d": 1187.0, "4d": 142.5}, "Tb": {"3d": 1241.0, "4d": 146.0},
    "Dy": {"3d": 1295.0, "4d": 152.5}, "Ho": {"3d": 1350.0, "4d": 160.0},
    "Er": {"3d": 1405.0, "4d": 168.5}, "Tm": {"3d": 1460.0, "4d": 176.0},
    "Yb": {"3d": 1521.0, "4d": 183.0}, "Lu": {"3d": 1610.0, "4d": 192.0},
    "Hf": {"4f": 14.5, "4d": 211.5}, "Ta": {"4f": 21.8, "4d": 226.5},
    "W": {"4f": 31.4, "4d": 243.5}, "Re": {"4f": 40.5, "4d": 260.5},
    "Os": {"4f": 50.7, "4d": 277.0}, "Ir": {"4f": 60.8, "4d": 296.0},
    "Pt": {"4f": 71.2, "4d": 315.0}, "Au": {"4f": 84.0, "4d": 335.0},
    "Hg": {"4f": 99.9, "4d": 360.0}, "Tl": {"4f": 118.0, "4d": 378.0},
    "Pb": {"4f": 137.0, "4d": 400.0}, "Bi": {"4f": 159.0, "4d": 440.0},
    "Th": {"4f": 333.0, "4d": 333.5}, "U": {"4f": 377.0, "4d": 388.0},
}


def _pos_of(spec):
    for p in spec.get("params", []):
        if p.get("id") == "pos":
            return float(p["val"])
    return None


def _module_lines(sym, default_range):
    """该元素模块可能涉及的谱线：结合能落在模块区间附近（含容差）的那些。"""
    table = LINE_ENERGIES.get(sym)
    if not table:
        return []
    lo, hi = float(default_range[0]) - RANGE_PAD_EV, float(default_range[1]) + RANGE_PAD_EV
    inside = [line for line, be in table.items() if lo <= be <= hi]
    if inside:
        return inside
    # 区间内一条都不落（例如 Th 的能量与任何标准线都不符）→ 返回空，交给报错
    return []


def _assign_lines(sym, species, default_range):
    """
    返回 {species_key: line or None} 与 {species_key: 原因}。

    规则:
        1. 模块区间内只有一条谱线 → 全部归它（天然覆盖化学位移与卫星峰）；
        2. 模块区间含多条谱线（Ce/Gd/Sn/Sb/P/Si/I/In 这类跨能区元素）→ 取峰位最接近者；
        3. 卫星峰继承父峰谱线（谱线是"测了哪根芯能级"，卫星属于同一根）。
    """
    table = LINE_ENERGIES.get(sym, {})
    module_lines = _module_lines(sym, default_range)
    assigned, reasons = {}, {}

    if not table:
        for key in species:
            assigned[key] = None
            reasons[key] = f"{sym} 未在谱线能量表中登记"
        return assigned, reasons

    for key, spec in species.items():
        pos = _pos_of(spec)
        if pos is None:
            assigned[key] = None
            reasons[key] = "该物种没有 pos 参数"
            continue
        # 候选 = 模块区间内的谱线 ∪ 与该物种峰位相近的谱线
        # （后者处理同一模块跨能区的情况，如 Ce 模块同时含 4d 与 3d 物种）
        candidates = set(module_lines)
        candidates |= {ln for ln, be in table.items() if abs(be - pos) <= NEAR_TOLERANCE_EV}
        if not candidates:
            nearest = min(table.items(), key=lambda kv: abs(kv[1] - pos))
            assigned[key] = None
            reasons[key] = (f"峰位 {pos:.1f} eV 与任何已知 {sym} 芯能级都相差超过 "
                            f"{NEAR_TOLERANCE_EV:.0f} eV（最近: {nearest[0]} {nearest[1]:.1f} eV）")
            continue
        ranked = sorted(candidates, key=lambda ln: abs(table[ln] - pos))
        assigned[key] = ranked[0]

    # 卫星峰继承父峰谱线
    for key, spec in species.items():
        parent = spec.get("parent_key")
        if parent and assigned.get(parent):
            assigned[key] = assigned[parent]
            reasons.pop(key, None)
    return assigned, reasons


def main():
    dry = "--dry-run" in sys.argv
    unresolved = []
    changed = 0
    for sym in sorted(ALL_ELEMENT_MODULES):
        path = os.path.join(ELEMENTS_DIR, f"{sym}.json")
        with open(path, encoding="utf-8") as fh:
            payload = json.load(fh)

        assigned, reasons = _assign_lines(sym, payload["species"], payload["default_range"])
        touched = False
        for key, spec in payload["species"].items():
            line = assigned.get(key)
            if line is None:
                unresolved.append((sym, key, reasons.get(key, "未解析")))
                continue
            if spec.get("line") != line:
                # 重建时跳过旧的 line，否则末尾会被旧值覆盖（曾因此静默不生效）
                new_spec = {}
                for field, value in spec.items():
                    if field == "line":
                        continue
                    new_spec[field] = value
                    if field == "type":
                        new_spec["line"] = line
                if "line" not in new_spec:
                    new_spec["line"] = line
                payload["species"][key] = new_spec
                touched = True
                changed += 1

        if touched and not dry:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")

    total = sum(len(m.SPECIES_DEFINITIONS) for m in ALL_ELEMENT_MODULES.values())
    print(f"{'[dry-run] ' if dry else ''}标注 {changed} 个物种（共 {total}）")
    if unresolved:
        print(f"未能解析 {len(unresolved)} 个（需人工确认）:")
        for sym, key, why in unresolved[:40]:
            print(f"  - {sym}/{key}: {why}")
    return 0 if not unresolved else 1


if __name__ == "__main__":
    sys.exit(main())
