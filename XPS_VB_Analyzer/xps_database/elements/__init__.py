"""
xps_database/elements/__init__.py - 动态元素模块聚合注册表
"""
from . import fe
from . import v
from . import mo
from . import p
from . import o
from . import cs

ALL_ELEMENT_MODULES = {
    "Fe": fe,
    "V": v,
    "Mo": mo,
    "P": p,
    "O": o,
    "Cs": cs,
}