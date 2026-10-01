"""
xps_database/__init__.py - 顶层统一接口导出

元素规范数据以 xps_database/data/elements/*.json 为唯一真源（见 loader.py + schema/）。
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
from .ranges import (
    element_analysis_window,
    selection_analysis_window,
    selection_window_span,
    species_analysis_window,
    species_center_span,
)
from .registry import SPECIES_TYPES, get_species_type, is_couplable, n_params_for, required_params
from .loader import DatabaseError, ElementModule, load_elements, load_rsf
from .validate import format_report, validate_database

ALL_ELEMENT_MODULES = load_elements()
RSF_FACTORS = load_rsf()

__all__ = [
    "pseudo_voigt",
    "apply_boundary_taper",
    "compute_iterative_shirley_bg",
    "compute_custom_anchored_shirley_bg",
    "compute_auto_physical_shirley_bg",
    "get_trapz_func",
    "calculate_valence_ratios",
    "element_analysis_window",
    "selection_analysis_window",
    "selection_window_span",
    "species_analysis_window",
    "species_center_span",
    "SPECIES_TYPES",
    "get_species_type",
    "is_couplable",
    "n_params_for",
    "required_params",
    "DatabaseError",
    "ElementModule",
    "load_elements",
    "load_rsf",
    "format_report",
    "validate_database",
    "ALL_ELEMENT_MODULES",
    "RSF_FACTORS",
]