# -*- coding: utf-8 -*-
"""元素数据库契约自检测试（Q1-A: 单一真源 + 自检）。

被这一层拦住的事故类型（都曾真实发生）:
- 物种声明的 type 在引擎里没有算子 → 静默退化为单峰（113/246 物种曾如此）；
- 卫星峰没声明/声明错 parent_key → 父峰绑定漂移；
- 物种必需参数缺失 → 装配期 TypeError 或拟合结果错；
- DEFAULT_RANGE 不覆盖本模块物种 → 选到该物种后窗口错位、区间内无数据；
- grid_pos 重复 → 周期表对话框里两个勾选框互相覆盖；
- 缺 RSF → 定量用 1.0 兜底，元素比例静默错误。

本文件同时是"为什么需要校验器"的证据：每条校验都有一个反向注入缺陷的用例。
"""
import os
import sys
import types

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

from xps_database import ALL_ELEMENT_MODULES  # noqa: E402
from xps_database.quantification import DEFAULT_RSF  # noqa: E402
from xps_database.registry import (  # noqa: E402
    SPECIES_TYPES,
    is_couplable,
    n_params_for,
    required_params,
)
from xps_database.validate import validate_database  # noqa: E402
from xps_fit_engine import SUPPORTED_SPECIES_TYPES  # noqa: E402


def _spec(**over):
    """一个最小合法物种定义，按需覆盖字段。"""
    spec = {
        "name": "X", "grid_pos": (0, 0), "type": "singlet", "category": "X_state",
        "color": ('#111111', '#222222'),
        "params": [
            {"id": "pos", "label": "pos", "val": 100.0, "min": 99.0, "max": 101.0},
            {"id": "fwhm", "label": "fwhm", "val": 1.0, "min": 0.5, "max": 2.0},
        ],
    }
    spec.update(over)
    return spec


def _module(symbol, species, default_range=(95.0, 105.0)):
    return types.SimpleNamespace(ELEMENT_SYMBOL=symbol, ELEMENT_NAME=symbol,
                                 DEFAULT_RANGE=default_range, SPECIES_DEFINITIONS=species)


def _validate(modules, rsf=None):
    return validate_database(modules=modules, supported_types=SUPPORTED_SPECIES_TYPES,
                             rsf=rsf if rsf is not None else {"Xx": 1.0})


# --------------------------------------------------------------------------
# 1. 注册表本身
# --------------------------------------------------------------------------
def test_registry_covers_every_type_used_by_the_database():
    used = {spec["type"] for mod in ALL_ELEMENT_MODULES.values()
            for spec in mod.SPECIES_DEFINITIONS.values()}
    missing = used - set(SPECIES_TYPES)
    assert not missing, f"数据库用到但未注册的 type: {sorted(missing)}"


def test_engine_supports_every_database_type():
    used = {spec["type"] for mod in ALL_ELEMENT_MODULES.values()
            for spec in mod.SPECIES_DEFINITIONS.values()}
    unsupported = used - set(SUPPORTED_SPECIES_TYPES)
    assert not unsupported, f"引擎没有算子的 type: {sorted(unsupported)}"


def test_unknown_type_raises_instead_of_defaulting():
    try:
        n_params_for("totally_unknown_type")
    except KeyError:
        return
    raise AssertionError("未知 type 应抛 KeyError，而不是静默退化 (旧实现 .get(type, 3))")


def test_required_params_match_the_engine_layout():
    assert required_params("doublet_p") == ("pos", "fwhm", "split", "fwhm_fac")
    assert required_params("fe3_mult") == ("pos", "fwhm", "mult_shift", "mult_ratio", "split")
    assert n_params_for("fe3_mult") == 6
    assert is_couplable("satellite_p") and not is_couplable("doublet_d")


# --------------------------------------------------------------------------
# 2. 真实数据库必须干净
# --------------------------------------------------------------------------
def test_real_database_passes_validation():
    errors, warnings = validate_database(modules=ALL_ELEMENT_MODULES,
                                        supported_types=SUPPORTED_SPECIES_TYPES,
                                        rsf=DEFAULT_RSF)
    assert not errors, "真实数据库存在契约错误:\n  " + "\n  ".join(errors)
    assert not warnings, "真实数据库存在可疑数据:\n  " + "\n  ".join(warnings)


# --------------------------------------------------------------------------
# 3. 反向注入: 每类校验都必须真的抓得住
# --------------------------------------------------------------------------
def test_validator_catches_unknown_type():
    errors, _ = _validate({"Xx": _module("Xx", {"a": _spec()})})
    assert not errors, f"最小合法模块不应报错: {errors}"
    errors, _ = _validate({"Xx": _module("Xx", {"a": _spec(type="no_such_type")})})
    assert any("type" in e for e in errors), errors


def test_validator_catches_type_without_engine_operator():
    errors, _ = _validate({"Xx": _module("Xx", {"a": _spec(type="doublet_d_cs")})})
    assert any("算子" in e or "支持" in e for e in errors), errors


def test_validator_catches_missing_required_param():
    broken = _spec(type="doublet_d")           # 缺 split
    errors, _ = _validate({"Xx": _module("Xx", {"a": broken}, (95.0, 110.0))})
    assert any("split" in e for e in errors), errors


def test_validator_catches_dangling_parent_key():
    broken = _spec(type="satellite_single", parent_key="not_there")
    errors, _ = _validate({"Xx": _module("Xx", {"a": broken})})
    assert any("parent_key" in e for e in errors), errors


def test_validator_catches_range_not_covering_species():
    """单一能区模块的区间与物种完全不相交时应报可疑。

    定为 warning 而非 error：窗口会由 ranges.py 按物种重新解析，不会静默出错，
    但 DEFAULT_RANGE 与物种不匹配是明确的数据气味，必须被看见。
    """
    errors, warnings = _validate({"Xx": _module("Xx", {"a": _spec()}, (200.0, 210.0))})
    assert any("DEFAULT_RANGE" in m for m in errors + warnings), (errors, warnings)


def test_validator_catches_duplicate_grid_pos():
    species = {"a": _spec(), "b": _spec(name="Y")}
    errors, _ = _validate({"Xx": _module("Xx", species)})
    assert any("grid_pos" in e for e in errors), errors


def test_validator_catches_missing_rsf():
    errors, warnings = _validate({"Xx": _module("Xx", {"a": _spec()})}, rsf={})
    assert any("RSF" in w or "RSF" in e for w in warnings + errors), (errors, warnings)


def test_validator_catches_param_value_out_of_bounds():
    broken = _spec(params=[{"id": "pos", "label": "pos", "val": 500.0, "min": 99.0, "max": 101.0},
                           {"id": "fwhm", "label": "fwhm", "val": 1.0, "min": 0.5, "max": 2.0}])
    errors, warnings = _validate({"Xx": _module("Xx", {"a": broken})})
    assert any("初值" in m for m in errors + warnings), (errors, warnings)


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
