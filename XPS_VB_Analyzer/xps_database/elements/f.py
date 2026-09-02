"""
xps_database/elements/f.py - F (氟) 专属物理规范
"""
ELEMENT_SYMBOL = "F"
ELEMENT_NAME = "Fluorine (氟·1s)"
DEFAULT_RANGE = (680.0, 694.0)

SPECIES_DEFINITIONS = {
    "F_metal": {
        "name": "Metal-F / LiF (无机氟化物)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "F_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (LiF/MF)',
        "params": [
            {"id": "pos", "label": "LiF/M-F 初值 (eV):", "val": 684.80, "min": 684.0, "max": 685.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.45, "min": 0.9, "max": 2.4, "step": 0.05},
        ]
    },
    "F_organic": {
        "name": "C-F / PVDF (有机氟)",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "F_state",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (C-F)',
        "params": [
            {"id": "pos", "label": "C-F 初值 (eV):", "val": 687.80, "min": 686.8, "max": 689.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.55, "min": 0.9, "max": 2.5, "step": 0.05},
        ]
    }
}