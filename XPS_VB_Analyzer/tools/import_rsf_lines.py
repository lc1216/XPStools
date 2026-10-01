# -*- coding: utf-8 -*-
"""一次性导入: 把文献查证得到的**按谱线** RSF 填进 data/rsf.json。

数据来源: docs/rsf_sources.md + docs/rsf_scofield_full_lines.md
        （Scofield 1973/1976 Al Kα 1487 eV 截面比，对 C 1s = 1.000 归一）

策略（重要）:
    - 只填**数据库实际用到的谱线**（每物种的 line 字段），其余线暂不引入；
    - `*`（元素级回退值）**保留历史数值**，不随谱线值同步 —— 这样"未收录谱线回退"
      这条路径的行为不会静默改变，是否同步由使用者显式决定（--sync-fallback）；
    - 谱线值 = 该谱线各子壳层截面**之和**，与"拟合整个双线后积分总面积"的口径一致；
    - 查不到的值写 null（例如 Auger 线 Scofield 表不含）。

用法:
    python tools/import_rsf_lines.py --from _tmp_rsf/factors.json [--sync-fallback]
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from xps_database import ALL_ELEMENT_MODULES  # noqa: E402

OUT = os.path.join(ROOT, "xps_database", "data", "rsf.json")

SOURCE = ("Scofield 1973/1976 Hartree-Slater 光离子化截面 (Al Kα 1487 eV)，"
          "对 C 1s = 13600 barn 归一；DOI 10.1016/0368-2048(76)80015-1；"
          "整理与逐条出处见 docs/rsf_sources.md")
QUANTITY = ("截面比 (cross-section ratio)，不是含分析器透射函数/IMFP 修正的仪器 RSF；"
            "绝对定量必须在自有谱仪上用标准样品标定 (ISO 18118)")
CONVENTION = ("谱线值 = 该谱线各子壳层截面之和（与“拟合整条双线后积分总面积”的口径一致）；"
              "'*' 为元素级回退值，未随谱线值同步")
NOTE = ("按谱线的 XPS 灵敏度因子。'*' 是元素级回退值（用于未收录该谱线时，报告里会显式标 ⚠）；"
        "谱线级键只在有可靠来源时填值，查不到写 null。")


def main():
    src = "_tmp_rsf/factors.json"
    if "--from" in sys.argv:
        src = sys.argv[sys.argv.index("--from") + 1]
    sync = "--sync-fallback" in sys.argv
    path = src if os.path.isabs(src) else os.path.join(ROOT, src)
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)
    incoming = payload["factors"]
    prov = payload.get("provenance", {})

    current = {}
    if os.path.isfile(OUT):
        with open(OUT, encoding="utf-8") as fh:
            current = json.load(fh).get("factors", {})

    factors = collections.OrderedDict()
    provenance = collections.OrderedDict()
    filled = missing = 0
    changes = []

    for sym in sorted(ALL_ELEMENT_MODULES):
        lines = sorted({s.get("line") for s in ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS.values()
                        if s.get("line")})
        entry = collections.OrderedDict()
        old_star = (current.get(sym) or {}).get("*")
        legacy_star = old_star if old_star is not None else (incoming.get(sym) or {}).get("*")
        entry["*"] = legacy_star

        for line in lines:
            value = (incoming.get(sym) or {}).get(line)
            entry[line] = value
            if value is None:
                missing += 1
                continue
            filled += 1
            key = f"{sym} {line}"
            if key in prov:
                provenance[key] = prov[key]
            if legacy_star is not None and abs(value - legacy_star) > 1e-9:
                changes.append((sym, line, legacy_star, value, value / legacy_star))

        if sync and lines:
            primary = lines[0]
            primary_value = (incoming.get(sym) or {}).get(primary)
            if primary_value is not None:
                entry["*"] = primary_value

        # 保留历史文件里其它已有键（例如人工补过的线），避免覆盖丢失
        for key, value in (current.get(sym) or {}).items():
            if key != "*" and key not in entry:
                entry[key] = value
        factors[sym] = entry

    out_payload = collections.OrderedDict([
        ("_note", NOTE),
        ("reference", "C 1s = 1.00"),
        ("source", SOURCE),
        ("quantity", QUANTITY),
        ("convention", CONVENTION),
        ("source_verdict", payload.get("source_verdict", "")),
        ("factors", factors),
        ("provenance", provenance),
        ("missing", payload.get("missing", [])),
    ])
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out_payload, ensure_ascii=False, indent=2) + "\n")

    print(f"已写入 {os.path.relpath(OUT, ROOT)}")
    print(f"  谱线级值已填 {filled} 条, 查不到(写 null) {missing} 条, "
          f"逐线出处 {len(provenance)} 条")
    print(f"  ' *' 回退值: {'已同步为主谱线值' if sync else '保留历史数值（未同步）'}")
    print(f"  与历史元素级值不同的谱线 {len(changes)} 条（这会让定量结果变化）:")
    for sym, line, old, new, ratio in sorted(changes, key=lambda x: -abs(x[4] - 1))[:12]:
        print(f"    {sym:<3} {line:<3} {old:>8.3f} → {new:>8.3f}  (×{ratio:.2f})")
    if len(changes) > 12:
        print(f"    …… 其余 {len(changes) - 12} 条见 docs/rsf_sources.md 第 ④ 节")
    return 0


if __name__ == "__main__":
    sys.exit(main())
