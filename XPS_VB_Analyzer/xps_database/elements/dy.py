"""
xps_database/elements/dy.py - Dy (镝) 专属物理规范 (Dy 4d 模型)
能区窗口: 145.0 ~ 170.0 eV
"""
ELEMENT_SYMBOL = "Dy"
ELEMENT_NAME = "Dysprosium (镝·4d)"
DEFAULT_RANGE = (145.0, 170.0)

SPECIES_DEFINITIONS = {
    "Dy3+_main": {
        "name": "Dy3+ (Dy2O3 / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Dy_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Dy3+)',
        "params": [
            {"id": "pos", "label": "Dy 4d5/2 初值 (eV):", "val": 153.50, "min": 152.0, "max": 155.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 3.40, "min": 1.8, "max": 5.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.80, "min": 4.40, "max": 5.20, "step": 0.01},
        ]
    }
}