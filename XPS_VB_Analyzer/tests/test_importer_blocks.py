# -*- coding: utf-8 -*-
"""文本/矩阵导入的分块回归测试（P0-2）。

背景 bug: 解析器只在遇到 "Dataset/Region/[Region/Block/Spectrum:" 标签行时才提交上一数据块；
遇到**表头行**只更新列名并 continue，于是"表头分隔的两个数据块"被拼成一个数据集
(实测: 一个 290~288 eV 的块 + 一个 530~528 eV 的块 → 1 个 288~530 eV、6 点的数据集)。

契约:
1. 表头行同时是数据块边界：新的表头必须提交上一块；
2. 没有表头的纯数字串，若两段能区之间存在巨大跳变，也要按断点拆分；
3. 正常的单能区扫描（含乱序/重复点等小抖动）绝不能被误拆；
4. 拆出来的数据集名称必须互不相同（便于在下拉框里区分）。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402

from xps_importer import (  # noqa: E402
    import_datasets_from_clipboard,
    parse_delimited_matrix,
    parse_instrument_text_stream,
    split_discontinuous_series,
)


def _rows(vals):
    return "\n".join(f"{x}\t{y}" for x, y in vals)


C_BLOCK = [(290.0 - i * 0.1, 100.0 + i * 7) for i in range(8)]     # 290.0 → 289.3
O_BLOCK = [(530.0 - i * 0.1, 400.0 + i * 11) for i in range(8)]    # 530.0 → 529.3


# --------------------------------------------------------------------------
# 1. 表头行 = 块边界
# --------------------------------------------------------------------------
def test_header_separated_blocks_become_two_datasets():
    text = (f"Binding Energy (eV)\tCounts\n{_rows(C_BLOCK)}\n\n"
            f"Binding Energy (eV)\tCounts\n{_rows(O_BLOCK)}\n")
    datasets = parse_instrument_text_stream(text, "双块")
    assert len(datasets) == 2, f"期望 2 个数据集，实际 {len(datasets)}: {[d['name'] for d in datasets]}"
    ranges = sorted((float(d["x"].min()), float(d["x"].max())) for d in datasets)
    assert ranges[0][0] > 280.0 and ranges[0][1] < 292.0, f"第一段能区不对: {ranges[0]}"
    assert ranges[1][0] > 525.0 and ranges[1][1] < 532.0, f"第二段能区不对: {ranges[1]}"
    for d in datasets:
        assert len(d["x"]) == len(C_BLOCK), f"{d['name']} 点数被污染: {len(d['x'])}"
    # 被焊接时的特征: 单个数据集跨越 288~530 eV
    assert not any(d["x"].max() - d["x"].min() > 200.0 for d in datasets), "两个能区仍被焊在一起"


def test_repeated_block_names_are_unique():
    text = (f"Binding Energy (eV)\tCounts\n{_rows(C_BLOCK)}\n"
            f"Binding Energy (eV)\tCounts\n{_rows(O_BLOCK)}\n")
    datasets = parse_instrument_text_stream(text, "同名")
    assert len(datasets) == 2, f"期望 2 个数据集，实际 {len(datasets)}: {[d['name'] for d in datasets]}"
    names = [d["name"] for d in datasets]
    assert len(set(names)) == 2, f"数据集重名: {names}"


def test_blank_lines_inside_one_block_do_not_split_it():
    rows = "\n".join(
        f"{290.0 - i * 0.1:.1f}\t{100.0 + i}"
        + ("\n" if i == 3 else "")
        for i in range(10))
    text = f"Binding Energy (eV)\tCounts\n{rows}\n"
    datasets = parse_instrument_text_stream(text, "单块")
    assert len(datasets) == 1, f"块内空行不应拆分: {[d['name'] for d in datasets]}"
    assert len(datasets[0]["x"]) == 10


def test_single_block_with_header_is_unchanged():
    text = f"Binding Energy (eV)\tCounts\n{_rows(C_BLOCK)}\n"
    datasets = parse_instrument_text_stream(text, "单块")
    assert len(datasets) == 1
    assert datasets[0]["name"] == "单块"
    assert len(datasets[0]["x"]) == len(C_BLOCK)


# --------------------------------------------------------------------------
# 2. 无表头的纯数字串: 按能区跳变拆分
# --------------------------------------------------------------------------
def test_headerless_concatenated_blocks_are_split_on_energy_jump():
    text = _rows(C_BLOCK + O_BLOCK) + "\n"
    datasets = parse_instrument_text_stream(text, "无表头双块")
    assert len(datasets) == 2, f"期望 2 个数据集，实际 {len(datasets)}: {[d['name'] for d in datasets]}"
    for d in datasets:
        assert d["x"].max() - d["x"].min() < 10.0, f"{d['name']} 仍跨能区: {d['x'].min()}~{d['x'].max()}"


def test_matrix_path_also_splits_on_energy_jump():
    """Excel/CSV 走的共享 X 矩阵通道同样不能把两个能区焊在一起。"""
    x = np.array([v[0] for v in C_BLOCK + O_BLOCK])
    y1 = np.array([v[1] for v in C_BLOCK + O_BLOCK])
    y2 = y1 * 2.0
    datasets = parse_delimited_matrix(np.column_stack([x, y1, y2]), "矩阵")
    assert len(datasets) == 4, f"2 个通道 × 2 段 = 4 个数据集，实际 {len(datasets)}"


# --------------------------------------------------------------------------
# 3. 不得误拆
# --------------------------------------------------------------------------
def test_single_descending_scan_is_not_split():
    x = np.arange(300.0, 280.0, -0.05)
    y = np.exp(-((x - 285.0) ** 2) / 2.0) * 1000.0
    assert len(split_discontinuous_series(x, y)) == 1


def test_single_ascending_scan_is_not_split():
    x = np.arange(280.0, 300.0, 0.05)
    y = np.exp(-((x - 285.0) ** 2) / 2.0) * 1000.0
    assert len(split_discontinuous_series(x, y)) == 1


def test_duplicate_and_jittered_points_are_not_split():
    x = np.concatenate([np.arange(290.0, 288.0, -0.1), [288.0, 288.0],
                        np.arange(287.9, 286.0, -0.1)])
    y = np.linspace(100.0, 900.0, x.size)
    assert len(split_discontinuous_series(x, y)) == 1


def test_coarse_survey_scan_is_not_split():
    x = np.arange(1200.0, 0.0, -1.0)          # 1 eV 步长全谱
    y = np.linspace(5000.0, 100.0, x.size)
    assert len(split_discontinuous_series(x, y)) == 1


def test_two_regions_with_shared_boundary_stay_one_dataset():
    """两段直接相连（无空隙跳变）时应保持为一个数据集，不做无依据的拆分。"""
    x = np.concatenate([np.arange(300.0, 290.0, -0.05), np.arange(290.0, 280.0, -0.05)])
    y = np.linspace(100.0, 900.0, x.size)
    assert len(split_discontinuous_series(x, y)) == 1


# --------------------------------------------------------------------------
# 4. 剪贴板入口走同一套逻辑
# --------------------------------------------------------------------------
def test_clipboard_entry_also_splits_blocks():
    text = (f"Binding Energy (eV)\tCounts\n{_rows(C_BLOCK)}\n"
            f"Binding Energy (eV)\tCounts\n{_rows(O_BLOCK)}\n")
    datasets = import_datasets_from_clipboard(text)
    assert len(datasets) == 2, f"剪贴板入口仍被焊在一起: {[d['name'] for d in datasets]}"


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
