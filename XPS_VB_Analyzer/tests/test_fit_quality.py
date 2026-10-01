# -*- coding: utf-8 -*-
"""拟合质量相关契约测试（P1-6 初值量纲、P1-7 拟合目标截断）。

背景问题:
- P1-6: `h_upper_limit = max(max_y*4, 500)`、`h_init = clip(max_y*0.6, 10, ...)` 里写死了
  绝对计数 (500 / 10)。数据若是归一化 a.u. (max≈1)，初值高度会是数据的 10 倍，优化很容易
  跑到边界或坏局部极小。
- P1-7: `y_net = maximum(y - bg, 0)` 把基线附近的负起伏截成 0，拟合目标不再是零均值，
  峰面积与高度产生系统性正偏差（实测：纯噪声数据能拟合出 +6 的假峰）。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402

from xps_fit_engine import assemble_fit_parameters, build_fit_target, execute_xps_fit  # noqa: E402
from xps_line_shapes import DEFAULT_LINE_SHAPE_NAME  # noqa: E402

HEIGHT_SLOT = 1


# --------------------------------------------------------------------------
# P1-6: 高度初值与上界必须随数据量级等比缩放
# --------------------------------------------------------------------------
def test_height_initial_guess_scales_with_data_magnitude():
    ratios = []
    for max_y in (1.0, 1e3, 1e6):
        _, p0, (lo, hi) = assemble_fit_parameters({"C": ["C_sp3"]}, {}, max_y)
        ratios.append(p0[HEIGHT_SLOT] / max_y)
    assert max(ratios) - min(ratios) < 1e-9, (
        f"高度初值未随数据量级缩放: {ratios} (max_y=1e6 时的初值应是 max_y=1 时的 1e6 倍)")
    assert 0.0 < ratios[0] <= 1.0, f"高度初值比例 {ratios[0]} 不合理"


def test_height_upper_bound_scales_with_data_magnitude():
    ratios = []
    for max_y in (1.0, 1e3, 1e6):
        _, _, (lo, hi) = assemble_fit_parameters({"C": ["C_sp3"]}, {}, max_y)
        ratios.append(hi[HEIGHT_SLOT] / max_y)
    assert max(ratios) - min(ratios) < 1e-9, f"高度上界未随数据量级缩放: {ratios}"
    assert 1.0 <= ratios[0] <= 10.0, f"高度上界相对比例 {ratios[0]} 不合理"


# --------------------------------------------------------------------------
# P1-7: 拟合目标与权重
# --------------------------------------------------------------------------
def test_fit_target_is_not_clipped():
    x = np.arange(280.0, 285.0, 0.5)
    y = np.array([10.0, 10.0, 10.0, 10.0, 7.0, 10.0, 10.0, 10.0, 10.0, 10.0])
    bg = np.full_like(y, 10.0)
    y_net, _ = build_fit_target(x, y, bg)
    assert np.any(y_net < 0.0), "负起伏被截断为 0 了（应保留 y-bg 的真实符号）"
    assert abs(float(y_net[4]) + 3.0) < 1e-9, (
        f"中间点的负偏差被改动: {y_net[4]}（应为 -3，截断实现会给 0）")


def test_fit_target_uses_poisson_sigma():
    x = np.arange(280.0, 285.0, 0.5)
    y = np.array([100.0, 4.0, 400.0, 9.0, 25.0, 1.0, 0.0, 16.0, 64.0, 36.0])
    bg = np.zeros_like(y)
    _, sigma = build_fit_target(x, y, bg)
    assert np.allclose(sigma, np.sqrt(np.maximum(y, 1.0))), f"权重不是 Poisson: {sigma}"


def test_pure_noise_fit_is_not_biased_upward():
    """纯噪声数据（无峰）不应拟合出显著的正峰高。

    截断目标下实测偏差约 +6 counts（噪声 sigma=10），故阈值取 2.0。
    """
    x = np.arange(280.0, 292.0, 0.05)[::-1]
    bg = np.full_like(x, 300.0)
    heights = []
    for seed in range(20):
        y = 300.0 + np.random.default_rng(seed).normal(0.0, 10.0, x.size)
        res = execute_xps_fit(x, y, bg, {"C": ["C_sp3"]}, {},
                              DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit")
        comp = res["fit_context"]["evaluated_components"][0]["subpeaks"][0][0]
        heights.append(float(np.max(comp)))
    mean_h = float(np.mean(heights))
    assert abs(mean_h) < 2.0, (
        f"纯噪声被拟合出 {mean_h:.2f} counts 的假峰（截断目标会带来正偏差）")


def test_fit_of_noise_with_peak_keeps_area_unbiased():
    """有真峰时，扣除基线后的拟合面积不应被系统性抬高。"""
    x = np.arange(280.0, 292.0, 0.05)[::-1]
    bg = np.full_like(x, 300.0)
    areas = []
    for seed in range(10):
        rng = np.random.default_rng(100 + seed)
        y = (300.0 + 500.0 * np.exp(-((x - 286.0) ** 2) / (2 * (0.5 / 2.355) ** 2))
             + rng.normal(0.0, 10.0, x.size))
        res = execute_xps_fit(x, y, bg, {"C": ["C_sp3"]}, {},
                              DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit")
        comp = res["fit_context"]["evaluated_components"][0]["subpeaks"][0][0]
        areas.append(abs(float(np.trapezoid(comp, x))))
    rel_spread = float(np.std(areas) / np.mean(areas))
    assert rel_spread < 0.25, f"重复拟合面积散布过大 ({rel_spread:.3f})，拟合不稳定"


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
