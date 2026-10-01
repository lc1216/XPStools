"""
xps_database/validate.py - 元素数据库契约自检

把"数据必须满足什么"写在一处，并在导入期/应用启动/测试里运行。
errors 表示会让结果**静默出错**的契约违背（未知 type、缺参数、父峰不存在、区间不覆盖…）；
warnings 表示可疑但未必错的数据（缺 RSF、峰位越界、颜色格式异常…）。

依赖以参数传入（modules / supported_types / rsf），便于用注入缺陷的假模块做反向测试。
"""


def _species_span(spec):
    """该物种在参数上下界内可能出现的峰位跨度 (lo, hi)，用于校验 DEFAULT_RANGE。"""
    from .ranges import species_center_span
    return species_center_span(spec)


def _cluster_spans(spans, gap_ev=100.0):
    """把若干能区跨度按"间隔 > gap_ev 即视为不同能区"聚成簇。"""
    clusters = []
    for lo, hi in sorted(spans):
        if clusters and lo - clusters[-1][1] <= gap_ev:
            clusters[-1] = (clusters[-1][0], max(clusters[-1][1], hi))
        else:
            clusters.append((lo, hi))
    return clusters


def validate_database(modules, supported_types=None, rsf=None):
    """
    校验整个元素库，返回 (errors, warnings) 两个字符串列表。

    supported_types: 引擎能真正求值的 type 集合（由 xps_fit_engine 提供，
                     避免 database 反向依赖 engine）；None 表示跳过该项检查。
    rsf: 元素 → 灵敏度因子；None 表示跳过。
    """
    from .registry import SPECIES_TYPES, required_params

    errors, warnings = [], []

    if supported_types is not None:
        supported_types = set(supported_types)

    for sym, mod in (modules or {}).items():
        definitions = getattr(mod, "SPECIES_DEFINITIONS", None)
        if definitions is None:
            errors.append(f"[{sym}] 缺少 SPECIES_DEFINITIONS")
            continue

        default_range = getattr(mod, "DEFAULT_RANGE", None)
        if not default_range or len(default_range) < 2:
            errors.append(f"[{sym}] 缺少合法的 DEFAULT_RANGE")

        if rsf is not None and sym not in rsf:
            warnings.append(f"[{sym}] 缺少 RSF 灵敏度因子（定量时会用 1.0 兜底，比例会偏）")

        spans = []
        grid_seen = {}
        for key, spec in definitions.items():
            tag = f"[{sym}/{key}]"

            type_name = spec.get("type")
            if type_name not in SPECIES_TYPES:
                errors.append(f"{tag} 未注册的 type '{type_name}'（registry.SPECIES_TYPES 中没有）")
                continue
            if supported_types is not None and type_name not in supported_types:
                errors.append(f"{tag} type '{type_name}' 在引擎中没有算子（会静默退化为单峰）")

            ids = [p.get("id") for p in spec.get("params", [])]
            for required in required_params(type_name):
                if required not in ids:
                    errors.append(f"{tag} type '{type_name}' 缺少必需参数 '{required}'")

            if len(ids) != len(set(ids)):
                errors.append(f"{tag} 参数 id 重复: {ids}")

            for p in spec.get("params", []):
                if not (p.get("min") is not None and p.get("max") is not None):
                    continue
                if p["min"] >= p["max"]:
                    errors.append(f"{tag} 参数 '{p.get('id')}' 的 min >= max")
                if not (p["min"] <= p.get("val", p["min"]) <= p["max"]):
                    warnings.append(
                        f"{tag} 参数 '{p.get('id')}' 初值 {p.get('val')} 不在 "
                        f"[{p.get('min')}, {p.get('max')}] 内")

            parent = spec.get("parent_key")
            if parent is not None:
                if parent not in definitions:
                    errors.append(f"{tag} parent_key '{parent}' 在本元素中不存在")
                if not SPECIES_TYPES[type_name].couplable:
                    warnings.append(
                        f"{tag} type '{type_name}' 的参数布局不含比例槽位，声明 parent_key 不会生效")

            grid = spec.get("grid_pos")
            if grid is None:
                warnings.append(f"{tag} 缺少 grid_pos（周期表对话框中会堆在 (0,0)）")
            else:
                grid = tuple(grid) if isinstance(grid, (list, tuple)) else grid
                if grid in grid_seen:
                    errors.append(f"{tag} grid_pos {grid} 与 {grid_seen[grid]} 冲突（勾选框会重叠）")
                grid_seen[grid] = key

            if "name" not in spec:
                errors.append(f"{tag} 缺少 name")
            color = spec.get("color")
            if not (isinstance(color, (tuple, list)) and len(color) == 2):
                warnings.append(f"{tag} color 格式应为 (edge, fill) 二元组")

            span = _species_span(spec)
            if span:
                spans.append(span)

        # 单一能区的模块必须与 DEFAULT_RANGE 对齐；同模块多能区（Ce/Gd/P/Sb/Si 这类）
        # 由 ranges.py 按物种解析窗口，属已知设计，不再报可疑。
        if default_range and len(default_range) >= 2 and spans:
            lo, hi = float(default_range[0]), float(default_range[1])
            clusters = _cluster_spans(spans)
            if len(clusters) == 1:
                c_lo, c_hi = clusters[0]
                if c_hi < lo or c_lo > hi:
                    warnings.append(
                        f"[{sym}] 单一能区 ({c_lo:.1f}~{c_hi:.1f} eV) 与 DEFAULT_RANGE "
                        f"({lo}, {hi}) 完全不相交，窗口/区间数据可能不匹配")

    return errors, warnings


def format_report(errors, warnings, limit=12):
    """把校验结果整理成可直接展示/落盘的文本。"""
    lines = []
    if errors:
        lines.append(f"数据契约错误 {len(errors)} 条:")
        lines += [f"  ✗ {e}" for e in errors[:limit]]
        if len(errors) > limit:
            lines.append(f"  … 另有 {len(errors) - limit} 条")
    if warnings:
        lines.append(f"数据可疑项 {len(warnings)} 条:")
        lines += [f"  ⚠ {w}" for w in warnings[:limit]]
        if len(warnings) > limit:
            lines.append(f"  … 另有 {len(warnings) - limit} 条")
    return "\n".join(lines) if lines else "元素数据库自检通过，无错误与警告。"


__all__ = ["validate_database", "format_report"]
