# -*- coding: utf-8 -*-
"""参数锁定 (“锁定”复选框) 的行为测试（P1-1）。

背景 bug: UI 为**每个**参数都生成了“锁定”复选框，但引擎里 apply_fix_bounds 只对
pos / fwhm / split / mult_shift 调用过，于是勾选 fwhm_fac (V 2p) 或 mult_ratio
(Fe/Mn 多重态) 的“锁定”被静默忽略 —— 用户以为固定住了，实际仍在自由优化。

契约:
1. 任何被勾选锁定的参数，其优化区间必须收口到 [值-1e-4, 值+1e-4]；
2. 锁定值取自 UI 当前值 (param_values_dict)，缺省才用规格初值；
3. 未勾选的参数区间不受影响；
4. 锁定必须在**拟合结果**上体现出来，而不只是区间变窄。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402

from test_operators import _slot_index  # noqa: E402
from xps_database import ALL_ELEMENT_MODULES  # noqa: E402
from xps_fit_engine import assemble_fit_parameters, evaluate_atomic_component, execute_xps_fit  # noqa: E402
from xps_line_shapes import DEFAULT_LINE_SHAPE_NAME, symmetric_pseudo_voigt as PV  # noqa: E402

FIX_WIDTH = 2e-4


def _assemble(sym, key, fixed_key=None, param_values=None):
    flags = {fixed_key: True} if fixed_key else None
    _, p0, (lo, hi) = assemble_fit_parameters(
        {sym: [key]}, param_values or {}, 1000.0, fixed_flags_dict=flags)
    return np.asarray(p0, dtype=float), list(lo), list(hi)


def _width(lo, hi, idx):
    return float(hi[idx] - lo[idx])


# --------------------------------------------------------------------------
# 1. 区间收口 (单元级契约)
# --------------------------------------------------------------------------
def test_existing_locks_still_collapse_bounds():
    """守卫: pos / fwhm / split 的锁定行为不得被改动。"""
    spec = ALL_ELEMENT_MODULES["Mo"].SPECIES_DEFINITIONS["Mo4+"]
    _, lo_free, hi_free = _assemble("Mo", "Mo4+")
    for pid in ("pos", "fwhm", "split"):
        idx = _slot_index(spec, pid)
        _, lo, hi = _assemble("Mo", "Mo4+", f"Mo_Mo4+_{pid}")
        assert abs(_width(lo, hi, idx) - FIX_WIDTH) < 1e-9, f"{pid} 锁定未生效"
        assert abs(_width(lo_free, hi_free, idx)) > 0.01, f"{pid} 未锁定时区间异常"


def test_fwhm_fac_lock_collapses_bounds():
    spec = ALL_ELEMENT_MODULES["V"].SPECIES_DEFINITIONS["V3+_main"]
    idx = _slot_index(spec, "fwhm_fac")
    _, lo_free, hi_free = _assemble("V", "V3+_main")
    assert _width(lo_free, hi_free, idx) > 0.1, "测试前提: 未锁定时 fwhm_fac 应为自由参数"
    _, lo, hi = _assemble("V", "V3+_main", "V_V3+_main_fwhm_fac")
    assert abs(_width(lo, hi, idx) - FIX_WIDTH) < 1e-9, (
        f"fwhm_fac 锁定被静默忽略 (区间宽度 {_width(lo, hi, idx):.4f})")


def test_mult_ratio_lock_collapses_bounds():
    spec = ALL_ELEMENT_MODULES["Fe"].SPECIES_DEFINITIONS["Fe3+_mult"]
    idx = _slot_index(spec, "mult_ratio")
    _, lo_free, hi_free = _assemble("Fe", "Fe3+_mult")
    assert _width(lo_free, hi_free, idx) > 0.1, "测试前提: 未锁定时 mult_ratio 应为自由参数"
    _, lo, hi = _assemble("Fe", "Fe3+_mult", "Fe_Fe3+_mult_mult_ratio")
    assert abs(_width(lo, hi, idx) - FIX_WIDTH) < 1e-9, (
        f"mult_ratio 锁定被静默忽略 (区间宽度 {_width(lo, hi, idx):.4f})")


def test_locked_value_comes_from_ui_values():
    """锁定值必须取 UI 当前值，而不是规格初值。"""
    spec = ALL_ELEMENT_MODULES["V"].SPECIES_DEFINITIONS["V3+_main"]
    idx = _slot_index(spec, "fwhm_fac")
    _, lo, hi = _assemble("V", "V3+_main", "V_V3+_main_fwhm_fac",
                          param_values={"V_V3+_main_fwhm_fac": 1.07})
    assert abs((lo[idx] + hi[idx]) / 2.0 - 1.07) < 1e-6, f"锁定值未取 UI 值: {lo[idx]}~{hi[idx]}"


def test_unlocked_parameters_keep_full_bounds():
    _, lo, hi = _assemble("V", "V3+_main", "V_V3+_main_fwhm_fac")
    spec = ALL_ELEMENT_MODULES["V"].SPECIES_DEFINITIONS["V3+_main"]
    for pid in ("pos", "fwhm", "split"):
        idx = _slot_index(spec, pid)
        assert _width(lo, hi, idx) > 0.1, f"{pid} 未被锁定却被收口"


# --------------------------------------------------------------------------
# 2. 拟合结果必须体现锁定 (行为级)
# --------------------------------------------------------------------------
def _fwhm_ratio(subpeaks):
    def fwhm(y, x):
        half = np.max(y) / 2.0
        idx = np.where(y >= half)[0]
        return abs(float(x[idx[-1]] - x[idx[0]]))
    return fwhm(subpeaks[1][0], _X_V) / fwhm(subpeaks[0][0], _X_V)


_X_V = np.arange(508.0, 532.0, 0.05)[::-1]


def _v2p_data(ffac=1.15):
    pos, h, fwhm, split, r_area = 516.20, 1000.0, 1.45, 7.40, 0.5
    fwhm_hi = fwhm * ffac
    y = (PV(_X_V, pos, h, fwhm)
         + PV(_X_V, pos + split, h * r_area * (fwhm / fwhm_hi), fwhm_hi))
    rng = np.random.default_rng(11)
    return y + rng.normal(0.0, 3.0, _X_V.size)


def test_fwhm_fac_lock_is_honored_by_the_fit():
    y = _v2p_data(ffac=1.15)
    bg = np.full_like(_X_V, 10.0)
    common = dict(active_selection={"V": ["V3+_main"]}, param_values_dict={},
                  line_shape_name=DEFAULT_LINE_SHAPE_NAME, bg_mode_name="linear")

    free = execute_xps_fit(_X_V, y, bg, algorithm="curve_fit", **common)
    locked = execute_xps_fit(
        _X_V, y, bg, algorithm="curve_fit",
        param_values_dict={"V_V3+_main_fwhm_fac": 1.0},
        fixed_flags_dict={"V_V3+_main_fwhm_fac": True},
        active_selection={"V": ["V3+_main"]},
        line_shape_name=DEFAULT_LINE_SHAPE_NAME, bg_mode_name="linear")

    free_ratio = _fwhm_ratio(free["fit_context"]["evaluated_components"][0]["subpeaks"])
    locked_ratio = _fwhm_ratio(locked["fit_context"]["evaluated_components"][0]["subpeaks"])
    assert abs(free_ratio - 1.15) < 0.06, f"自由拟合的展宽比 {free_ratio:.3f} 异常"
    assert abs(locked_ratio - 1.0) < 0.05, (
        f"锁定 fwhm_fac=1.0 后展宽比仍为 {locked_ratio:.3f}，锁定未生效")


_X_FE = np.arange(706.0, 730.0, 0.05)[::-1]


def _fe_mult_data():
    spec = ALL_ELEMENT_MODULES["Fe"].SPECIES_DEFINITIONS["Fe3+_mult"]
    p = _assemble("Fe", "Fe3+_mult")[0]
    y, _, _ = evaluate_atomic_component("fe3_mult", _X_FE, p, spec)
    rng = np.random.default_rng(5)
    return y + rng.normal(0.0, 3.0, _X_FE.size)


def test_mult_ratio_lock_is_honored_by_the_fit():
    y = _fe_mult_data()
    bg = np.full_like(_X_FE, 10.0)

    free = execute_xps_fit(_X_FE, y, bg, {"Fe": ["Fe3+_mult"]}, {},
                           DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit")
    locked = execute_xps_fit(_X_FE, y, bg, {"Fe": ["Fe3+_mult"]},
                             {"Fe_Fe3+_mult_mult_ratio": 0.20},
                             DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit",
                             fixed_flags_dict={"Fe_Fe3+_mult_mult_ratio": True})

    def ratio(res):
        subs = res["fit_context"]["evaluated_components"][0]["subpeaks"]
        return float(np.max(subs[1][0]) / np.max(subs[0][0]))

    assert 0.25 < ratio(free) < 0.50, f"自由拟合伴峰比 {ratio(free):.3f} 不在合理范围"
    assert abs(ratio(free) - 0.20) > 0.05, (
        f"自由拟合已落在锁定值附近 ({ratio(free):.3f})，本测试失去判别力")
    assert abs(ratio(locked) - 0.20) < 1e-3, (
        f"锁定 mult_ratio=0.20 后伴峰比仍为 {ratio(locked):.3f}，锁定未生效")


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
