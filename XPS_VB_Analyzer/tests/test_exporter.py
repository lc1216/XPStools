# -*- coding: utf-8 -*-
"""导出通道解析测试（P1-8 + P2 的 trapz 默认值）。

背景 bug: 处理函数用 `selected_filter.startswith(type_name.split(" ")[0])` 匹配，
而第 1 项与第 5 项的过滤器都以 "TXT" 开头，于是"TXT 制表符数据矩阵"永远命中
"TXT 综合物理参数报告"，该导出格式实际不可达。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.join(os.path.abspath(__file__))))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402

import xps_exporter  # noqa: E402
from xps_exporter import generate_detailed_report, resolve_export_handler  # noqa: E402
from xps_line_shapes import symmetric_pseudo_voigt as PV  # noqa: E402

_WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SEQ = [0]
_X = np.arange(280.0, 292.0, 0.1)[::-1]


def _context():
    y = PV(_X, 284.8, 1000.0, 1.2)
    bg = np.full_like(_X, 300.0)
    total = y + bg
    residuals = np.zeros_like(_X)
    headers = ["Binding_Energy_eV", "Raw_Intensity", "Background", "Total_Fit", "Residuals", "C_C_sp3"]
    return {
        "x": _X, "charge_shift": 0.0, "line_shape": "PV", "bg_mode": "linear",
        "quant_report": "(定量略)",
        "export_headers": headers,
        "export_columns": [_X, total, bg, total, residuals, y],
        "evaluated_components": [{
            "sym": "C", "key": "C_sp3", "type": "singlet",
            "spec": {"name": "sp3 C-C", "color": ('#2563eb', '#60a5fa')},
            "subpeaks": [(y, "", '#2563eb', '#60a5fa', 284.8)],
        }],
    }


def _path(ext):
    _SEQ[0] += 1
    return os.path.join(_WORKSPACE, f"_test_export_{os.getpid()}_{_SEQ[0]}{ext}")


def _resolve_and_write(selected_filter, ext):
    path = _path(ext)
    try:
        handler = resolve_export_handler(selected_filter, path)
        handler(_context(), path)
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    finally:
        if os.path.exists(path):
            os.remove(path)


# --------------------------------------------------------------------------
# 1. 过滤器 → 处理函数 的精确映射
# --------------------------------------------------------------------------
def test_tab_matrix_export_is_reachable_and_uses_tabs():
    text = _resolve_and_write("TXT 制表符数据矩阵 (*.txt)", ".txt")
    first = text.splitlines()[0]
    assert "\t" in first, f"制表符矩阵导出未使用 tab 分隔: {first!r}"
    assert "Binding_Energy_eV" in first, first
    assert "XPS 光电子能谱" not in text, "选错成了物理报告导出"


def test_report_export_still_writes_the_report():
    text = _resolve_and_write("TXT 综合物理参数与定量报告 (*.txt)", ".txt")
    assert "XPS" in text and "Binding_Energy_eV" not in text.splitlines()[0]


def test_csv_matrix_export_uses_commas():
    text = _resolve_and_write("CSV 曲线数据矩阵 (*.csv)", ".csv")
    first = text.splitlines()[0]
    assert "," in first and "\t" not in first, first


def test_bundle_filter_maps_to_bundle_handler():
    base = _path(".csv")
    root, _ = os.path.splitext(base)
    created = []
    try:
        handler = resolve_export_handler("打包导出 (数据CSV + 物理报告TXT) (*.csv)", base)
        handler(_context(), base)
        created = [root + "_data.csv", root + "_physical_report.txt"]
        assert all(os.path.exists(p) for p in created), "打包导出未生成两个文件"
    finally:
        for p in created + [base, root + "_data.csv", root + "_physical_report.txt"]:
            if os.path.exists(p):
                os.remove(p)


def test_unknown_filter_falls_back_by_extension():
    assert "XPS" in _resolve_and_write("", ".txt")          # txt → 报告
    assert "," in _resolve_and_write("", ".csv").splitlines()[0]   # 其他 → CSV 矩阵


# --------------------------------------------------------------------------
# 2. 报告生成不依赖调用方提供 trapz（P2: 避免急切求值 np.trapz）
# --------------------------------------------------------------------------
def test_report_generation_without_trapz_in_context():
    report = generate_detailed_report(_context())
    assert "Binding" in report or "峰" in report
    assert len(report) > 50


def test_report_generation_with_explicit_trapz_still_works():
    ctx = _context()
    ctx["trapz_func"] = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    assert len(generate_detailed_report(ctx)) > 50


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
