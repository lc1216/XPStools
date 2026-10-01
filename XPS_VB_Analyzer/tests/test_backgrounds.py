# -*- coding: utf-8 -*-
"""背景算法测试（P2: 线性背景按索引插值、Shirley 右端不收敛到端点）。

背景问题:
1. `compute_linear_bg` 用 `np.linspace(l, r, n)` 按**索引**插值，非等间距数据上背景不成直线；
2. 迭代 Shirley 的离散累加使最后一个点略高于右端点，端点值不严格等于锚点均值。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402

from xps_backgrounds import (  # noqa: E402
    calculate_background,
    compute_custom_anchored_shirley_bg,
    compute_iterative_shirley_bg,
    compute_linear_bg,
)


def _peak(x, pos=285.0, h=1000.0, fwhm=1.2):
    return h * np.exp(-((x - pos) ** 2) / (2.0 * (fwhm / 2.355) ** 2))


def _graded(x, pos=285.0, h=1000.0):
    """带能损台阶的谱: 高结合能端基线明显高于低结合能端 (两端必须有落差才有对比度)。"""
    return 300.0 + 3.0 * (x - float(np.min(x))) + _peak(x, pos, h)


def _ascending_edges(x, y, window):
    order = np.argsort(x)
    xs, ys = x[order], y[order]
    return float(np.mean(ys[:window])), float(np.mean(ys[-window:]))


# --------------------------------------------------------------------------
# 1. 线性背景必须按 x 插值
# --------------------------------------------------------------------------
def test_linear_background_is_a_straight_line_in_x():
    # 非等间距: 低结合能侧密集、高结合能侧稀疏
    x = np.concatenate([np.arange(280.0, 288.0, 0.05), np.arange(288.0, 292.0, 0.5)])
    x = x[::-1]
    y = _graded(x)
    assert abs(_ascending_edges(x, y, 7)[0] - _ascending_edges(x, y, 7)[1]) > 20.0, "测试数据两端无落差"
    bg = compute_linear_bg(x, y, window=7)
    order = np.argsort(x)
    xs, bs = x[order], bg[order]
    slope = (bs[-1] - bs[0]) / (xs[-1] - xs[0])
    predicted = bs[0] + slope * (xs - xs[0])
    assert np.allclose(bs, predicted, atol=1e-6), (
        f"线性背景在非等间距 x 上不是直线 (最大偏差 {np.max(np.abs(bs - predicted)):.4f})")


def test_linear_background_endpoints_match_edge_means():
    x = np.arange(280.0, 292.0, 0.1)[::-1]
    y = _graded(x)
    bg = compute_linear_bg(x, y, window=5)
    order = np.argsort(x)
    ys, bs = y[order], bg[order]
    assert abs(bs[-1] - np.mean(ys[-5:])) < 1e-6
    assert abs(bs[0] - np.mean(ys[:5])) < 1e-6


# --------------------------------------------------------------------------
# 2. Shirley 右端必须收敛到右端点均值
# --------------------------------------------------------------------------
def test_iterative_shirley_converges_to_both_endpoints():
    x = np.arange(280.0, 292.0, 0.05)[::-1]
    y = _graded(x)
    left, right = _ascending_edges(x, y, 7)
    assert abs(right - left) > 20.0, "测试数据两端无落差"
    bg = compute_iterative_shirley_bg(x, y, window=7)
    order = np.argsort(x)
    bs = bg[order]
    assert abs(bs[0] - left) < 0.05, f"左端 {bs[0]:.4f} != {left:.4f}"
    assert abs(bs[-1] - right) < 1e-6, f"右端未收敛到端点均值: {bs[-1]:.4f} vs {right:.4f}"


def test_shirley_background_stays_between_endpoints():
    x = np.arange(280.0, 292.0, 0.05)[::-1]
    y = _graded(x)
    bg = compute_iterative_shirley_bg(x, y, window=7)
    order = np.argsort(x)
    ys, bs = y[order], bg[order]
    lo, hi = min(np.mean(ys[:7]), np.mean(ys[-7:])), max(np.mean(ys[:7]), np.mean(ys[-7:]))
    assert bs.min() >= lo - 1e-6 and bs.max() <= hi + 1e-6
    assert np.all(np.diff(bs) * np.sign(hi - lo) >= -1e-6), "背景应单调走向另一端"


def test_anchored_shirley_passes_through_the_anchors():
    x = np.arange(280.0, 292.05, 0.05)[::-1]
    y = _graded(x)
    x_lo, x_mid, x_hi = float(np.min(x)), 285.0, float(np.max(x))
    anchors = [(x_lo, 100.0), (x_mid, 260.0), (x_hi, 320.0)]
    bg = compute_custom_anchored_shirley_bg(x, y, anchors)
    for ax, ay in anchors:
        idx = int(np.argmin(np.abs(x - ax)))
        assert abs(bg[idx] - ay) < 0.5, f"锚点 {ax} eV 处背景 {bg[idx]:.2f} != {ay}"


def test_anchored_segments_are_monotone_between_anchors():
    x = np.arange(280.0, 292.05, 0.05)[::-1]
    y = _graded(x)
    bg = compute_custom_anchored_shirley_bg(
        x, y, [(float(np.min(x)), 100.0), (285.0, 260.0), (float(np.max(x)), 320.0)])
    order = np.argsort(x)
    seg = bg[order][: len(x) // 2]
    assert np.all(np.diff(seg) >= -1e-6), "锚点之间的背景不应回折"


# --------------------------------------------------------------------------
# 3. 调度器
# --------------------------------------------------------------------------
def test_dispatcher_routes_modes_and_respects_offset():
    x = np.arange(280.0, 292.05, 0.05)[::-1]
    y = _graded(x)
    for mode in (0, 1, 2, 3, 7):
        bg = calculate_background(mode, x, y, window=7, bg_offset=25.0,
                                  anchors=[(float(np.min(x)), 100.0), (float(np.max(x)), 320.0)])
        assert bg.shape == y.shape
    base = calculate_background(3, x, y, window=7, bg_offset=0.0)
    shifted = calculate_background(3, x, y, window=7, bg_offset=25.0)
    assert np.allclose(shifted - base, 25.0)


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
