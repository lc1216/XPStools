# -*- coding: utf-8 -*-
"""文本导入的编码识别测试（P1-4）。

背景 bug: 编码尝试顺序为 utf-8 → gbk → latin1 → utf-16，而 latin1 对任意字节都"成功"，
于是 UTF-16 / 带 BOM 的文件被 latin1 解成乱码，所有行都解析不出数字，
最终**静默返回 0 个数据集**（用户只看到"解析失败"，毫无线索）。
"""
import codecs
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

from xps_importer import import_datasets_from_file  # noqa: E402

_WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SEQ = [0]
ROWS = "\n".join(f"{290.0 - i * 0.1:.1f}\t{100 + i * 3}" for i in range(10))
BODY = "Binding Energy (eV)\tCounts\n" + ROWS + "\n"


def _path():
    _SEQ[0] += 1
    return os.path.join(_WORKSPACE, f"_test_enc_{os.getpid()}_{_SEQ[0]}.txt")


def _parse_bytes(raw, name="enc"):
    path = _path()
    try:
        with open(path, "wb") as fh:
            fh.write(raw)
        return import_datasets_from_file(path)
    finally:
        if os.path.exists(path):
            os.remove(path)


# --------------------------------------------------------------------------
# 1. 各种真实编码都必须能读出来
# --------------------------------------------------------------------------
def test_utf16_le_with_bom_is_parsed():
    datasets = _parse_bytes(codecs.BOM_UTF16_LE + BODY.encode("utf-16-le"))
    assert len(datasets) == 1, f"UTF-16LE 解析出 {len(datasets)} 个数据集"
    assert len(datasets[0]["x"]) == 10
    assert abs(float(datasets[0]["x"].max()) - 290.0) < 1e-6


def test_utf16_be_with_bom_is_parsed():
    datasets = _parse_bytes(codecs.BOM_UTF16_BE + BODY.encode("utf-16-be"))
    assert len(datasets) == 1, f"UTF-16BE 解析出 {len(datasets)} 个数据集"
    assert abs(float(datasets[0]["x"].max()) - 290.0) < 1e-6


def test_utf8_with_bom_keeps_the_first_data_row():
    datasets = _parse_bytes(codecs.BOM_UTF8 + BODY.encode("utf-8"))
    assert len(datasets) == 1
    assert len(datasets[0]["x"]) == 10, "带 BOM 时首行数据被当成表头吃掉了"


def test_gbk_with_chinese_header_is_parsed():
    text = "结合能 (eV)\t强度\n" + ROWS + "\n"
    datasets = _parse_bytes(text.encode("gbk"))
    assert len(datasets) == 1, f"GBK 解析出 {len(datasets)} 个数据集"
    assert len(datasets[0]["x"]) == 10


def test_plain_utf8_and_latin1_are_still_supported():
    for enc in ("utf-8", "latin1"):
        datasets = _parse_bytes(BODY.encode(enc))
        assert len(datasets) == 1, f"{enc} 解析失败"


# --------------------------------------------------------------------------
# 2. 真的解析不了时必须报出明确原因，而不是静默返回空
# --------------------------------------------------------------------------
def test_binary_garbage_raises_a_clear_error():
    raw = bytes(range(256)) * 4
    try:
        datasets = _parse_bytes(raw)
    except ValueError as exc:
        message = str(exc)
        assert "编码" in message or "数值" in message, f"异常信息不明确: {message}"
        assert len(message) > 15
        return
    raise AssertionError(f"二进制垃圾文件未报错，返回了 {len(datasets)} 个数据集")


def test_metadata_only_file_does_not_silently_return_nothing():
    raw = ("XPS Experiment Report\nOperator: nobody\n"
           "Dwell time: 100 ms\nSweeps: 5\n").encode("utf-8")
    try:
        datasets = _parse_bytes(raw)
    except ValueError as exc:
        assert "数值" in str(exc) or "编码" in str(exc)
        return
    raise AssertionError(f"纯元数据文件未报错，返回了 {len(datasets)} 个数据集")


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
