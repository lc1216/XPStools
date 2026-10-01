# -*- coding: utf-8 -*-
"""XPS 自旋-轨道双峰算子回归测试。

契约（本文件即规范）:
1. 声明为自旋-轨道双峰的 type（d/f/p）必须产生 **两个** 子峰，峰位分别位于
   pos（低结合能、j=l+1/2）与 pos+split（高结合能、j=l-1/2）。
2. branching_ratio 的语义 = 高结合能峰面积 / 低结合能峰面积（与库中注释一致）:
   - d 轨道 (3d/4d/5d): 3d3/2 : 3d5/2 = 4:6 → 0.6667
   - f 轨道 (4f):       4f5/2 : 4f7/2 = 6:8 → 0.75
   - p 轨道 (2p):       2p1/2 : 2p3/2 = 1:2 → 0.5
3. split 参数必须真实影响模型（禁止出现"死参数"）。
4. 组件总谱必须严格等于各子峰之和。
5. 数据库里出现的每一个 type 都必须在引擎里有专属算子，禁止静默退化为单峰。
"""
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np

from xps_database import ALL_ELEMENT_MODULES
from xps_fit_engine import assemble_fit_parameters, evaluate_atomic_component, execute_xps_fit
from xps_line_shapes import DEFAULT_LINE_SHAPE_NAME, symmetric_pseudo_voigt

# 每个 type 应产生的子峰个数；值为 None 表示该 type 未被任何元素使用
EXPECTED_SUBPEAK_COUNT = {
    "singlet": 1,
    "satellite_single": 1,
    "doublet_d": 2,
    "doublet_d_ce": 2,
    "doublet_d_cs_rev": 2,
    "doublet_f": 2,
    "doublet_p": 2,
    "doublet_p_fe": 2,
    "doublet_p_p": 2,
    "satellite_p": 2,
    "satellite_p_fe": 2,
    "fe3_mult": 4,
    "biesinger_multiplet": None,
}

# 声明为双峰/多峰、必须产生 >1 子峰的 type
MULTI_PEAK_TYPES = {t for t, n in EXPECTED_SUBPEAK_COUNT.items() if n and n > 1}


def _spec(sym, key):
    return ALL_ELEMENT_MODULES[sym].SPECIES_DEFINITIONS[key]


def _p0_for(sym, key, max_y=1000.0):
    """用生产代码自己的参数装配器取初值，保证测试与真实装配路径一致。"""
    _, p0, (lo, hi) = assemble_fit_parameters({sym: [key]}, {}, max_y)
    assert len(p0) == len(lo) == len(hi), f"{sym}/{key} 初值与上下界长度不一致"
    return np.asarray(p0, dtype=float)


def _eval(sym, key, p=None, x=None):
    spec = _spec(sym, key)
    p = _p0_for(sym, key) if p is None else p
    if x is None:
        pos = float(p[0])
        x = np.linspace(pos - 40.0, pos + 40.0, 8001)
    y, subpeaks, _ = evaluate_atomic_component(spec["type"], x, p, spec,
                                               peak_func=symmetric_pseudo_voigt)
    return x, y, subpeaks


def _positions(subpeaks):
    return [float(s[4]) for s in subpeaks]


def _slot_index(spec, param_id):
    """参数在引擎 p 向量中的下标。

    引擎约定: p = [pos, 高度, 其余参数按 spec 声明顺序]。
    例如 doublet_p 的 spec 顺序为 pos/fwhm/split/fwhm_fac → p = [pos, h, fwhm, split, fwhm_fac]。
    """
    if param_id == "pos":
        return 0
    others = [q["id"] for q in spec["params"] if q["id"] != "pos"]
    if param_id not in others:
        return None
    return 2 + others.index(param_id)


def _areas(x, subpeaks):
    return [abs(float(np.trapezoid(s[0], x))) for s in subpeaks]


# --------------------------------------------------------------------------
# 1. 双峰几何: 两个子峰 + 裂分能
# --------------------------------------------------------------------------
def test_doublet_d_produces_two_components_split_by_split_energy():
    p = _p0_for("Mo", "Mo4+")
    x, y, subpeaks = _eval("Mo", "Mo4+", p)
    assert len(subpeaks) == 2, f"3d 双峰应产生 2 个子峰，实际 {len(subpeaks)}"
    pos_low, pos_high = _positions(subpeaks)
    assert abs(pos_low - p[0]) < 1e-9
    assert abs(pos_high - (p[0] + p[3])) < 1e-9


def test_doublet_f_produces_two_components_split_by_split_energy():
    p = _p0_for("Au", "Au0_metal")
    _, _, subpeaks = _eval("Au", "Au0_metal", p)
    assert len(subpeaks) == 2, f"4f 双峰应产生 2 个子峰，实际 {len(subpeaks)}"
    pos_low, pos_high = _positions(subpeaks)
    assert abs(pos_high - (pos_low + p[3])) < 1e-9


def test_doublet_p_produces_two_components_split_by_split_energy():
    p = _p0_for("V", "V3+_main")
    _, _, subpeaks = _eval("V", "V3+_main", p)
    assert len(subpeaks) == 2, f"2p 双峰应产生 2 个子峰，实际 {len(subpeaks)}"
    pos_low, pos_high = _positions(subpeaks)
    assert abs(pos_high - (pos_low + p[3])) < 1e-9


# --------------------------------------------------------------------------
# 2. 面积分支比 (物理红线)
# --------------------------------------------------------------------------
def test_doublet_d_area_ratio_is_two_to_three():
    p = _p0_for("Mo", "Mo4+")
    x, _, subpeaks = _eval("Mo", "Mo4+", p)
    area_low, area_high = _areas(x, subpeaks)
    ratio = area_high / area_low
    assert abs(ratio - 2.0 / 3.0) < 0.02, f"3d 面积比 高/低 = {ratio:.4f}，期望 0.6667"


def test_doublet_d_height_ratio_equals_area_ratio_when_fwhm_equal():
    """库中 doublet_d 默认不定义 ck_broadening，两峰等宽 → 高度比即面积比。"""
    p = _p0_for("Nb", "Nb5+_oxide")
    _, _, subpeaks = _eval("Nb", "Nb5+_oxide", p)
    h_low, h_high = float(np.max(subpeaks[0][0])), float(np.max(subpeaks[1][0]))
    assert abs(h_high / h_low - 2.0 / 3.0) < 1e-3


def test_doublet_f_area_ratio_is_three_to_four():
    p = _p0_for("Au", "Au0_metal")
    x, _, subpeaks = _eval("Au", "Au0_metal", p)
    area_low, area_high = _areas(x, subpeaks)
    ratio = area_high / area_low
    assert abs(ratio - 0.75) < 0.02, f"4f 面积比 高/低 = {ratio:.4f}，期望 0.7500"


def test_doublet_p_area_ratio_is_one_to_two():
    p = _p0_for("V", "V3+_main")
    x, _, subpeaks = _eval("V", "V3+_main", p)
    area_low, area_high = _areas(x, subpeaks)
    ratio = area_high / area_low
    assert abs(ratio - 0.5) < 0.02, f"2p 面积比 高/低 = {ratio:.4f}，期望 0.5000"


def test_doublet_p_widens_partner_by_fwhm_fac():
    """V 2p 的 fwhm_fac (p[4]) 必须作用到高结合能伴峰的半峰宽上。"""
    p = _p0_for("V", "V3+_main")
    ffac = float(p[4])
    assert ffac > 1.0
    x, _, subpeaks = _eval("V", "V3+_main", p)

    def fwhm(y, x_data):
        half = np.max(y) / 2.0
        idx = np.where(y >= half)[0]
        return abs(float(x_data[idx[-1]] - x_data[idx[0]]))

    f_low, f_high = fwhm(subpeaks[0][0], x), fwhm(subpeaks[1][0], x)
    assert abs(f_high / f_low - ffac) < 0.02, f"伴峰展宽比 = {f_high / f_low:.4f}，期望 {ffac}"


def test_doublet_d_ce_uses_spec_branching_ratio_and_suffixes():
    spec = _spec("Ce", "Ce4+_3d_v_u")
    p = _p0_for("Ce", "Ce4+_3d_v_u")
    x, _, subpeaks = _eval("Ce", "Ce4+_3d_v_u", p)
    area_low, area_high = _areas(x, subpeaks)
    assert abs(area_high / area_low - spec["branching_ratio"]) < 0.02
    # 库中人类可读后缀 (" (v, 3d5/2)") 必须被规范化为可写入 CSV 的 ASCII 片段
    assert subpeaks[0][1].startswith("_v"), subpeaks[0][1]
    assert subpeaks[1][1].startswith("_u"), subpeaks[1][1]


def test_all_component_suffixes_are_csv_header_safe():
    """导出表头由 {sym}_{key}{suffix} 拼接且不加引号，后缀不得含逗号/空格/引号。"""
    for sym, mod in ALL_ELEMENT_MODULES.items():
        for key, spec in mod.SPECIES_DEFINITIONS.items():
            p = _p0_for(sym, key)
            x = np.linspace(p[0] - 20.0, p[0] + 20.0, 801)
            for _, suffix, _, _, _ in _eval(sym, key, p, x)[2]:
                assert suffix.isascii(), f"{sym}/{key} 后缀非 ASCII: {suffix!r}"
                for ch in (",", " ", '"', "\t", "\n"):
                    assert ch not in suffix, f"{sym}/{key} 后缀含非法字符 {ch!r}: {suffix!r}"


# --------------------------------------------------------------------------
# 3. split 必须是活参数 (回归: 曾经出现"改裂分能波形完全不变")
# --------------------------------------------------------------------------
def test_split_parameter_changes_the_model_for_every_doublet_type():
    checked = []
    for sym, mod in ALL_ELEMENT_MODULES.items():
        for key, spec in mod.SPECIES_DEFINITIONS.items():
            t = spec["type"]
            if t not in MULTI_PEAK_TYPES or t == "fe3_mult":
                continue
            if not any(q["id"] == "split" for q in spec["params"]):
                continue
            p_a = _p0_for(sym, key)
            p_b = np.array(p_a, dtype=float)
            split_idx = _slot_index(spec, "split")
            p_b[split_idx] = p_a[split_idx] * 1.15
            x = np.linspace(p_a[0] - 40.0, p_a[0] + 40.0, 4001)
            _, y_a, _ = _eval(sym, key, p_a, x)
            _, y_b, _ = _eval(sym, key, p_b, x)
            assert not np.allclose(y_a, y_b), f"{sym}/{key} 的 split 是死参数"
            checked.append(f"{sym}/{key}")
    assert len(checked) >= 70, f"仅检查到 {len(checked)} 个双峰物种，疑似漏检"


def test_doublet_p_fe_area_ratio_matches_branching_ratio():
    """2p 双峰 (Fe): 面积比 高/低 = branching_ratio (P1-5 语义统一后)。"""
    spec = _spec("Fe", "Fe2+_main")
    p = _p0_for("Fe", "Fe2+_main")
    x, _, subpeaks = _eval("Fe", "Fe2+_main", p)
    area_low, area_high = _areas(x, subpeaks)
    assert abs(area_high / area_low - spec["branching_ratio"]) < 0.02, (
        f"Fe 2p 面积比 {area_high / area_low:.4f} != branching_ratio {spec['branching_ratio']}")


def test_doublet_p_p_area_ratio_matches_fitted_ratio():
    """2p 双峰 (Co, 比例是拟合量): 面积比必须等于拟合出的第 5 个参数。"""
    p = _p0_for("Co", "Co3+_main")
    x, _, subpeaks = _eval("Co", "Co3+_main", p)
    area_low, area_high = _areas(x, subpeaks)
    assert abs(area_high / area_low - float(p[4])) < 0.02, (
        f"Co 2p 面积比 {area_high / area_low:.4f} != 拟合比例 {p[4]:.4f}")


def test_fe3_mult_area_ratio_matches_branching_ratio():
    """Fe3+ 多重态: 2p1/2 主峰与 2p3/2 主峰的面积比 = branching_ratio。"""
    spec = _spec("Fe", "Fe3+_mult")
    p = _p0_for("Fe", "Fe3+_mult")
    x = np.linspace(p[0] - 30.0, p[0] + 30.0, 6001)
    _, _, subpeaks = _eval("Fe", "Fe3+_mult", p, x)
    assert len(subpeaks) == 4
    area_lo = abs(float(np.trapezoid(subpeaks[0][0], x)))
    area_hi = abs(float(np.trapezoid(subpeaks[2][0], x)))
    assert abs(area_hi / area_lo - spec["branching_ratio"]) < 0.03, (
        f"多重态面积比 {area_hi / area_lo:.4f} != branching_ratio {spec['branching_ratio']}")


def test_biesinger_multiplet_operator_is_covered():
    """库中暂无物种使用该算子，但实现必须仍在（防静默退化）。"""
    spec = {
        "type": "biesinger_multiplet", "color": ('#111111', '#222222'),
        "multiplet_peaks": [(0.0, 1.0, 1.5), (2.0, 0.6, 1.6)],
        "split_2p": 15.2, "ck_broadening": 1.2, "branching_ratio": 0.5,
        "params": [{"id": "pos", "val": 700.0, "min": 690.0, "max": 710.0},
                   {"id": "fwhm", "val": 1.5, "min": 1.0, "max": 3.0}],
    }
    x = np.linspace(685.0, 730.0, 2001)
    _, subpeaks, _ = evaluate_atomic_component("biesinger_multiplet", x, [700.0, 1000.0, 1.5], spec)
    assert len(subpeaks) == 4, f"2 条多重态线 × (2p3/2 + 2p1/2) 应为 4 个子峰，实际 {len(subpeaks)}"


def test_multiplet_suffixes_are_not_iron_specific():
    """fe3_mult 是共享算子，子峰后缀不能写死 Fe 的 713/727 eV (Mn 2p 在 641 eV)。"""
    mn_suffixes = [s[1] for s in _eval("Mn", "Mn2+_mult")[2]]
    assert mn_suffixes, "Mn 多重态没有子峰"
    for suffix in mn_suffixes:
        assert "713" not in suffix and "727" not in suffix, (
            f"Mn 多重态子峰后缀沿用了 Fe 的能量标记: {suffix!r}")
    fe_suffixes = [s[1] for s in _eval("Fe", "Fe3+_mult")[2]]
    assert any("713" in s for s in fe_suffixes), f"Fe 多重态应保留 713 eV 标记: {fe_suffixes}"


def test_components_sum_to_total():
    for sym, key in [("Mo", "Mo4+"), ("Au", "Au0_metal"), ("V", "V3+_main"),
                     ("Ce", "Ce4+_3d_v_u"), ("Cs", "Cs+_main"), ("Fe", "Fe2+_main")]:
        x, y, subpeaks = _eval(sym, key)
        total = np.sum([s[0] for s in subpeaks], axis=0)
        assert np.allclose(y, total, rtol=1e-9, atol=1e-9), f"{sym}/{key} 总谱 != 子峰之和"


# --------------------------------------------------------------------------
# 4. 防静默退化: 数据库里每个 type 都必须有专属算子
# --------------------------------------------------------------------------
def test_every_database_species_type_has_a_dedicated_operator():
    seen_types = set()
    problems = []
    for sym, mod in ALL_ELEMENT_MODULES.items():
        for key, spec in mod.SPECIES_DEFINITIONS.items():
            t = spec["type"]
            seen_types.add(t)
            expected = EXPECTED_SUBPEAK_COUNT.get(t)
            if expected is None:
                problems.append(f"{sym}/{key}: type '{t}' 未登记在 EXPECTED_SUBPEAK_COUNT 中")
                continue
            p = _p0_for(sym, key)
            x = np.linspace(p[0] - 40.0, p[0] + 40.0, 2001)
            _, _, subpeaks = _eval(sym, key, p, x)
            if len(subpeaks) != expected:
                problems.append(
                    f"{sym}/{key}: type '{t}' 产生 {len(subpeaks)} 个子峰，期望 {expected}"
                    "（算子缺失时会静默退化为单峰）")
    unknown = seen_types - set(EXPECTED_SUBPEAK_COUNT)
    assert not unknown, f"数据库出现未登记的 type: {sorted(unknown)}"
    assert not problems, "类型-算子契约被破坏:\n  " + "\n  ".join(problems)


def test_single_peak_types_still_produce_exactly_one_subpeak():
    for sym, key in [("C", "C_sp2"), ("O", "O_metal_latt"), ("C", "C_sat_pi")]:
        x, _, subpeaks = _eval(sym, key)
        assert len(subpeaks) == 1, f"{sym}/{key} 应保持单峰"


# --------------------------------------------------------------------------
# 5. 端到端: 合成 Mo 3d 双峰必须被正确拟合
# --------------------------------------------------------------------------
def _poisson_noise(y, seed):
    """按计数统计生成噪声 (sigma = sqrt(y))，与拟合使用的 Poisson 权重一致。

    用常数 sigma 合成数据再配合 1/y 权重，会让加权拟合失去最优性，
    得到"看起来变差"的 R² —— 那是测试建模问题，不是产品问题。
    """
    rng = np.random.default_rng(seed)
    return rng.normal(0.0, np.sqrt(np.maximum(y, 1.0)))


def _synthetic_doublet(pos, height, fwhm, split, r_area, x, seed):
    y = (symmetric_pseudo_voigt(x, pos, height, fwhm)
         + symmetric_pseudo_voigt(x, pos + split, height * r_area, fwhm))
    return y + _poisson_noise(y, seed)


def test_fit_recovers_synthetic_mo3d_doublet():
    pos, height, fwhm, split, r_area = 229.30, 1000.0, 1.25, 3.15, 2.0 / 3.0
    x = np.arange(224.0, 236.0, 0.05)[::-1]          # 与 GUI 一致: 结合能降序
    y = _synthetic_doublet(pos, height, fwhm, split, r_area, x, seed=0)
    bg = np.full_like(x, 10.0)

    res = execute_xps_fit(x, y, bg, {"Mo": ["Mo4+"]}, {},
                          DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit")

    assert res["r_squared"] > 0.99, f"R² = {res['r_squared']:.4f}，双峰模型未生效"
    comps = res["fit_context"]["evaluated_components"]
    assert len(comps) == 1
    subpeaks = comps[0]["subpeaks"]
    assert len(subpeaks) == 2, f"拟合结果只输出 {len(subpeaks)} 个子峰"
    assert len(res["peaks_plot"]) == 2

    fitted_pos, fitted_high = _positions(subpeaks)
    assert abs(fitted_pos - pos) < 0.1
    assert abs((fitted_high - fitted_pos) - split) < 0.1, "裂分能未被正确恢复"

    areas = _areas(x, subpeaks)
    assert abs(areas[1] / areas[0] - r_area) < 0.03


def test_fit_recovers_synthetic_doublet_for_every_doublet_operator():
    """四种双峰算子 (d / f / p / d_ce) 都必须能端到端拟合出正确的峰位、裂分能与面积比。

    合成谱由两个显式伪 Voigt 峰叠加生成（不经由被测算子），因此算子缺失时无法蒙对。
    """
    cases = [
        # sym, key, pos, height, fwhm_lo, split, r_area, fwhm_hi_factor
        ("Mo", "Mo4+", 229.30, 1000.0, 1.25, 3.15, 2.0 / 3.0, 1.00),
        ("Au", "Au0_metal", 84.00, 1000.0, 1.10, 3.67, 0.75, 1.00),
        ("V", "V3+_main", 516.20, 1000.0, 1.45, 7.40, 0.50, 1.15),
        ("Ce", "Ce4+_3d_v_u", 882.50, 1000.0, 2.10, 18.50, 0.75, 1.00),
    ]
    for sym, key, pos, height, fwhm, split, r_area, hi_fac in cases:
        half_span = max(6.0, split * 1.8)
        x = np.arange(pos - half_span, pos + half_span, 0.05)[::-1]
        fwhm_hi = fwhm * hi_fac
        h_hi = height * r_area * (fwhm / fwhm_hi)
        y = (symmetric_pseudo_voigt(x, pos, height, fwhm)
             + symmetric_pseudo_voigt(x, pos + split, h_hi, fwhm_hi))
        y = y + _poisson_noise(y, seed=7)
        bg = np.full_like(x, 10.0)

        res = execute_xps_fit(x, y, bg, {sym: [key]}, {},
                              DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit")
        tag = f"{sym}/{key}"
        assert res["r_squared"] > 0.99, f"{tag}: R² = {res['r_squared']:.4f}"

        subpeaks = res["fit_context"]["evaluated_components"][0]["subpeaks"]
        assert len(subpeaks) == 2, f"{tag}: 只输出 {len(subpeaks)} 个子峰"

        fitted_lo, fitted_hi = _positions(subpeaks)
        assert abs(fitted_lo - pos) < 0.15, f"{tag}: 峰位 {fitted_lo:.2f} vs {pos:.2f}"
        assert abs((fitted_hi - fitted_lo) - split) < 0.15, (
            f"{tag}: 裂分能 {fitted_hi - fitted_lo:.2f} vs {split:.2f}")

        area_lo, area_hi = _areas(x, subpeaks)
        assert abs(area_hi / area_lo - r_area) < 0.03, (
            f"{tag}: 面积比 {area_hi / area_lo:.4f} vs {r_area:.4f}")


def test_fit_of_synthetic_doublet_beats_single_peak_model():
    """同一条双峰谱: 双峰算子必须能拟合好，而退化单峰模型必须拟合不好。

    实测参考值: 双峰 R² ≈ 0.999，把裂分能锁死为 0 的单峰退化 R² ≈ 0.56。
    若双峰算子再次静默消失，两条路径都会退化为单峰 → 第一个断言失败。
    """
    pos, height, fwhm, split, r_area = 229.30, 1000.0, 1.25, 3.15, 2.0 / 3.0
    x = np.arange(224.0, 236.0, 0.05)[::-1]
    y = _synthetic_doublet(pos, height, fwhm, split, r_area, x, seed=1)
    bg = np.full_like(x, 10.0)

    res_two = execute_xps_fit(x, y, bg, {"Mo": ["Mo4+"]}, {},
                              DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit")
    # 用产品的锁定机制把裂分能钉在 0，强制退化为单峰模型
    res_one = execute_xps_fit(x, y, bg, {"Mo": ["Mo4+"]}, {"Mo_Mo4+_split": 0.0},
                              DEFAULT_LINE_SHAPE_NAME, "linear", algorithm="curve_fit",
                              fixed_flags_dict={"Mo_Mo4+_split": True})
    assert res_two["r_squared"] > 0.95, (
        f"双峰模型 R²={res_two['r_squared']:.4f}，双峰算子未生效")
    assert res_one["r_squared"] < 0.90, (
        f"单峰退化模型 R²={res_one['r_squared']:.4f}，说明该谱并没有被单峰拟合好，"
        "本测试失去判别力")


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
            print(f"FAIL  {name}: {type(exc).__name__}: {exc}")
    print(f"\n{len(tests) - len(failed)}/{len(tests)} passed")
    if failed:
        print("failed:", ", ".join(failed))
    sys.exit(1 if failed else 0)
