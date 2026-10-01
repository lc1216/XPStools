"""
xps_database/rsf.py - 相对灵敏度因子表（按谱线）

为什么需要按谱线:
    同一元素不同谱线的灵敏度差好几倍（Cu 2p 与 Cu 3p 完全不是一回事）。早期实现按元素
    给一个值，用户选到非默认谱线时元素比例会系统性偏，而且**报告里看不出来**。

数据形态（data/rsf.json）:
    {"reference": "C 1s = 1.00", "source": "...",
     "factors": {"Cu": {"*": 15.86, "2p": 15.86, "3p": null}, ...}}
    "*" 表示元素级回退值；谱线级键（"2p"/"3d"/...）只在有可靠来源时才填。

查表规则（factor()）:
    1. 给了谱线且该谱线有值 → 用它，note = "谱线级"；
    2. 给了谱线但没有该谱线值 → 回退 "*"，note 明确写出"回退"（报告里会显示 ⚠）；
    3. 连元素级都没有 → 返回 (None, "缺 RSF")，调用方必须显式处理（不再像旧实现那样
       静默用 1.0 兜底，那会让比例悄悄出错）。
"""
import json
import os

_UNKNOWN_LINE = "*"


class RsfTable:
    """按 (元素, 谱线) 查灵敏度因子，并说明取值来源。"""

    def __init__(self, factors, reference="", source="", note=""):
        self.factors = {sym: dict(entry or {}) for sym, entry in (factors or {}).items()}
        self.reference = reference
        self.source = source
        self.note = note

    def __contains__(self, sym):
        return sym in self.factors

    def lines_of(self, sym):
        """该元素已知的谱线（不含 "*"）。"""
        return sorted(k for k in self.factors.get(sym, {}) if k != _UNKNOWN_LINE)

    def element_factor(self, sym):
        return self.factors.get(sym, {}).get(_UNKNOWN_LINE)

    def factor(self, sym, line=None):
        """
        返回 (值或 None, 说明文本)。说明文本用于报告里标注取值级别与回退情况。
        """
        entry = self.factors.get(sym)
        if not entry:
            return None, "缺 RSF"

        if line:
            value = entry.get(line)
            if value is not None:
                return float(value), f"谱线级 ({line})"
            fallback = entry.get(_UNKNOWN_LINE)
            if fallback is not None:
                return float(fallback), f"⚠ 未收录 {line} 谱线值，回退元素级"
            return None, f"缺 RSF ({line})"

        value = entry.get(_UNKNOWN_LINE)
        if value is not None:
            return float(value), "元素级"
        known = self.lines_of(sym)
        if known:
            return float(entry[known[0]]), f"谱线级 ({known[0]})"
        return None, "缺 RSF"

    def as_element_dict(self):
        """元素级视图 {sym: 值}（供旧调用方与校验器使用）。"""
        out = {}
        for sym, entry in self.factors.items():
            value = entry.get(_UNKNOWN_LINE)
            if value is None:
                known = [k for k in entry if k != _UNKNOWN_LINE and entry[k] is not None]
                value = entry[known[0]] if known else None
            if value is not None:
                out[sym] = float(value)
        return out


def load_rsf_table(data_dir=None):
    """从 data/rsf.json 读取；兼容旧的扁平 {"Fe": 10.82} 形态。"""
    base = data_dir or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    path = os.path.join(base, "rsf.json")
    if not os.path.isfile(path):
        return RsfTable({}, note="rsf.json 缺失")
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)

    factors = payload.get("factors", payload)
    normalized = {}
    for sym, entry in factors.items():
        if isinstance(entry, dict):
            normalized[str(sym)] = {str(k): (None if v is None else float(v))
                                    for k, v in entry.items()}
        else:
            normalized[str(sym)] = {_UNKNOWN_LINE: float(entry)}
    return RsfTable(normalized,
                    reference=payload.get("reference", ""),
                    source=payload.get("source", ""),
                    note=payload.get("_note", ""))


__all__ = ["RsfTable", "load_rsf_table", "_UNKNOWN_LINE"]
