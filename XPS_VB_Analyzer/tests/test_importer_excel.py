# -*- coding: utf-8 -*-
"""Excel 导入路径的分块一致性测试（P0-2 的 .xlsx 侧）。

契约与文本路径相同: 共享结合能列里若含两个能区（中间有大跳变），必须拆成多个数据集，
不能焊成一个；单能区工作表的行为保持不变；两张工作表都要能读出且名称唯一。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402

from xps_importer import import_datasets_from_file  # noqa: E402

_WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C_X = [round(290.0 - i * 0.1, 2) for i in range(8)]
O_X = [round(530.0 - i * 0.1, 2) for i in range(8)]
_SEQ = [0]


def _write_xlsx(path, sheets):
    import openpyxl
    wb = openpyxl.Workbook()
    for idx, (name, rows) in enumerate(sheets.items()):
        ws = wb.active if idx == 0 else wb.create_sheet()
        ws.title = name
        for row in rows:
            ws.append(row)
    wb.save(path)


def _new_path():
    _SEQ[0] += 1
    return os.path.join(_WORKSPACE, f"_test_import_{os.getpid()}_{_SEQ[0]}.xlsx")


def _with_xlsx(sheets, fn):
    path = _new_path()
    try:
        _write_xlsx(path, sheets)
        return fn(path)
    finally:
        if os.path.exists(path):
            os.remove(path)


def test_excel_shared_be_column_with_energy_gap_is_split():
    rows = [["Binding Energy (eV)", "Counts"]]
    rows += [[x, 100.0 + i * 5] for i, x in enumerate(C_X)]
    rows += [[x, 400.0 + i * 7] for i, x in enumerate(O_X)]

    datasets = _with_xlsx({"Sheet1": rows}, import_datasets_from_file)
    assert len(datasets) == 2, f"期望 2 个数据集，实际 {len(datasets)}: {[d['name'] for d in datasets]}"
    spans = sorted((float(d["x"].min()), float(d["x"].max())) for d in datasets)
    assert spans[0][0] > 288.0 and spans[0][1] < 291.0, f"第一段能区不对: {spans[0]}"
    assert spans[1][0] > 528.0 and spans[1][1] < 531.0, f"第二段能区不对: {spans[1]}"
    for d in datasets:
        assert d["x"].max() - d["x"].min() < 10.0, f"{d['name']} 仍跨能区"


def test_excel_single_region_sheet_still_yields_one_dataset():
    rows = [["Binding Energy (eV)", "Counts"]]
    rows += [[x, 100.0 + i * 5] for i, x in enumerate(C_X)]

    datasets = _with_xlsx({"Sheet1": rows}, import_datasets_from_file)
    assert len(datasets) == 1, f"单能区被误拆: {[d['name'] for d in datasets]}"
    assert len(datasets[0]["x"]) == len(C_X)
    assert "Counts" in datasets[0]["name"]


def test_excel_two_sheets_are_both_read_with_unique_names():
    c_rows = [["Binding Energy (eV)", "Counts"]] + [[x, 100.0 + i] for i, x in enumerate(C_X)]
    o_rows = [["Binding Energy (eV)", "Counts"]] + [[x, 400.0 + i] for i, x in enumerate(O_X)]

    datasets = _with_xlsx({"C1s": c_rows, "O1s": o_rows}, import_datasets_from_file)
    assert len(datasets) == 2, f"期望 2 个数据集，实际 {len(datasets)}"
    names = [d["name"] for d in datasets]
    assert len(set(names)) == 2, f"数据集重名: {names}"
    assert any("C1s" in n for n in names) and any("O1s" in n for n in names), names


def test_excel_multi_be_blocks_support_gap_splitting():
    """多结合能列表格: 第二块的结合能列含跳变时，该块应被拆开。"""
    rows = [["Binding Energy (eV)", "Raw", "Binding Energy (eV)", "M-Cl"]]
    for i, x in enumerate(C_X):
        rows.append([x, 100.0 + i, C_X[i], 10.0 + i])
    for i, x in enumerate(O_X):
        rows.append([None, None, x, 400.0 + i])

    datasets = _with_xlsx({"Sheet1": rows}, import_datasets_from_file)
    assert len(datasets) == 3, f"1 段 + 2 段 = 3 个数据集，实际 {len(datasets)}: {[d['name'] for d in datasets]}"


def test_excel_file_is_released_after_import():
    """导入后必须释放文件句柄，否则 Windows 下该 .xlsx 无法被删除/覆盖。"""
    path = _new_path()
    _write_xlsx(path, {"Sheet1": [["Binding Energy (eV)", "Counts"]]
                       + [[x, 100.0 + i] for i, x in enumerate(C_X)]})
    try:
        datasets = import_datasets_from_file(path)
        assert len(datasets) == 1
        os.remove(path)                       # 句柄未释放时这里会抛 PermissionError
        assert not os.path.exists(path)
    finally:
        if os.path.exists(path):
            os.remove(path)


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
