# -*- coding: utf-8 -*-
"""按谱线 RSF 的定量测试。

背景: RSF 是每根谱线的物理量（Cu 2p 与 Cu 3p 差好几倍）。旧实现按元素一个值，
用户选到非默认谱线时元素比例会系统性偏，且报告里看不出来。

契约:
1. 查表：谱线命中用谱线值；未收录该谱线 → 回退元素级并给出**显式**说明（不静默）；
   元素完全缺失 → 返回 None（禁止用 1.0 悄悄兜底）；
2. 元素原子量 = Σ_谱线 (该谱线面积 / 该谱线 RSF)；同一元素两根谱线要分别用各自因子；
3. 价态分布只在同一谱线组内计算，不跨谱线混合；
4. 报告里必须能看到"谱线 / RSF / 取值级别"，缺值时要带 ⚠。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402

from xps_database.quantification import calculate_valence_ratios  # noqa: E402
from xps_database.rsf import RsfTable, load_rsf_table  # noqa: E402

X = np.arange(0.0, 100.0, 1.0)
TRAPZ = np.trapezoid if hasattr(np, "trapezoid") else np.trapz


def _flat_area_component(sym, key, line, area, name=None):
    """构造一个"面积恰好为 area"的假组件（用矩形峰，面积为 高×宽）。"""
    y = np.zeros_like(X)
    y[10:30] = area / 20.0
    return {
        "sym": sym, "key": key, "type": "singlet",
        "spec": {"name": name or key, "line": line, "color": ('#111111', '#222222')},
        "subpeaks": [(y, "", '#111111', '#222222', 20.0)],
    }


# --------------------------------------------------------------------------
# 1. 查表规则
# --------------------------------------------------------------------------
def test_line_specific_value_wins():
    table = RsfTable({"Cu": {"*": 15.86, "2p": 16.73, "3p": 2.30}})
    value, note = table.factor("Cu", "2p")
    assert abs(value - 16.73) < 1e-9 and "2p" in note
    value, note = table.factor("Cu", "3p")
    assert abs(value - 2.30) < 1e-9


def test_missing_line_falls_back_with_explicit_note():
    table = RsfTable({"Cu": {"*": 15.86, "2p": 16.73}})
    value, note = table.factor("Cu", "3p")
    assert abs(value - 15.86) < 1e-9
    assert "回退" in note, f"回退必须显式说明，实际: {note!r}"


def test_missing_element_returns_none_not_unity():
    table = RsfTable({"Cu": {"*": 15.86}})
    value, note = table.factor("Xx", "1s")
    assert value is None, "缺 RSF 时必须返回 None，不能静默用 1.0 兜底"
    assert "缺" in note


def test_element_level_lookup_when_no_line_given():
    table = RsfTable({"Fe": {"*": 10.82, "2p": 10.82}})
    assert table.factor("Fe") == (10.82, "元素级")
    assert table.factor("Fe", "2p")[0] == 10.82


def test_real_table_loads_and_reports_reference():
    table = load_rsf_table()
    assert len(table.factors) == 78
    assert "C 1s" in table.reference
    # 元素级回退值已与主谱线值同步（O 1s = 2.9 为 Scofield 表原值）
    assert table.factor("O")[0] == 2.9
    assert table.factor("Fe", "2p")[0] == 16.42, "Fe 2p 应为双线之和（2p3/2 + 2p1/2）"


# --------------------------------------------------------------------------
# 2. 元素原子量：逐谱线用各自的 RSF
# --------------------------------------------------------------------------
def test_element_amount_sums_over_lines_with_their_own_rsf():
    table = RsfTable({"Cu": {"*": 15.86, "2p": 16.0, "3p": 2.0}})
    comps = [
        _flat_area_component("Cu", "Cu2+_main", "2p", 1000.0),
        _flat_area_component("Cu", "Cu2+_p3", "3p", 900.0),
    ]
    result, _ = calculate_valence_ratios(comps, X, TRAPZ, rsf_table=table)
    expected = 1000.0 / 16.0 + 900.0 / 2.0            # = 62.5 + 450 = 512.5
    assert abs(result["Cu"]["atomic_amount"] - expected) < 1e-6, result["Cu"]["atomic_amount"]
    # 若错误地按元素级单一因子算（旧行为）会得到完全不同的值
    naive = (1000.0 + 900.0) / 15.86
    assert abs(result["Cu"]["atomic_amount"] - naive) > 100.0


def test_element_without_rsf_is_not_counted_silently():
    table = RsfTable({"Fe": {"*": 10.82}})
    comps = [_flat_area_component("Zz", "Zz_main", "1s", 500.0)]
    result, report = calculate_valence_ratios(comps, X, TRAPZ, rsf_table=table)
    assert result["Zz"]["atomic_amount"] == 0.0, "缺 RSF 的元素不应被当成因子 1.0 计入"
    assert "Zz" in result and result["Zz"]["lines"]["1s"]["rsf"] is None


# --------------------------------------------------------------------------
# 3. 价态分布不跨谱线混合
# --------------------------------------------------------------------------
def test_valence_distribution_is_computed_within_each_line():
    table = RsfTable({"Cu": {"*": 15.86, "2p": 16.0, "3p": 2.0}})
    comps = [
        _flat_area_component("Cu", "Cu2+_main", "2p", 1000.0, name="Cu2+"),
        _flat_area_component("Cu", "Cu1+_main", "2p", 1000.0, name="Cu1+"),
        _flat_area_component("Cu", "Cu2+_p3", "3p", 900.0, name="Cu2+ (3p)"),
    ]
    result, report = calculate_valence_ratios(comps, X, TRAPZ, rsf_table=table)
    lines = result["Cu"]["lines"]
    assert set(lines) == {"2p", "3p"}
    two_p = lines["2p"]["states"]
    assert abs(two_p["Cu2+"]["pct"] - 50.0) < 0.5, two_p          # 2p 组内 50:50
    # 3p 组内只有 Cu2+ 一个物种（价态名按归并规则取，而不是原始显示名）
    assert abs(lines["3p"]["states"]["Cu2+"]["pct"] - 100.0) < 1e-6
    assert abs(lines["3p"]["area"] - 900.0) < 1e-6
    assert "2p" in report and "3p" in report


def test_report_shows_line_and_rsf_and_warns_on_fallback():
    comps = [
        _flat_amount("Cu", "Cu2+_main", "2p", 500.0),
        _flat_amount("Cu", "Cu2+_p3", "3p", 400.0),
        _flat_amount("Fe", "Fe2+_main", "2p", 800.0),
    ]
    table2 = RsfTable({"Cu": {"*": 15.86, "2p": 16.73}, "Fe": {"*": 10.82, "2p": 10.82}},
                      reference="C 1s = 1.00", source="测试表")
    _, report = calculate_valence_ratios(comps, X, TRAPZ, rsf_table=table2)
    assert "RSF" in report
    assert "谱线级" in report or "元素级" in report
    assert "⚠" in report, f"未收录谱线时应带警告标记，实际报告:\n{report}"
    assert "C 1s" in report, "报告应写出 RSF 基准"


def _flat_amount(sym, key, line, area, name=None):
    return _flat_area_component(sym, key, line, area, name)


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
            first = (str(exc).splitlines() or [""])[0]
            print(f"FAIL  {name}: {type(exc).__name__}: {first}")
    print(f"\n{len(tests) - len(failed)}/{len(tests)} passed")
    if failed:
        print("failed:", ", ".join(failed))
    sys.exit(1 if failed else 0)
