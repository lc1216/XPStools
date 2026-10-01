"""
xps_database/loader.py - 元素规范数据加载器（JSON 为唯一真源）

职责:
    1. 读取 xps_database/data/elements/*.json 与 data/rsf.json；
    2. 结构校验（Python 内置检查；装了 jsonschema 时再按 schema/element.schema.json 严格校验）；
    3. 语义校验（复用 validate.validate_database：未知 type、缺必需参数、父峰不存在、区间不匹配…）；
    4. 冻结成只读结构后交给引擎与 UI。

任何一步失败都抛 DatabaseError 并附上问题清单 —— 数据问题必须在启动时就暴露，
而不是等到某个物种在拟合里静默退化成单峰。
"""
import json
import os
from types import MappingProxyType

from .registry import SPECIES_TYPES, required_params

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
ELEMENTS_DIR = os.path.join(DATA_DIR, "elements")
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "schema", "element.schema.json")


class DatabaseError(RuntimeError):
    """元素库加载/校验失败。"""


_TUPLE_FIELDS = ("grid_pos", "color", "color_mult", "branching_ratio_bounds")


def _normalize_spec(spec):
    """
    JSON 没有元组，而旧代码把 grid_pos / color 当元组用（例如作为 dict 键）。

    在这里一次性把语义为元组的字段归一化，其余代码无需感知数据格式变化。
    """
    normalized = dict(spec)
    for field in _TUPLE_FIELDS:
        value = normalized.get(field)
        if isinstance(value, list):
            normalized[field] = tuple(tuple(v) if isinstance(v, list) else v for v in value)
    peaks = normalized.get("multiplet_peaks")
    if isinstance(peaks, list):
        normalized["multiplet_peaks"] = tuple(
            tuple(line) if isinstance(line, list) else line for line in peaks)
    return normalized


class ElementModule:
    """与旧版 elements/<sym>.py 模块同形的只读容器（调用方无需改动）。"""

    __slots__ = ("ELEMENT_SYMBOL", "ELEMENT_NAME", "DEFAULT_RANGE", "SPECIES_DEFINITIONS",
                 "notes", "__source__")

    def __init__(self, symbol, name, default_range, species, source=None, notes=""):
        self.ELEMENT_SYMBOL = symbol
        self.ELEMENT_NAME = name
        self.DEFAULT_RANGE = tuple(default_range)
        self.SPECIES_DEFINITIONS = MappingProxyType(
            {key: _normalize_spec(spec) for key, spec in species.items()})
        self.notes = notes or ""
        self.__source__ = source

    def __repr__(self):
        return f"<ElementModule {self.ELEMENT_SYMBOL} species={len(self.SPECIES_DEFINITIONS)}>"


def _check_structure(payload, path):
    """内置结构检查（不依赖第三方库）。返回问题列表。"""
    problems = []
    for field in ("symbol", "name", "default_range", "species"):
        if field not in payload:
            problems.append(f"{path}: 缺少字段 '{field}'")
    if problems:
        return problems

    if not isinstance(payload["default_range"], (list, tuple)) or len(payload["default_range"]) != 2:
        problems.append(f"{path}: default_range 必须是长度为 2 的数组")

    for key, spec in payload["species"].items():
        tag = f"{path}:{key}"
        if not isinstance(spec, dict):
            problems.append(f"{tag} 物种定义必须是对象")
            continue
        for field in ("name", "type", "params", "grid_pos", "color"):
            if field not in spec:
                problems.append(f"{tag} 缺少字段 '{field}'")
        type_name = spec.get("type")
        if type_name not in SPECIES_TYPES:
            problems.append(f"{tag} 未注册的 type '{type_name}'")
        else:
            ids = [p.get("id") for p in spec.get("params", [])]
            for required in required_params(type_name):
                if required not in ids:
                    problems.append(f"{tag} type '{type_name}' 缺少必需参数 '{required}'")
        for p in spec.get("params", []):
            missing = [f for f in ("id", "label", "val", "min", "max") if f not in p]
            if missing:
                problems.append(f"{tag} 参数缺少字段 {missing}")
    return problems


def _check_with_jsonschema(payload, path):
    """装了 jsonschema 时按 schema 文件严格校验（字段名写错、额外字段都会被抓到）。"""
    try:
        import jsonschema
    except ImportError:
        return []
    with open(SCHEMA_PATH, encoding="utf-8") as fh:
        schema = json.load(fh)
    validator = jsonschema.Draft202012Validator(schema)
    return [f"{path}: {e.json_path} {e.message}" for e in validator.iter_errors(payload)]


def load_elements(data_dir=None, strict_schema=True):
    """
    加载全部元素规范。

    strict_schema=True 且环境里装了 jsonschema 时，额外执行 JSON Schema 校验。
    """
    elem_dir = os.path.join(data_dir, "elements") if data_dir else ELEMENTS_DIR
    if not os.path.isdir(elem_dir):
        raise DatabaseError(f"元素数据目录不存在: {elem_dir}")

    modules = {}
    problems = []
    for fn in sorted(os.listdir(elem_dir)):
        if not fn.endswith(".json"):
            continue
        path = os.path.join(elem_dir, fn)
        try:
            with open(path, encoding="utf-8") as fh:
                payload = json.load(fh)
        except json.JSONDecodeError as exc:
            problems.append(f"{fn}: JSON 解析失败 ({exc})")
            continue

        problems.extend(_check_structure(payload, fn))
        if strict_schema:
            problems.extend(_check_with_jsonschema(payload, fn))
        if problems:
            continue

        sym = payload["symbol"]
        if fn != f"{sym}.json":
            problems.append(f"{fn}: 文件名应与元素符号一致 ({sym}.json)")
            continue
        if sym in modules:
            problems.append(f"{fn}: 元素符号重复 ({sym})")
            continue
        modules[sym] = ElementModule(sym, payload["name"], payload["default_range"],
                                     payload["species"], source=fn,
                                     notes=payload.get("notes", ""))

    if problems:
        raise DatabaseError("元素数据校验未通过:\n  " + "\n  ".join(problems))

    # 语义校验（未知 type / 缺参数 / 父峰不存在 / 参数越界 / 区间不匹配 …）
    from .validate import validate_database
    rsf = load_rsf(data_dir=data_dir)
    errors, _warnings = validate_database(modules=modules, supported_types=None, rsf=rsf)
    if errors:
        raise DatabaseError("元素数据语义校验未通过:\n  " + "\n  ".join(errors))

    return modules


def load_rsf(data_dir=None):
    """
    读取灵敏度因子并返回**元素级**视图 {sym: 值}（供校验器与旧调用方使用）。

    需要按谱线的完整表时用 xps_database.rsf.load_rsf_table()。
    """
    from .rsf import load_rsf_table
    return load_rsf_table(data_dir=data_dir).as_element_dict()


__all__ = ["DatabaseError", "ElementModule", "load_elements", "load_rsf",
           "DATA_DIR", "ELEMENTS_DIR", "SCHEMA_PATH"]
