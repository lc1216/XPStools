"""
xps_database/elements/li.py - Li (锂) 专属物理规范
"""
ELEMENT_SYMBOL = "Li"
ELEMENT_NAME = "Lithium (锂·1s)"
DEFAULT_RANGE = (50.0, 62.0)

SPECIES_DEFINITIONS = {
    "Li_SEI": {
        "name": "Li2CO3 / Li2O (含氧盐)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "Li_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Li2CO3/O)',
        "params": [
            {"id": "pos", "label": "Li2CO3/Li2O (eV):", "val": 55.00, "min": 54.4, "max": 55.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.4, "step": 0.05},
        ]
    },
    "Li_fluoride": {
        "name": "LiF (氟化锂)",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "Li_state",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (LiF)',
        "params": [
            {"id": "pos", "label": "LiF (eV):", "val": 55.80, "min": 55.2, "max": 56.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.4, "step": 0.05},
        ]
    },
    "Li0_metal": {
        "name": "Li0 金属单质",
        "grid_pos": (2, 0),
        "type": "singlet",
        "category": "Li_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Li0)',
        "params": [
            {"id": "pos", "label": "Li0 (eV):", "val": 54.80, "min": 54.0, "max": 55.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.20, "min": 0.7, "max": 2.0, "step": 0.05},
        ]
    }
}