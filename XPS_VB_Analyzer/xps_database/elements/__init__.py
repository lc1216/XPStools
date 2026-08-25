"""
xps_database/elements/__init__.py - 动态元素模块聚合注册表
"""
from . import fe
from . import v
from . import mo
from . import p
from . import o
from . import cs
from . import gd
from . import indium
from . import sb
from . import c  # 导入 C 模块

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
    "C": c,      # 注册 C 符号映射
}