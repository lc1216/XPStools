# -*- coding: utf-8 -*-
"""按谱线 RSF 的数据契约测试。

关键点: data/rsf.json 里的谱线级数值必须是**可追溯到引用文献并能算术复现**的，
否则"标注了出处"就只是一句话。这里直接拿仓库里的 Scofield 表
(docs/rsf_scofield_full_lines.md) 重算一遍来比对。

另有两条政策锁:
  - `*`（元素级回退）按约定**不随**谱线值同步（避免"回退路径"静默改变行为）；
  - 引用字段（reference/source/quantity/convention/provenance）必须存在且指向 Scofield。
"""
import io
import json
import os
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("MPLBACKEND", "Agg")

from xps_database import ALL_ELEMENT_MODULES  # noqa: E402
from xps_database.rsf import load_rsf_table  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RSF_JSON = os.path.join(ROOT, "xps_database", "data", "rsf.json")
SCOFIELD_DOC = os.path.join(ROOT, "docs", "rsf_scofield_full_lines.md")
ROW = re.compile(r"^\|\s*([A-Z][a-z]?)\s*\|\s*`([^`]+)`\s*\|\s*([0-9.]+)\s*\|$")


def _scofield_table():
    table = {}
    with io.open(SCOFIELD_DOC, encoding="utf-8") as fh:
        for line in fh:
            m = ROW.match(line.strip())
            if m:
                table.setdefault(m.group(1), {})[m.group(2)] = float(m.group(3))
    return table


def _payload():
    with io.open(RSF_JSON, encoding="utf-8") as fh:
        return json.load(fh)


def _db_lines():
    return {sym: sorted({s.get("line") for s in mod.SPECIES_DEFINITIONS.values() if s.get("line")})
            for sym, mod in ALL_ELEMENT_MODULES.items()}


# --------------------------------------------------------------------------
# 1. 数值可追溯到引用的表并算术复现
# --------------------------------------------------------------------------
def test_every_line_factor_is_reproducible_from_the_cited_table():
    table = _scofield_table()
    factors = _payload()["factors"]
    problems = []
    checked = 0

    for sym, lines in _db_lines().items():
        for line in lines:
            value = factors.get(sym, {}).get(line)
            if value is None:
                problems.append(f"{sym} {line}: rsf.json 里为 null（应填值或登记到 missing）")
                continue
            shells = table.get(sym, {})
            # 约定: 有分裂项就取分裂项之和（合并项在扫描件里偶有错位，见 docs/rsf_sources.md）
            parts = [v for k, v in shells.items() if k.startswith(line) and k != line]
            expected = round(sum(parts), 4) if parts else shells.get(line)
            if expected is None:
                problems.append(f"{sym} {line}: 引用的 Scofield 表里查不到该谱线")
                continue
            checked += 1
            if abs(value - expected) > 0.005:
                problems.append(f"{sym} {line}: rsf.json={value} 与表重算={expected} 不一致")

    assert checked >= 80, f"只校验了 {checked} 条谱线，覆盖不足"
    assert not problems, "谱线 RSF 与引用表不一致:\n  " + "\n  ".join(problems[:20])


def test_every_annotated_line_has_a_value():
    factors = _payload()["factors"]
    missing = [(sym, line) for sym, lines in _db_lines().items() for line in lines
               if factors.get(sym, {}).get(line) is None]
    assert not missing, f"这些谱线还没有值（应补数据或登记）: {missing}"


# --------------------------------------------------------------------------
# 2. 引用与政策字段
# --------------------------------------------------------------------------
def test_source_fields_cite_the_reference():
    payload = _payload()
    for field in ("reference", "source", "quantity", "convention", "provenance"):
        assert field in payload, f"rsf.json 缺少 {field} 字段"
    assert payload["reference"] == "C 1s = 1.00"
    assert "Scofield" in payload["source"]
    assert "10.1016/0368-2048(76)80015-1" in payload["source"], "必须写明 DOI"
    assert "截面比" in payload["quantity"], "必须说明这是截面比而非仪器 RSF"
    assert len(payload["provenance"]) >= 80, "逐条出处太少"


def test_element_level_fallback_is_synced_to_the_primary_line():
    """`*` 已按决定同步为主谱线值；唯一例外是无谱线标注的 Th（数据异常，待处理）。"""
    payload = _payload()
    assert "已同步" in payload["convention"], (
        "约定文案与数据不一致：convention 必须说明 '*' 已同步")
    factors = payload["factors"]
    for sym, lines in _db_lines().items():
        if not lines:
            continue
        assert factors[sym]["*"] == factors[sym][lines[0]], (
            f"{sym} 的 '*' 未与主谱线 {lines[0]} 同步")
    # Th: 峰位与任何标准 Th 芯能级相差 >240 eV（疑似数据错误），按决定暂不动其数据
    assert factors["Th"]["*"] == 26.8, "Th 的 '*' 应保持历史值（数据异常未处理前不动）"
    assert not _db_lines()["Th"], "Th 的物种仍不应有谱线标注"
    assert factors["Fe"]["2p"] == 16.42 and factors["Fe"]["*"] == 16.42


def test_report_does_not_warn_for_annotated_lines():
    table = load_rsf_table()
    warned = []
    for sym, lines in _db_lines().items():
        for line in lines:
            _value, note = table.factor(sym, line)
            if "⚠" in note:
                warned.append(f"{sym} {line}: {note}")
    assert not warned, "已填值的谱线不应再出现回退警告:\n  " + "\n  ".join(warned[:10])


# --------------------------------------------------------------------------
# 无 pytest 时的直跑入口
# --------------------------------------------------------------------------
if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items())
             if n.startswith("test_") and callable(f)]
    failed = []
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except Exception as exc:                      # noqa: BLE001
            failed.append(name)
            print(f"FAIL  {name}: {type(exc).__name__}: {(str(exc).splitlines() or [''])[0]}")
    print(f"\n{len(tests) - len(failed)}/{len(tests)} passed")
    if failed:
        print("failed:", ", ".join(failed))
    sys.exit(1 if failed else 0)
