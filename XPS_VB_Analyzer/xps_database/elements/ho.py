"""
xps_database/elements/ho.py - Ho (钬) 专属物理规范 (Ho 4d 模型)
能区窗口: 150.0 ~ 175.0 eV
"""
ELEMENT_SYMBOL = "Ho"
ELEMENT_NAME = "Holmium (钬·4d)"
DEFAULT_RANGE = (150.0, 175.0)

SPECIES_DEFINITIONS = {
    "Ho3+_main": {
        "name": "Ho3+ (Ho2O3 / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Ho_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ho3+)',
        "params": [
            {"id": "pos", "label": "Ho 4d5/2 初值 (eV):", "val": 160.80, "min": 159.5, "max": 162.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 3.30, "min": 1.6, "max": 5.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.00, "min": 4.60, "max": 5.40, "step": 0.01},
        ]
    }
}