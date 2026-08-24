"""
xps_database/elements/__init__.py - 自动聚合所有单元素模块
"""
from . import v, o, fe, p, mo

ALL_ELEMENT_MODULES = {
    "V": v,
    "O": o,
    "Fe": fe,
    "P": p,
    "Mo": mo,
}