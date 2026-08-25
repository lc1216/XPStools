"""
xps_database/__init__.py - 顶层统一接口导出
"""
from .common import (
    pseudo_voigt, 
    apply_boundary_taper,
    compute_iterative_shirley_bg, 
    compute_custom_anchored_shirley_bg, 
    compute_auto_physical_shirley_bg,
    get_trapz_func
)
from .quantification import calculate_valence_ratios
from .elements import ALL_ELEMENT_MODULES

__all__ = [
    "pseudo_voigt",
    "apply_boundary_taper",
    "compute_iterative_shirley_bg",
    "compute_custom_anchored_shirley_bg",
    "compute_auto_physical_shirley_bg",
    "get_trapz_func",
    "calculate_valence_ratios",
    "ALL_ELEMENT_MODULES"
]