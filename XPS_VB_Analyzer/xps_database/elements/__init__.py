"""
xps_database/elements/__init__.py - 动态元素模块聚合注册表
"""
from . import fe, v, mo, p, o, cs, gd, indium, sb, c, y, s, si, sc
from . import n   # 导入 N 模块

ALL_ELEMENT_MODULES = {
    "Fe": fe,
    "V": v,
    "Mo": mo,
    "P": p,
    "O": o,
    "Cs": cs,
    "Gd": gd,
    "In": indium,
    "Sb": sb,
    "C": c,
    "Y": y,
    "S": s,
    "Si": si,
    "Sc": sc,
    "N": n,       # 注册 N 符号映射
}