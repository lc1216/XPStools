"""
xps_database/__init__.py - XPS Database Package Top-Level Exports
"""
from .common import pseudo_voigt, compute_iterative_shirley_bg, get_trapz_func
from .elements import ELEMENT_DATABASE

__all__ = [
    "pseudo_voigt",
    "compute_iterative_shirley_bg",
    "get_trapz_func",
    "ELEMENT_DATABASE"
]