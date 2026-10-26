# -*- coding: utf-8 -*-
"""拟合窗口解析回归测试（P0-3）。

背景: 元素模块只有一个 DEFAULT_RANGE，但 Ce / Gd / P / Sb / Si 把两个不同亚壳层
(Ce 4d 与 Ce 3d、Gd 3d 与 Gd 4d、P 2p 与 P 2s、Sb 3d 与 Sb 4d、Si 2p 与 Si 2s)
放在同一个模块里。选中"非默认能区"的物种时，窗口仍被设成默认能区，
导致区间内没有数据点、画布被清空、拟合静默失效。

契约:
1. 所选物种的**全部**可能峰位（在参数上下界内）必须落在解析出的窗口内；
2. 物种全部落在 DEFAULT_RANGE 内的元素，窗口必须**原样保持** DEFAULT_RANGE
   （这是领域专家给的含背景余量的分析区间，不能被收窄）；
3. 物种跨出 DEFAULT_RANGE 时，窗口以所选物种为准并留出背景余量；
4. 多元素选择取并集；解析不出的输入不得抛异常。
"""
import itertools
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np

from test_operators import _p0_for, _slot_index  # noqa: E402  复用已有测试工具
from xps_database import ALL_ELEMENT_MODULES  # noqa: E402
from xps_database.ranges import (  # noqa: E402
    element_analysis_window,
    selection_analysis_window,
    species_analysis_window,
    species_center_span,
)
from xps_fit_engine import assemble_fit_parameters, evaluate_atomic_component  # noqa: E402

GEOMETRIC_PARAMS = ("pos", "split", "mult_shift")


def _corner_params(sym, key):
    """在 pos/split/mult_shift 的上界与下界处取角点参数（其余保持初值）。"""
    spec = ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS[key]
    _, p0, (lo, hi) = assemble_fit_parameters({sym: [key]}, {}, 1000.0)
    p0 = np.asarray(p0, dtype=float)
    varying = []
    for pid in GEOMETRIC_PARAMS:
        idx = _slot_index(spec, pid)
        if idx is None:
            continue
        varying.append((idx, float(lo[idx]), float(hi[idx])))
    if not varying:
        return [p0]
    out = []
    for combo in itertools.product(*[(a, b) for _, a, b in varying]):
        p = p0.copy()
        for (idx, _, _), val in zip(varying, combo):
            p[idx] = val
        out.append(p)
    return out


def _generated_positions(sym, key, window):
    """把该物种在参数角点下真正生成的子峰峰位全部列出来。"""
    spec = ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS[key]
    x = np.linspace(window[0], window[1], 1201)
    positions = []
    for p in _corner_params(sym, key):
        _, subpeaks, _ = evaluate_atomic_component(spec["type"], x, p, spec)
        positions.extend(float(s[4]) for s in subpeaks)
    return positions


def _empirical_center_extremes(sym, key):
    """经验峰位跨度: 用算子真实输出，而不是被测的几何推导函数。"""
    spec = ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS[key]
    span = species_center_span(spec)
    probe = (min(span[0], spec["params"][0]["min"]) - 60.0,
             max(span[1], spec["params"][0]["max"]) + 60.0)
    pos = _generated_positions(sym, key, probe)
    return min(pos), max(pos)


def _is_single_region(mod):
    d_lo, d_hi = mod.DEFAULT_RANGE
    for key in mod.SPECIES_DEFINITIONS:
        lo, hi = _empirical_center_extremes(mod.ELEMENT_SYMBOL, key)
        if lo < d_lo - 1e-6 or hi > d_hi + 1e-6:
            return False
    return True


# --------------------------------------------------------------------------
# 1. 核心不变量: 任何物种生成的峰都不能落在窗口外
# --------------------------------------------------------------------------
def test_every_species_generates_peaks_inside_its_resolved_window():
    problems = []
    for sym, mod in ALL_ELEMENT_MODULES.items():
        for key in mod.SPECIES_DEFINITIONS:
            window = element_analysis_window(mod, [key])
            if window is None:
                problems.append(f"{sym}/{key}: 窗口解析失败")
                continue
            for pos in _generated_positions(sym, key, window):
                if not (window[0] - 1e-6 <= pos <= window[1] + 1e-6):
                    problems.append(
                        f"{sym}/{key}: 子峰 {pos:.2f} eV 落在窗口 "
                        f"[{window[0]:.2f}, {window[1]:.2f}] 之外")
    assert not problems, "窗口覆盖不完整:\n  " + "\n  ".join(sorted(set(problems))[:20])


def test_window_leaves_background_room_beyond_each_peak():
    """物种派生窗口（而非沿用 DEFAULT_RANGE 的那些）必须在峰位之外留出背景余量。"""
    checked = 0
    for sym, mod in ALL_ELEMENT_MODULES.items():
        default = (float(mod.DEFAULT_RANGE[0]), float(mod.DEFAULT_RANGE[1]))
        for key in mod.SPECIES_DEFINITIONS:
            window = element_analysis_window(mod, [key])
            if window is None or window == default:
                continue          # 沿用专家区间的物种本就含余量，不在本测试范围
            lo, hi = _empirical_center_extremes(sym, key)
            assert lo - window[0] >= 1.5, f"{sym}/{key}: 低端余量不足 {lo - window[0]:.2f} eV"
            assert window[1] - hi >= 1.5, f"{sym}/{key}: 高端余量不足 {window[1] - hi:.2f} eV"
            checked += 1
    assert checked >= 10, f"仅检查到 {checked} 个物种派生窗口"


# --------------------------------------------------------------------------
# 2. 单能区元素必须保持专家给定的 DEFAULT_RANGE（不得收窄）
# --------------------------------------------------------------------------
def test_single_region_elements_keep_expert_default_window():
    """单能区元素：窗口沿用专家区间（不得窄于它），但允许按物种余量向外扩。"""
    checked = []
    for sym, mod in ALL_ELEMENT_MODULES.items():
        if not _is_single_region(mod):
            continue
        d_lo, d_hi = mod.DEFAULT_RANGE
        for key in mod.SPECIES_DEFINITIONS:
            window = element_analysis_window(mod, [key])
            assert window[0] <= float(d_lo) + 1e-6 and window[1] >= float(d_hi) - 1e-6, (
                f"{sym}/{key}: 窗口 {window} 比 DEFAULT_RANGE {(d_lo, d_hi)} 更窄")
            checked.append(f"{sym}/{key}")
    assert len(checked) > 200, f"仅覆盖 {len(checked)} 个物种"


def test_multi_species_selection_inside_same_region_keeps_default_window():
    for sym, keys in [("Fe", ["Fe2+_main", "Fe3+_main", "Fe2+_sat_single"]),
                      ("C", ["C_sp2", "C_O", "C_sat_pi"]),
                      ("Co", ["Co2+_main", "Co3+_main", "Co2+_sat1"])]:
        mod = ALL_ELEMENT_MODULES[sym]
        window = element_analysis_window(mod, keys)
        d_lo, d_hi = (float(mod.DEFAULT_RANGE[0]), float(mod.DEFAULT_RANGE[1]))
        # 沿用专家区间（不得窄于它），但允许按物种余量向外扩
        assert window[0] <= d_lo + 1e-6 and window[1] >= d_hi - 1e-6, (
            f"{sym}: 窗口 {window} 比 DEFAULT_RANGE {(d_lo, d_hi)} 更窄")


def test_window_never_cuts_a_peak_tail():
    """
    窗口必须覆盖每个所选物种自身的「峰位跨度 + 背景余量」(species_analysis_window)。

    背景（实测 Fe2p 数据）: 早期实现只要物种中心落在 DEFAULT_RANGE 内就直接返回
    DEFAULT_RANGE，于是默认区间偏窄的元素会把峰尾切掉。Fe 2p 默认 706~736 而主峰在
    708.5 eV（FWHM 1.85~2.8），低结合能侧只留 3.3 eV，尾巴被切在 706：
        窗口 706~736 → R²=0.9315，窗口 700~740 → R²=0.9690（同一模型、同一背景）。
    因此"沿用 DEFAULT_RANGE"必须以"不切尾"为前提 —— 取两者并集。
    """
    problems = []
    for sym, mod in ALL_ELEMENT_MODULES.items():
        for key, spec in mod.SPECIES_DEFINITIONS.items():
            derived = species_analysis_window(spec)
            window = element_analysis_window(mod, [key])
            if derived is None or window is None:
                continue
            if window[0] > derived[0] + 1e-6 or window[1] < derived[1] - 1e-6:
                problems.append(
                    f"{sym}/{key}: 窗口 {tuple(round(v, 2) for v in window)} "
                    f"切掉了物种派生窗口 {tuple(round(v, 2) for v in derived)}")
    assert not problems, "有物种的峰尾被窗口切掉:\n  " + "\n  ".join(problems[:20])


# --------------------------------------------------------------------------
# 3. 跨能区元素: 以所选物种为准
# --------------------------------------------------------------------------
def test_cross_region_elements_use_selected_species_not_default():
    """跨能区元素必须按所选物种给窗口，且不得把无关的默认能区并进来。"""
    cases = [("Ce", "Ce4+_3d_v_u"), ("Ce", "Ce3+_4d"), ("Gd", "Gd3+_4d_main"),
             ("P", "P_2s"), ("Sb", "Sb_4d"), ("Si", "Si_2s")]
    for sym, key in cases:
        mod = ALL_ELEMENT_MODULES[sym]
        spec = mod.SPECIES_DEFINITIONS[key]
        window = element_analysis_window(mod, [key])
        assert window is not None, f"{sym}/{key} 窗口解析失败"

        # 1. 覆盖该物种在参数上下界内可能产生的全部峰位
        for pos in _generated_positions(sym, key, window):
            assert window[0] <= pos <= window[1], f"{sym}/{key}: 峰 {pos} 出窗 {window}"

        # 2. 必须是单能区窗口，而不是把两个能区并起来的巨窗
        assert window[1] - window[0] < 100.0, f"{sym}/{key}: 窗口 {window} 过宽"

        # 3. 若该物种不在模块默认能区内，窗口不得包含默认能区
        nominal = float(next(p for p in spec["params"] if p["id"] == "pos")["val"])
        d_lo, d_hi = mod.DEFAULT_RANGE
        if not (d_lo <= nominal <= d_hi):
            assert not (window[0] <= d_lo and d_hi <= window[1]), (
                f"{sym}/{key}: 窗口 {window} 仍并入了无关默认能区 {(d_lo, d_hi)}")
            assert window != (float(d_lo), float(d_hi))
        else:
            # 物种在默认能区内 → 沿用专家区间，但允许按物种余量向外扩（不得切尾）
            assert window[0] <= float(d_lo) + 1e-6 and window[1] >= float(d_hi) - 1e-6, (
                f"{sym}/{key}: 窗口 {window} 比 DEFAULT_RANGE {(d_lo, d_hi)} 更窄")


def test_ce_3d_and_ce_4d_get_different_windows():
    mod = ALL_ELEMENT_MODULES["Ce"]
    w_3d = element_analysis_window(mod, ["Ce4+_3d_v_u"])
    w_4d = element_analysis_window(mod, ["Ce4+_4d"])
    # 4d 沿用专家区间（允许按物种余量向外扩）
    assert w_4d[0] <= 102.0 + 1e-6 and w_4d[1] >= 128.0 - 1e-6, w_4d
    assert w_3d[0] > 800.0, f"Ce 3d 窗口 {w_3d} 不应落在 4d 能区"
    assert not (w_3d[0] <= 102.0 <= w_3d[1])


def test_gd_4d_not_swallowed_by_gd_3d_default():
    mod = ALL_ELEMENT_MODULES["Gd"]
    w_4d = element_analysis_window(mod, ["Gd3+_4d_main"])
    assert w_4d[1] < 300.0, f"Gd 4d 窗口 {w_4d} 不应落在 3d 能区 (1180~1232)"


# --------------------------------------------------------------------------
# 4. 多元素并集与健壮性
# --------------------------------------------------------------------------
def test_multi_element_selection_returns_union():
    window = selection_analysis_window({"Ce": ["Ce4+_3d_v_u"], "O": ["O_metal_latt"]})
    o_win = element_analysis_window(ALL_ELEMENT_MODULES["O"], ["O_metal_latt"])
    ce_win = element_analysis_window(ALL_ELEMENT_MODULES["Ce"], ["Ce4+_3d_v_u"])
    assert window == (min(o_win[0], ce_win[0]), max(o_win[1], ce_win[1]))


def test_empty_or_unknown_selection_returns_none():
    assert selection_analysis_window({}) is None
    assert selection_analysis_window({"Xx": ["whatever"]}) is None
    assert selection_analysis_window({"Ce": []}) is None
    assert selection_analysis_window({"Ce": ["not_a_key"]}) is None


def test_species_span_handles_missing_pos_param():
    assert species_center_span({"type": "singlet", "params": []}) is None
    assert species_analysis_window({"type": "singlet", "params": []}) is None


def test_reverse_doublet_span_extends_to_low_energy_side():
    """doublet_d_cs_rev 的伴峰在低结合能侧（pos - split），窗口必须往低能端扩。"""
    spec = ALL_ELEMENT_MODULES["Cs"].SPECIES_DEFINITIONS["Cs+_main"]
    lo, hi = species_center_span(spec)
    pos = next(p for p in spec["params"] if p["id"] == "pos")
    split = next(p for p in spec["params"] if p["id"] == "split")
    assert abs(lo - (pos["min"] - split["max"])) < 1e-9
    assert abs(hi - pos["max"]) < 1e-9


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
            print(f"FAIL  {name}: {type(exc).__name__}: {str(exc).splitlines()[0]}")
    print(f"\n{len(tests) - len(failed)}/{len(tests)} passed")
    if failed:
        print("failed:", ", ".join(failed))
    sys.exit(1 if failed else 0)
