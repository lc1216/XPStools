"""
xps_database/registry.py - 物种类型注册表（单一真源）

这里集中声明"一个 type 意味着什么"：参数个数、必需参数、几何默认值、高度槽位是否为
相对父峰的比例。引擎的 PARAM_COUNT_MAP、参数装配、耦合判定与 UI 全部从这里派生 ——
过去这套知识散落在引擎的 if/elif 链里，删掉一个分支不会有任何报错，只会让物种静默
退化成单峰（113/246 物种曾如此）。
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class SpeciesType:
    """一个分峰算子的数据契约。"""

    name: str
    n_params: int
    required_params: tuple = ()          # 除 pos/fwhm 外必须存在的参数 id
    couplable: bool = False              # 高度槽位是否为"父峰高度的比例"
    area_ratio_default: float = None     # 高结合能峰 : 低结合能峰 的**面积比**缺省值
    ck_broadening_default: float = None  # 高结合能伴峰相对低结合能峰的展宽比缺省值
    description: str = ""


SPECIES_TYPES = {
    # --- 单峰与单峰卫星 ---------------------------------------------------
    "singlet": SpeciesType(
        "singlet", 3, (), couplable=True,
        description="单峰 (高斯/洛伦兹混合线型)"),
    "satellite_single": SpeciesType(
        "satellite_single", 3, (), couplable=True,
        description="单峰卫星 (高度为主峰高度的比例)"),

    # --- p 轨道自旋双峰 ---------------------------------------------------
    "doublet_p_fe": SpeciesType(
        "doublet_p_fe", 4, ("split",), area_ratio_default=0.55, ck_broadening_default=1.25,
        description="Fe/Mn 类 2p 双峰 (2p3/2 + 2p1/2)"),
    "doublet_p_p": SpeciesType(
        "doublet_p_p", 5, ("split",), area_ratio_default=0.50, ck_broadening_default=1.18,
        description="金属/Co 2p 双峰，分支比作为拟合量"),
    "doublet_p": SpeciesType(
        "doublet_p", 5, ("split", "fwhm_fac"), area_ratio_default=0.50,
        description="通用 2p 双峰，伴峰展宽由 fwhm_fac 参数给出"),
    "satellite_p": SpeciesType(
        "satellite_p", 5, ("split",), couplable=True,
        description="左右解耦的 2p 双峰卫星 (两翼高度独立)"),
    "satellite_p_fe": SpeciesType(
        "satellite_p_fe", 5, ("split",), couplable=True,
        description="Fe/Mn 类 2p 双峰卫星"),

    # --- d 轨道自旋双峰 ---------------------------------------------------
    "doublet_d": SpeciesType(
        "doublet_d", 4, ("split",), area_ratio_default=0.6667, ck_broadening_default=1.0,
        description="通用 d 轨道双峰 (3d/4d/5d: j=5/2 + j=3/2)"),
    "doublet_d_ce": SpeciesType(
        "doublet_d_ce", 4, ("split",), area_ratio_default=0.75, ck_broadening_default=1.05,
        description="Ce 3d 的 v/u 双峰对 (强关联体系)"),
    "doublet_d_cs": SpeciesType(
        "doublet_d_cs", 4, ("split",), area_ratio_default=0.6667,
        description="(预留) Cs 类 d 双峰，当前无物种使用"),
    "doublet_d_cs_rev": SpeciesType(
        "doublet_d_cs_rev", 4, ("split",), area_ratio_default=0.6667, ck_broadening_default=1.15,
        description="逆向导出的 d 双峰: pos 是高结合能基准峰，伴峰向低结合能侧反推"),

    # --- f 轨道自旋双峰 ---------------------------------------------------
    "doublet_f": SpeciesType(
        "doublet_f", 4, ("split",), area_ratio_default=0.75, ck_broadening_default=1.0,
        description="通用 f 轨道双峰 (4f: j=7/2 + j=5/2)"),

    # --- 多重态 -----------------------------------------------------------
    "fe3_mult": SpeciesType(
        "fe3_mult", 6, ("mult_shift", "mult_ratio", "split"),
        area_ratio_default=0.55, ck_broadening_default=1.25,
        description="Fe/Mn 2p 多重态伴峰 (主峰 + 伴峰，各带自旋伙伴共 4 峰)"),
    "biesinger_multiplet": SpeciesType(
        "biesinger_multiplet", 3, (),
        description="Biesinger 多重态线组 (峰位/强度/参考宽度由 multiplet_peaks 给出)"),
}

# 供 UI 与报告使用的可读名称
TYPE_LABELS = {name: spec.description or name for name, spec in SPECIES_TYPES.items()}


def get_species_type(type_name):
    """取注册信息；未注册的 type 直接抛错（不允许静默退化）。"""
    try:
        return SPECIES_TYPES[type_name]
    except KeyError as exc:
        raise KeyError(
            f"未注册的物种类型 '{type_name}'。请在 xps_database/registry.py 的 SPECIES_TYPES "
            "中登记它（参数个数、必需参数、几何默认值），并在引擎里提供对应算子。") from exc


def n_params_for(type_name):
    return get_species_type(type_name).n_params


def required_params(type_name):
    """该 type 必须声明的参数 id（含所有类型共用的 pos 与 fwhm）。"""
    extra = get_species_type(type_name).required_params
    return tuple(("pos", "fwhm") + tuple(extra))


def is_couplable(type_name, n_params=None):
    spec = get_species_type(type_name)
    return spec.couplable and (n_params is None or spec.n_params == n_params)


def param_count_map():
    """兼容旧接口：type -> 参数个数。"""
    return {name: spec.n_params for name, spec in SPECIES_TYPES.items()}


__all__ = [
    "SpeciesType", "SPECIES_TYPES", "TYPE_LABELS",
    "get_species_type", "n_params_for", "required_params", "is_couplable", "param_count_map",
]
