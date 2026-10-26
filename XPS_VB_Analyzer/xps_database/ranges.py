"""
xps_database/ranges.py - 拟合区间(分析窗口)解析

背景问题:
    每个元素模块只有一个 DEFAULT_RANGE，但部分元素把两个不同亚壳层的物种放在同一模块
    (Ce 4d 与 Ce 3d、Gd 3d 与 Gd 4d、P 2p 与 P 2s、Sb 3d 与 Sb 4d、Si 2p 与 Si 2s)。
    选中"非默认能区"的物种时，窗口仍被设成默认能区 → 区间内没有数据点 → 拟合静默失效。

解析规则:
    1. 所选物种在参数上下界内可能出现的峰位全部落在 DEFAULT_RANGE 内 → 沿用 DEFAULT_RANGE。
       DEFAULT_RANGE 是领域专家给定的、已含背景余量的分析区间，不得被收窄。
    2. 否则（跨能区）→ 以所选物种的峰位跨度为准，两侧按半峰宽留出背景余量。
    3. 多元素选择取各元素窗口的并集。
    4. 某元素没有可解析的所选物种时返回 None（不参与并集），避免把无关能区并进来。
"""
_MIN_BACKGROUND_MARGIN_EV = 3.0      # 窗口至少向两侧各留出的背景余量
_FWHM_MARGIN_FACTOR = 2.0            # 余量随最大半峰宽放大
_FIT_EPS = 1e-6


def _param(spec, param_id):
    for p in spec.get("params", []) or []:
        if p.get("id") == param_id:
            return p
    return None


def _bounds(spec, param_id):
    p = _param(spec, param_id)
    if p is None or "min" not in p or "max" not in p:
        return None
    return float(p["min"]), float(p["max"])


def species_center_span(spec):
    """
    物种在参数上下界内可能出现的**峰位**跨度 (lo, hi)，单位 eV。

    按算子的几何关系推导，非法/无法解析的输入返回 None。
    """
    if not isinstance(spec, dict):
        return None
    pos = _bounds(spec, "pos")
    if pos is None:
        return None
    pos_lo, pos_hi = pos
    split = _bounds(spec, "split") or (0.0, 0.0)
    shift = _bounds(spec, "mult_shift") or (0.0, 0.0)
    stype = spec.get("type")

    if stype == "doublet_d_cs_rev":
        # 逆向算子: pos 是高结合能基准峰，伴峰在 pos - split 处
        return pos_lo - split[1], pos_hi

    if stype == "fe3_mult":
        # 四个峰: pos, pos+mult_shift, pos+split, pos+split+mult_shift
        return pos_lo, pos_hi + split[1] + shift[1]

    if stype == "biesinger_multiplet":
        lines = spec.get("multiplet_peaks") or [(0.0, 1.0, 1.0)]
        offsets = [float(line[0]) for line in lines]
        split_2p = abs(float(spec.get("split_2p", 15.20)))
        return pos_lo + min(offsets), pos_hi + max(offsets) + split_2p

    if _param(spec, "split") is not None:
        # 自旋-轨道双峰 (含双峰卫星): pos 与 pos + split
        return pos_lo, pos_hi + split[1]

    # 单峰 / 单峰卫星
    return pos_lo, pos_hi


def species_analysis_window(spec):
    """单个物种建议的拟合窗口: 峰位跨度 + 两侧背景余量；无法解析返回 None。"""
    span = species_center_span(spec)
    if span is None:
        return None
    fwhm = _bounds(spec, "fwhm")
    fwhm_max = fwhm[1] if fwhm else 1.0
    margin = max(_MIN_BACKGROUND_MARGIN_EV, _FWHM_MARGIN_FACTOR * fwhm_max)
    return span[0] - margin, span[1] + margin


def element_analysis_window(module, selected_keys):
    """
    单元素窗口。返回 None 表示该元素没有可解析的所选物种，调用方应忽略它
    （不得回退到 DEFAULT_RANGE，否则会把无关能区并进多元素并集窗口）。
    """
    default = getattr(module, "DEFAULT_RANGE", None)
    definitions = getattr(module, "SPECIES_DEFINITIONS", {}) or {}

    pairs = []
    for key in selected_keys or ():
        spec = definitions.get(key)
        if spec is None:
            continue
        centers = species_center_span(spec)
        window = species_analysis_window(spec)
        if centers and window:
            pairs.append((centers, window))

    if not pairs:
        return None

    center_lo = min(c[0] for c, _ in pairs)
    center_hi = max(c[1] for c, _ in pairs)
    derived_lo = min(w[0] for _, w in pairs)
    derived_hi = max(w[1] for _, w in pairs)
    if default and len(default) >= 2:
        d_lo, d_hi = float(default[0]), float(default[1])
        if center_lo >= d_lo - _FIT_EPS and center_hi <= d_hi + _FIT_EPS:
            # 沿用专家给定区间，但**绝不切掉**按物种算出的背景余量：
            # 早期直接返回 DEFAULT_RANGE，只要它的边缘比余量窄，峰尾就会被切
            # （实测 Fe 2p: 默认 706~736 而主峰 708.5、FWHM 1.85~2.8 → R² 0.9315；
            #   扩到 700~740 → 0.9690，同一模型同一背景）。
            return min(d_lo, derived_lo), max(d_hi, derived_hi)

    return derived_lo, derived_hi


def selection_analysis_window(active_selection, modules=None):
    """
    多元素选择 → 并集窗口 (lo, hi)。解析不出任何有效物种时返回 None。
    """
    if not active_selection:
        return None
    if modules is None:
        # 包级单例（由 loader 在 import 时载入一次）；不要在此重新读取 JSON
        from . import ALL_ELEMENT_MODULES as modules

    windows = []
    for sym, keys in active_selection.items():
        module = modules.get(sym)
        if module is None:
            continue
        window = element_analysis_window(module, keys)
        if window:
            windows.append(window)

    if not windows:
        return None
    return min(w[0] for w in windows), max(w[1] for w in windows)


def selection_window_span(active_selection, modules=None):
    """并集窗口的宽度 (eV)；无法解析时返回 0.0。供"跨能区"提示使用。"""
    window = selection_analysis_window(active_selection, modules)
    return 0.0 if not window else float(window[1] - window[0])


__all__ = [
    "species_center_span",
    "species_analysis_window",
    "element_analysis_window",
    "selection_analysis_window",
    "selection_window_span",
]
