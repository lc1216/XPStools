"""
xps_database/elements/__init__.py - 自动化聚合所有元素模块配置
"""
from .fe import CONFIG as FE_CONFIG
from .p import CONFIG as P_CONFIG
from .v import CONFIG as V_CONFIG
from .mo import CONFIG as MO_CONFIG

ELEMENT_DATABASE = {}
ELEMENT_DATABASE.update(FE_CONFIG)
ELEMENT_DATABASE.update(P_CONFIG)
ELEMENT_DATABASE.update(V_CONFIG)
ELEMENT_DATABASE.update(MO_CONFIG)