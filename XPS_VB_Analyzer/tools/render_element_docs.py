# -*- coding: utf-8 -*-
"""从 data/elements/*.json 生成 docs/elements.md（供领域专家审阅数据，不必读代码）。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from xps_database import ALL_ELEMENT_MODULES  # noqa: E402
from xps_database.registry import SPECIES_TYPES  # noqa: E402

OUT = os.path.join(ROOT, "docs", "elements.md")


def _notes_from_json(sym):
    """ElementModule 未暴露 notes 时直接从 JSON 读（保持 docs 与数据一致）。"""
    import json
    import os
    path = os.path.join(ROOT, "xps_database", "data", "elements", f"{sym}.json")
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh).get("notes")
    except (OSError, ValueError):
        return None


def _params_cell(spec, want):
    for p in spec.get("params", []):
        if p.get("id") == want:
            return f"{p['val']:g} ({p['min']:g}~{p['max']:g})"
    return "—"


def _other_params(spec):
    parts = []
    for p in spec.get("params", []):
        if p.get("id") in ("pos", "fwhm"):
            continue
        parts.append(f"{p['id']}={p['val']:g} ({p['min']:g}~{p['max']:g})")
    for field in ("branching_ratio", "branching_ratio_bounds", "ck_broadening",
                  "sat_ratio_max", "parent_key", "suffix_v", "suffix_u",
                  "suffix_mult_v", "suffix_mult_u"):
        if field in spec:
            value = spec[field]
            if isinstance(value, (list, tuple)):
                value = "/".join(f"{v:g}" if isinstance(v, (int, float)) else str(v) for v in value)
            parts.append(f"{field}={value}")
    return "; ".join(parts) if parts else "—"


def main():
    lines = []
    lines.append("# XPS 元素物理规范库（由数据自动生成）")
    lines.append("")
    lines.append("> 本文件由 `tools/render_element_docs.py` 从 `xps_database/data/elements/*.json` 生成，"
                 "请勿手工编辑；要改数据请改 JSON，然后重跑生成脚本。")
    lines.append(f"> 共 **{len(ALL_ELEMENT_MODULES)}** 个元素，"
                 f"**{sum(len(m.SPECIES_DEFINITIONS) for m in ALL_ELEMENT_MODULES.values())}** 个物种定义。")
    lines.append("")

    # ---- 分峰算子类型总表（数据契约） ----
    lines.append("## 1. 分峰算子类型（数据契约，定义于 `xps_database/registry.py`）")
    lines.append("")
    lines.append("| type | 参数个数 | 必需参数 | 高度是否按父峰比例耦合 | 面积比缺省 | 说明 |")
    lines.append("|---|---|---|---|---|---|")
    for name, t in SPECIES_TYPES.items():
        required = ", ".join(("pos", "fwhm") + tuple(t.required_params))
        lines.append(f"| `{name}` | {t.n_params} | {required} | "
                     f"{'是' if t.couplable else '否'} | "
                     f"{'' if t.area_ratio_default is None else f'{t.area_ratio_default:g}'} | "
                     f"{t.description} |")
    lines.append("")

    # ---- 元素总览 ----
    lines.append("## 2. 元素总览")
    lines.append("")
    lines.append("| 元素 | 名称 | 默认分析区间 (eV) | 物种数 | 谱线 | 用到的 type |")
    lines.append("|---|---|---|---|---|---|")
    for sym in sorted(ALL_ELEMENT_MODULES):
        mod = ALL_ELEMENT_MODULES[sym]
        types = sorted({s["type"] for s in mod.SPECIES_DEFINITIONS.values()})
        mod_lines = sorted({s.get("line") or "—" for s in mod.SPECIES_DEFINITIONS.values()})
        lo, hi = mod.DEFAULT_RANGE
        lines.append(f"| **{sym}** | {mod.ELEMENT_NAME} | {lo:g} ~ {hi:g} | "
                     f"{len(mod.SPECIES_DEFINITIONS)} | {', '.join(mod_lines)} | {', '.join(types)} |")
    lines.append("")

    # ---- 逐元素明细 ----
    lines.append("## 3. 元素明细")
    lines.append("")
    for sym in sorted(ALL_ELEMENT_MODULES):
        mod = ALL_ELEMENT_MODULES[sym]
        lo, hi = mod.DEFAULT_RANGE
        lines.append(f"### {sym} — {mod.ELEMENT_NAME}")
        lines.append("")
        lines.append(f"默认分析区间 **{lo:g} ~ {hi:g} eV**；物种 {len(mod.SPECIES_DEFINITIONS)} 个。")
        lines.append("")
        note = getattr(mod, "notes", None) or _notes_from_json(sym)
        if note:
            lines.append("<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>")
            lines.append("")
            lines.append("```")
            lines.append(note)
            lines.append("```")
            lines.append("</details>")
            lines.append("")
        lines.append("| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |")
        lines.append("|---|---|---|---|---|---|---|")
        for key, spec in mod.SPECIES_DEFINITIONS.items():
            lines.append(f"| `{key}` | {spec['name']} | `{spec['type']}` | "
                         f"{spec.get('line') or '**—（未标注）**'} | "
                         f"{_params_cell(spec, 'pos')} | {_params_cell(spec, 'fwhm')} | "
                         f"{_other_params(spec)} |")
        lines.append("")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"已生成 {os.path.relpath(OUT, ROOT)}  ({len(lines)} 行)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
