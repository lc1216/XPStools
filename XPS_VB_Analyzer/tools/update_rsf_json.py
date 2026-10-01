# -*- coding: utf-8 -*-
"""规范化 data/rsf.json（保留元数据与已填数值），可选同步元素级回退值。

用法:
    python tools/update_rsf_json.py                     # 只补齐数据库用到的谱线槽位（null 占位）
    python tools/update_rsf_json.py --sync-fallback     # 另把 '*' 同步为该元素主谱线的值

说明:
    '*' 是"未收录该谱线时"的回退值。是否让它跟谱线值一致是一个**政策选择**:
      - 不同步: 回退路径保持历史行为（改动最小，但同一元素两套口径）；
      - 同步  : 口径统一（推荐，本仓库当前状态），代价是回退路径的数值也变了。
    没有谱线标注的元素（当前只有数据异常的 Th）不受影响，其 '*' 保持原值。
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from xps_database import ALL_ELEMENT_MODULES  # noqa: E402

OUT = os.path.join(ROOT, "xps_database", "data", "rsf.json")
NOTE = ("按谱线的 XPS 灵敏度因子。'*' 是元素级回退值（用于未收录该谱线时，报告里会显式标 ⚠）；"
        "谱线级键只在有可靠来源时填值，查不到写 null。")
DEFAULT_SOURCE = ("元素级回退值沿用项目既有表（基准 C 1s = 1.00, Al Kα）；"
                  "谱线级数值来源见 docs/rsf_sources.md")
CONVENTION_SYNCED = ("谱线值 = 该谱线各子壳层截面之和（与“拟合整条双线后积分总面积”的口径一致）；"
                     "'*' 已同步为该元素主谱线的值（无谱线标注的元素除外）")
CONVENTION_LEGACY = ("谱线值 = 该谱线各子壳层截面之和（与“拟合整条双线后积分总面积”的口径一致）；"
                     "'*' 为元素级回退值，未随谱线值同步")


def main():
    sync = "--sync-fallback" in sys.argv
    current = {}
    if os.path.isfile(OUT):
        with open(OUT, encoding="utf-8") as fh:
            current = json.load(fh)
    cur_factors = current.get("factors", {})

    factors = collections.OrderedDict()
    synced = kept = 0
    for sym in sorted(ALL_ELEMENT_MODULES):
        used_lines = sorted({s.get("line") for s in ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS.values()
                             if s.get("line")})
        entry = collections.OrderedDict()
        old = cur_factors.get(sym, {})
        entry["*"] = old.get("*")

        for line in used_lines:
            entry[line] = old.get(line)
        for line, value in old.items():                 # 保留人工补过的其它谱线
            if line != "*" and line not in entry:
                entry[line] = value

        if sync and used_lines:
            primary = used_lines[0]
            value = entry.get(primary)
            if value is not None:
                if entry["*"] != value:
                    synced += 1
                entry["*"] = value
            else:
                kept += 1
        factors[sym] = entry

    payload = collections.OrderedDict()
    payload["_note"] = NOTE
    payload["reference"] = current.get("reference") or "C 1s = 1.00"
    payload["source"] = current.get("source") or DEFAULT_SOURCE
    for field in ("quantity", "source_verdict"):       # 文献查证得到的说明性字段原样保留
        if current.get(field):
            payload[field] = current[field]
    payload["convention"] = CONVENTION_SYNCED if sync else (
        current.get("convention") or CONVENTION_LEGACY)
    payload["factors"] = factors
    for field in ("provenance", "missing"):
        if current.get(field):
            payload[field] = current[field]

    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")

    n_line = sum(1 for e in factors.values() for k, v in e.items() if k != "*" and v is not None)
    print(f"已写入 {os.path.relpath(OUT, ROOT)}: {len(factors)} 个元素, "
          f"已填谱线级值 {n_line} 条")
    print(f"  '*' 回退值: {'已同步主谱线值 %d 个' % synced if sync else '未同步（保留历史）'}"
          + (f"; 无谱线可同步而保留原值 {kept} 个" if sync and kept else ""))
    th = factors.get("Th", {})
    print(f"  Th（无谱线标注）: '*' = {th.get('*')}  （按约定保持不变）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
