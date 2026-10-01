# -*- coding: utf-8 -*-
"""化学态归并 (get_clean_valence_name) 的分类回归测试（P1-2）。

背景 bug: `if "C_O" in key` 排在 `if "O_C_O" in key` 之前，而 "O_C_O" 里含有子串
"C_O"，于是羧基/酯基碳 (O-C=O) 被误归并到 C-O 桶里 —— C-O 虚高、O-C=O 消失。

契约:
1. C 1s 各官能团必须各归各的桶，尤其 O-C=O 不能被并进 C-O；
2. 官能团密集的模块 (C/N/O/P/S) 内部不得出现两个不同物种被归并成同一个名字；
3. 任何物种都必须得到非空的归并名。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

from xps_database import ALL_ELEMENT_MODULES  # noqa: E402
from xps_database.quantification import get_clean_valence_name  # noqa: E402

FUNCTIONAL_GROUP_MODULES = ("C", "N", "O", "P", "S")


def _clean(sym, key):
    """不传元素符号的调用路径（最易出错，保留为默认被测路径）。"""
    spec = ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS[key]
    return get_clean_valence_name(key, spec.get("name", key))


def _clean_with_sym(sym, key):
    """生产代码实际使用的调用路径（传入元素符号）。"""
    spec = ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS[key]
    return get_clean_valence_name(key, spec.get("name", key), sym)


def _clean_map(sym):
    return {k: _clean(sym, k) for k in ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS}


# --------------------------------------------------------------------------
# 1. 具体回归: 羧基碳不再被并进 C-O
# --------------------------------------------------------------------------
def test_carboxyl_carbon_maps_to_its_own_bucket():
    assert _clean("C", "O_C_O") == "O-C=O", (
        f"O_C_O 被归并为 {_clean('C', 'O_C_O')!r}，应为 'O-C=O'")


def test_c_o_and_c_double_o_keep_their_buckets():
    """守卫: 修 O_C_O 不能把 C-O / C=O 带偏。"""
    assert _clean("C", "C_O") == "C-O"
    assert _clean("C", "C_doub_O") == "C=O"


def test_c1s_oxygen_family_maps_to_three_distinct_names():
    names = {k: _clean("C", k) for k in ("C_O", "C_doub_O", "O_C_O")}
    assert len(set(names.values())) == 3, f"C-O / C=O / O-C=O 归并冲突: {names}"


def test_carbonate_and_cf2_bucket_unchanged():
    got = _clean("C", "C_CO3")
    assert got == "CO3 2- / -CF2-", f"C_CO3 被归并为 {got!r}"
    got = _clean("C", "C_CF3")
    assert got == "-CF3", f"C_CF3 被归并为 {got!r}"


def test_carbonate_family_is_not_misclassified_as_cobalt():
    """`"co3" in key.lower()` 曾把碳酸盐碳/氧/钙整族判成 Co(III)；两条调用路径都必须正确。"""
    for sym, key, expected in [("C", "C_CO3", "CO3 2- / -CF2-"),
                               ("O", "O_CO3", "碳酸盐氧 (CO3 2-)"),
                               ("Ca", "Ca_CO3", "CaCO3")]:
        for label, got in (("不传 sym", _clean(sym, key)),
                           ("传 sym", _clean_with_sym(sym, key))):
            assert got == expected, f"[{sym}] {key} ({label}) 被归并为 {got!r}，应为 {expected!r}"


def test_cobalt_species_still_map_to_cobalt_valences():
    """守卫: 收紧 Co 检查后，真正的钴物种在两条调用路径上都必须仍然正确。"""
    for key, expected in [("Co3+_main", "Co(III)"),
                          ("Co2+_main", "Co(II)"),
                          ("Co2+_sat1", "Co(II)")]:
        assert _clean("Co", key) == expected, f"Co/{key} 归并为 {_clean('Co', key)!r}"
        assert _clean_with_sym("Co", key) == expected, f"Co/{key}(传 sym) 归并为 {_clean_with_sym('Co', key)!r}"


def test_no_species_gets_another_elements_valence_label():
    """全库不变量: 某元素的物种不得被归并成别的元素的价态标记 (如 Co(...))。"""
    bad = []
    for sym, mod in ALL_ELEMENT_MODULES.items():
        for key, spec in mod.SPECIES_DEFINITIONS.items():
            for label, name in (("不传 sym", get_clean_valence_name(key, spec.get("name", key))),
                                ("传 sym", get_clean_valence_name(key, spec.get("name", key), sym))):
                for other in ALL_ELEMENT_MODULES:
                    if other == sym:
                        continue
                    if name.startswith(f"{other}(") or name.startswith(f"{other}0"):
                        bad.append(f"[{sym}] {key} ({label}) -> {name!r}")
    assert not bad, "跨元素价态误判:\n  " + "\n  ".join(bad)


# --------------------------------------------------------------------------
# 2. 模块内唯一性: 密集官能团模块不得有归并冲突
# --------------------------------------------------------------------------
def test_functional_group_modules_have_no_name_collisions():
    problems = []
    for sym in FUNCTIONAL_GROUP_MODULES:
        buckets = {}
        for key, name in _clean_map(sym).items():
            buckets.setdefault(name, []).append(key)
        for name, keys in buckets.items():
            if len(keys) > 1:
                problems.append(f"[{sym}] {name!r} <= {keys}")
    assert not problems, "同一模块内不同物种被归并成同一名字:\n  " + "\n  ".join(problems)


# --------------------------------------------------------------------------
# 3. 全库健壮性: 归并名非空
# --------------------------------------------------------------------------
def test_every_species_gets_a_nonempty_name():
    bad = []
    for sym, mod in ALL_ELEMENT_MODULES.items():
        for key, spec in mod.SPECIES_DEFINITIONS.items():
            name = get_clean_valence_name(key, spec.get("name", key))
            if not name or not str(name).strip():
                bad.append(f"{sym}/{key}")
    assert not bad, f"以下物种的归并名为空: {bad}"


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
