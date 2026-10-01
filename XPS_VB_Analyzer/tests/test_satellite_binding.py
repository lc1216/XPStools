# -*- coding: utf-8 -*-
"""卫星峰父峰绑定测试（P1-3）。

背景 bug: 卫星峰的识别靠 key/类别的关键字猜测，父峰则靠
`next((k for k in main_heights if k.startswith(sym)), None)` —— 取决于 active_selection
的**字典顺序**。于是同时选中 Gd 3d 与 4d 主峰、或 Ce 3d 与 Ce 4d 时，卫星可能被绑到
错误的主峰上，且结果随勾选顺序变化。

契约:
1. 卫星峰必须在库中显式声明 parent_key，且指向本元素内真实存在的物种；
2. 识别卫星不再依赖 key 里的 "sat" 字样，而是显式声明 + 参数布局可耦合；
3. 父峰绑定必须是确定性的（与勾选顺序无关）；
4. 耦合峰的幅值必须受 sat_ratio_max 物理红线约束。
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
from xps_fit_engine import assemble_fit_parameters, execute_xps_fit  # noqa: E402
from xps_line_shapes import DEFAULT_LINE_SHAPE_NAME  # noqa: E402

# 库中全部卫星峰及其父峰（本表即"设计意图"，改动必须同步这里）
EXPECTED_PARENTS = {
    ("C", "C_sat_pi"): "C_sp2",
    ("Ce", "Ce4+_4d_sat"): "Ce4+_4d",
    ("Co", "Co2+_sat1"): "Co2+_main",
    ("Co", "Co2+_sat2"): "Co2+_main",
    ("Cu", "Cu2+_sat_single"): "Cu2+_main",
    ("Cu", "Cu2+_sat_doublet"): "Cu2+_main",
    ("Fe", "Fe2+_sat_single"): "Fe2+_main",
    ("Fe", "Fe2+_sat_doublet"): "Fe2+_main",
    ("Fe", "Fe3+_sat_single"): "Fe3+_main",
    ("Fe", "Fe3+_sat_doublet"): "Fe3+_main",
    ("Mn", "Mn2+_sat_single"): "Mn2+_main",
    ("Mn", "Mn2+_sat_doublet"): "Mn2+_main",
    ("Mn", "Mn3+_sat_single"): "Mn3+_main",
    ("Mn", "Mn3+_sat_doublet"): "Mn3+_main",
    ("Ni", "Ni2+_sat_single"): "Ni2+_main",
    ("Ni", "Ni2+_sat_doublet"): "Ni2+_main",
    ("Ni", "Ni3+_sat_doublet"): "Ni3+_main",
    ("V", "V3+_sat_single"): "V3+_main",
    ("V", "V3+_sat_doublet"): "V3+_main",
    ("V", "V4+_sat_single"): "V4+_main",
    ("V", "V4+_sat_doublet"): "V4+_main",
}

# 名字里带 "sat" 但**不应**与主峰耦合的物种（参数布局不支持，属独立峰）
INDEPENDENT_DESPITE_NAME = [("Gd", "Gd3+_3d_sat"), ("La", "La3+_sat")]


def _is_coupled(sym, key):
    """用引擎的装配结果判断该物种是否作为"耦合卫星"参与拟合。"""
    _, p0, (lo, hi) = assemble_fit_parameters({sym: [key]}, {}, 1000.0)
    return p0, lo, hi


# --------------------------------------------------------------------------
# 1. 数据库自描述
# --------------------------------------------------------------------------
def test_every_satellite_declares_an_existing_parent():
    problems = []
    for (sym, key), parent in EXPECTED_PARENTS.items():
        spec = ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS.get(key)
        if spec is None:
            problems.append(f"{sym}/{key}: 物种不存在")
            continue
        declared = spec.get("parent_key")
        if declared != parent:
            problems.append(f"{sym}/{key}: parent_key={declared!r}，期望 {parent!r}")
        if parent not in ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS:
            problems.append(f"{sym}/{key}: 父峰 {parent} 在本元素中不存在")
    assert not problems, "卫星峰声明不完整:\n  " + "\n  ".join(problems)
    assert len(EXPECTED_PARENTS) >= 20, "卫星峰清单过短，疑似漏登记"


def test_species_named_sat_without_parent_are_treated_as_free_peaks():
    """Gd 3d / La 的 *sat 是 4 参数双峰，没有比例槽位 → 必须是独立峰而不是半耦合。"""
    for sym, key in INDEPENDENT_DESPITE_NAME:
        spec = ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS[key]
        assert "parent_key" not in spec, f"{sym}/{key} 不该声明父峰"
        p0, lo, hi = _is_coupled(sym, key)
        height_idx = 1
        assert hi[height_idx] > 100.0, (
            f"{sym}/{key} 被当成比例型卫星（高度上限 {hi[height_idx]}），应视为自由峰")


def test_coupled_satellites_use_ratio_bounds_not_absolute_heights():
    """耦合卫星的高度槽位必须是比例上限 sat_ratio_max，而不是绝对强度上限。"""
    for sym, key in [("Fe", "Fe3+_sat_single"), ("Co", "Co2+_sat1"),
                     ("V", "V3+_sat_single"), ("Ni", "Ni2+_sat_doublet")]:
        spec = ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS[key]
        p0, lo, hi = _is_coupled(sym, key)
        sat_max = float(spec.get("sat_ratio_max", 0.45))
        assert abs(hi[1] - min(sat_max, 0.95)) < 1e-9, (
            f"{sym}/{key} 高度上限 {hi[1]} 不是比例上限 {sat_max}")


# --------------------------------------------------------------------------
# 2. 绑定确定性: 结果不得随勾选顺序变化
# --------------------------------------------------------------------------
_X_CE4D = np.arange(104.0, 126.0, 0.05)[::-1]     # 必须覆盖 122.2 eV 的指纹伴峰


def _ce4d_data():
    """Ce4+ 4d 主峰 (1000) + 较强指纹伴峰 (~150) + 较弱 Ce3+ 4d 主峰 (200)。

    特意让伴峰幅值超过"弱主峰 × sat_ratio_max (0.45×200 = 90)"：一旦父峰绑错（绑到 Ce3+），
    伴峰会被比例上限顶死，拟合曲线与本征谱明显不符 —— 这样测试才真正有判别力
    （若伴峰幅值两个父峰都够得着，绑错也看不出差别）。
    """
    from xps_line_shapes import symmetric_pseudo_voigt as PV
    y = (PV(_X_CE4D, 110.80, 1000.0, 2.30)
         + PV(_X_CE4D, 114.00, 660.0, 2.30)
         + PV(_X_CE4D, 122.20, 150.0, 2.80)
         + PV(_X_CE4D, 108.50, 200.0, 2.20)
         + PV(_X_CE4D, 111.70, 133.0, 2.20))
    rng = np.random.default_rng(21)
    return y + rng.normal(0.0, 3.0, _X_CE4D.size)


def _fit_ce(order):
    y = _ce4d_data()
    bg = np.full_like(_X_CE4D, 10.0)
    selection = {sym: list(keys) for sym, keys in order}
    return execute_xps_fit(_X_CE4D, y, bg, selection, {},
                           DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit")


def test_satellite_parent_binding_is_independent_of_selection_order():
    order_a = [("Ce", ["Ce4+_4d_sat", "Ce3+_4d", "Ce4+_4d"])]
    order_b = [("Ce", ["Ce4+_4d", "Ce3+_4d", "Ce4+_4d_sat"])]
    res_a = _fit_ce(order_a)
    res_b = _fit_ce(order_b)
    assert res_a["r_squared"] > 0.99 and res_b["r_squared"] > 0.99
    assert np.allclose(res_a["y_total"], res_b["y_total"], rtol=1e-3, atol=2.0), (
        "交换勾选顺序后拟合曲线不同 → 父峰绑定仍依赖选择顺序")


def test_ce4d_satellite_is_not_bound_to_the_ce3_peak():
    """Ce4+ 4d 指纹伴峰必须绑到 Ce4+_4d，而不是同元素里排在前面的 Ce3+_4d。

    判别依据: 伴峰比例有物理上限 sat_ratio_max，且本谱的伴峰只需要 Ce4+ 主峰的 ~15%，
    远未触限。若被错误地绑到较弱的 Ce3+ 主峰，比例就会被 0.45 顶死 ——
    因此"相对某个主峰的比例恰好贴在上限"即为绑错的证据。
    """
    res = _fit_ce([("Ce", ["Ce4+_4d_sat", "Ce3+_4d", "Ce4+_4d"])])
    comps = {c["key"]: c for c in res["fit_context"]["evaluated_components"]}
    sat = float(np.max(comps["Ce4+_4d_sat"]["subpeaks"][0][0]))
    ce4 = float(np.max(comps["Ce4+_4d"]["subpeaks"][0][0]))
    ce3 = float(np.max(comps["Ce3+_4d"]["subpeaks"][0][0]))
    sat_max = float(ALL_ELEMENT_MODULES["Ce"].SPECIES_DEFINITIONS["Ce4+_4d_sat"]
                    .get("sat_ratio_max", 0.45))
    assert sat > 0.0, "伴峰幅值为 0，说明它根本没参与耦合（或落在拟合窗口之外）"
    for label, parent in (("Ce4+", ce4), ("Ce3+", ce3)):
        ratio = sat / parent
        assert abs(ratio - sat_max) > 0.02, (
            f"伴峰相对 {label} 主峰的比例 {ratio:.3f} 恰好贴住物理上限 {sat_max} → 父峰绑错了")
    assert 0.05 < sat / ce4 < 0.30, f"伴峰/Ce4+ 比例 {sat / ce4:.3f} 偏离本征值 0.15"


# --------------------------------------------------------------------------
# 3. 耦合的物理红线
# --------------------------------------------------------------------------
_X_CO = np.arange(775.0, 812.0, 0.05)[::-1]


def test_coupled_satellite_stays_below_its_ratio_limit_in_the_fit():
    from xps_line_shapes import symmetric_pseudo_voigt as PV
    y = (PV(_X_CO, 781.30, 1000.0, 2.00)
         + PV(_X_CO, 796.65, 500.0, 2.30)
         + PV(_X_CO, 785.10, 200.0, 2.60)
         + PV(_X_CO, 800.75, 100.0, 2.99))
    rng = np.random.default_rng(31)
    y = y + rng.normal(0.0, 3.0, _X_CO.size)
    bg = np.full_like(_X_CO, 10.0)

    res = execute_xps_fit(_X_CO, y, bg, {"Co": ["Co3+_main", "Co2+_sat1"]}, {},
                          DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit")
    comps = {c["key"]: c for c in res["fit_context"]["evaluated_components"]}
    sat_max = float(ALL_ELEMENT_MODULES["Co"].SPECIES_DEFINITIONS["Co2+_sat1"]["sat_ratio_max"])
    parent = np.max(comps["Co3+_main"]["subpeaks"][0][0])
    sat = np.max(comps["Co2+_sat1"]["subpeaks"][0][0])
    assert res["r_squared"] > 0.99
    assert 0.0 < sat / parent <= sat_max + 1e-6, (
        f"卫星/主峰高度比 {sat/parent:.3f} 超出物理上限 {sat_max}")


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
