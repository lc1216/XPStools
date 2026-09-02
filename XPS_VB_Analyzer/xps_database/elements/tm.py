"""
xps_database/elements/tm.py - Tm (铥) 专属物理规范 (Tm 4d 模型)
能区窗口: 165.0 ~ 190.0 eV
"""
ELEMENT_SYMBOL = "Tm"
ELEMENT_NAME = "Thulium (铥·4d)"
DEFAULT_RANGE = (165.0, 190.0)

SPECIES_DEFINITIONS = {
    "Tm3+_main": {
        "name": "Tm3+ (Tm2O3 / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Tm_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Tm3+)',
        "params": [
            {"id": "pos", "label": "Tm 4d5/2 初值 (eV):", "val": 176.20, "min": 175.0, "max": 177.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 3.00, "min": 1.5, "max": 4.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.40, "min": 5.00, "max": 5.80, "step": 0.01},
        ]
    }
}