# -*- coding: utf-8 -*-
"""元素数据完整性与归档快照测试。

背景: 数据已从 xps_database/elements/*.py 迁移到 data/elements/*.json（JSON 为唯一真源），
迁移期的"与旧 .py 往返等价"证据已完成使命，随之替换为**归档快照**：

1. data/manifest.json 记录当时每个元素有哪些物种 key —— 无意的增删/改名会被点名报出，
   有意变更则运行 `python tools/update_data_manifest.py` 并 review diff；
2. 旧的 elements/ 目录不得复活（保证只有一个真源）；
3. JSON Schema 与内置结构检查必须真的在起作用（不是摆设）；
4. 装载器返回只读结构，RSF 的 JSON 与内置兜底表不允许漂移。
"""
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MPLBACKEND", "Agg")

from xps_database import ALL_ELEMENT_MODULES, RSF_FACTORS  # noqa: E402
from xps_database.loader import (  # noqa: E402
    DATA_DIR,
    ELEMENTS_DIR,
    SCHEMA_PATH,
    _check_structure,
    _check_with_jsonschema,
    load_rsf,
)
from xps_database.rsf import load_rsf_table  # noqa: E402
from xps_database.quantification import DEFAULT_RSF  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(DATA_DIR, "manifest.json")
LEGACY_DIR = os.path.join(ROOT, "xps_database", "elements")


# --------------------------------------------------------------------------
# 1. 归档快照
# --------------------------------------------------------------------------
def test_manifest_matches_the_loaded_database():
    with open(MANIFEST, encoding="utf-8") as fh:
        manifest = json.load(fh)

    problems = []
    for sym, keys in sorted(manifest["elements"].items()):
        mod = ALL_ELEMENT_MODULES.get(sym)
        if mod is None:
            problems.append(f"[{sym}] 清单里有该元素，但数据目录里已不存在")
            continue
        current = set(mod.SPECIES_DEFINITIONS)
        expected = set(keys)
        for key in sorted(expected - current):
            problems.append(f"[{sym}/{key}] 快照里有，但现在缺失（被删除或改名？）")
        for key in sorted(current - expected):
            problems.append(f"[{sym}/{key}] 新增的物种（有意变更请更新 manifest）")

    for sym in sorted(set(ALL_ELEMENT_MODULES) - set(manifest["elements"])):
        problems.append(f"[{sym}] 新增的元素（有意变更请更新 manifest）")

    assert not problems, "数据与归档快照不一致:\n  " + "\n  ".join(problems[:20])


def test_species_and_element_totals_are_frozen():
    total = sum(len(m.SPECIES_DEFINITIONS) for m in ALL_ELEMENT_MODULES.values())
    assert len(ALL_ELEMENT_MODULES) == 78, f"元素数变为 {len(ALL_ELEMENT_MODULES)}"
    assert total == 246, f"物种总数变为 {total}（有意变更请更新 manifest 与这里的期望值）"


def test_legacy_python_element_modules_are_gone():
    """唯一真源: 旧的 elements/*.py 不得复活，否则两份数据会漂移。"""
    assert not os.path.isdir(LEGACY_DIR), (
        f"{os.path.relpath(LEGACY_DIR, ROOT)} 仍存在 —— 数据真源只能是 data/elements/*.json")
    assert os.path.isdir(ELEMENTS_DIR), f"数据目录缺失: {ELEMENTS_DIR}"


def test_data_directory_holds_one_json_per_element():
    files = sorted(f for f in os.listdir(ELEMENTS_DIR) if f.endswith(".json"))
    assert len(files) == len(ALL_ELEMENT_MODULES), (
        f"JSON 文件数 {len(files)} != 元素数 {len(ALL_ELEMENT_MODULES)}")
    for sym in ALL_ELEMENT_MODULES:
        assert f"{sym}.json" in files, f"缺少 {sym}.json"


# --------------------------------------------------------------------------
# 1b. 谱线标注（按谱线 RSF 定量的前提）
# --------------------------------------------------------------------------
# 已知未标注项（白名单）：修好数据或明确不需要后必须从这里删掉，否则测试会一直提醒。
KNOWN_UNANNOTATED = {
    ("Th", "Th4+_oxide"): "峰位 85.6 eV 与任何标准 Th 芯能级都相差 >240 eV；"
                          "Th 4f7/2 应在 333 eV 附近，疑似数据错误（见交接说明）",
    ("Th", "Th0_metal"): "峰位 84.2 eV，同上",
}
LINE_RE = __import__("re").compile(r"^[1-6][spdf]$")


def test_every_species_has_a_line_annotation():
    actual = {(sym, key)
              for sym, mod in ALL_ELEMENT_MODULES.items()
              for key, spec in mod.SPECIES_DEFINITIONS.items()
              if not spec.get("line")}
    missing_note = sorted(actual - set(KNOWN_UNANNOTATED))
    fixed = sorted(set(KNOWN_UNANNOTATED) - actual)
    assert not missing_note, (
        f"这些物种没有谱线标注（按谱线 RSF 定量会退化成元素级）: {missing_note}")
    assert not fixed, (
        f"白名单里的这些已不再是问题，请从 KNOWN_UNANNOTATED 删除: {fixed}")


def test_line_annotations_are_valid_orbital_labels():
    bad = [(sym, key, spec.get("line"))
           for sym, mod in ALL_ELEMENT_MODULES.items()
           for key, spec in mod.SPECIES_DEFINITIONS.items()
           if spec.get("line") and not LINE_RE.match(spec["line"])]
    assert not bad, f"谱线标注格式非法: {bad[:10]}"


def test_multi_line_elements_group_species_on_distinct_lines():
    """跨能区元素（Ce/Gd/P/Sb/Si）必须体现出多条谱线，否则分组等于没做。"""
    expected = {"Ce": {"3d", "4d"}, "Gd": {"3d", "4d"}, "P": {"2p", "2s"},
                "Sb": {"3d", "4d"}, "Si": {"2p", "2s"}}
    for sym, lines in expected.items():
        actual = {spec.get("line") for spec in ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS.values()}
        assert actual == lines, f"{sym} 的谱线分组为 {sorted(actual)}，期望 {sorted(lines)}"


# --------------------------------------------------------------------------
# 2. Schema 与结构检查真的在起作用
# --------------------------------------------------------------------------
def test_schema_file_is_valid_and_matches_the_data():
    with open(SCHEMA_PATH, encoding="utf-8") as fh:
        schema = json.load(fh)
    assert schema.get("$schema", "").startswith("https://json-schema.org/draft/2020-12")
    assert schema["$defs"]["species"].get("additionalProperties") is False, (
        "物种定义必须严格校验（新增字段要在 schema 里登记）")

    with open(os.path.join(ELEMENTS_DIR, "Fe.json"), encoding="utf-8") as fh:
        payload = json.load(fh)
    assert _check_with_jsonschema(payload, "Fe.json") == []


def test_schema_rejects_unknown_species_field():
    with open(os.path.join(ELEMENTS_DIR, "Fe.json"), encoding="utf-8") as fh:
        payload = json.load(fh)
    payload["species"]["Fe2+_main"]["typo_field"] = 1
    problems = _check_with_jsonschema(payload, "Fe.json")
    assert problems, "jsonschema 未生效：未知字段未被拒绝"
    assert any("typo_field" in p or "additional" in p.lower() for p in problems), problems


def test_structure_check_rejects_unknown_type_and_missing_params():
    payload = {
        "symbol": "Zz", "name": "Test", "default_range": [0.0, 10.0],
        "species": {"a": {"name": "A", "type": "no_such_type", "grid_pos": [0, 0],
                          "color": ["#111111", "#222222"],
                          "params": [{"id": "pos", "label": "p", "val": 1.0, "min": 0.0, "max": 2.0},
                                     {"id": "fwhm", "label": "f", "val": 1.0, "min": 0.5, "max": 2.0}]}},
    }
    problems = _check_structure(payload, "Zz.json")
    assert any("未注册的 type" in p for p in problems), problems

    payload["species"]["a"]["type"] = "doublet_d"       # 缺 split
    problems = _check_structure(payload, "Zz.json")
    assert any("split" in p for p in problems), problems


# --------------------------------------------------------------------------
# 3. 装载器行为
# --------------------------------------------------------------------------
def test_loader_returns_frozen_species_mapping():
    fe = ALL_ELEMENT_MODULES["Fe"]
    try:
        fe.SPECIES_DEFINITIONS["new_species"] = {}       # type: ignore[index]
    except TypeError:
        return
    raise AssertionError("SPECIES_DEFINITIONS 应为只读映射，防止运行时被改写")


def test_default_rsf_comes_only_from_the_data_file():
    """
    RSF 只允许有一个真源（data/rsf.json）。

    早期 quantification.py 里还嵌了一份 78 元素的内置表当兜底；查证发现那张表是 Scofield
    截面比且混用了"单分支/双线之和"两种口径（3d 金属 2p 少算约 1.5 倍）。留着它意味着数据
    文件丢失时会退回一张**已知有偏**的表，因此已删除。
    """
    import xps_database.quantification as q
    assert not hasattr(q, "_BUILTIN_RSF"), "不允许再保留内置 RSF 兜底表（真源只能是数据文件）"
    assert DEFAULT_RSF, "DEFAULT_RSF 不应为空"
    assert len(DEFAULT_RSF) == 78
    # 元素级视图必须等于数据文件里的 '*'（同步后即主谱线值）
    table = load_rsf_table()
    for sym, value in DEFAULT_RSF.items():
        assert abs(float(value) - float(table.factors[sym]["*"])) < 1e-12, f"{sym} 元素级值不一致"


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
