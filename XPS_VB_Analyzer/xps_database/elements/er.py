"""
xps_database/elements/er.py - Er (铒) 专属物理规范 (Er 4d 模型)
能区窗口: 158.0 ~ 182.0 eV
"""
ELEMENT_SYMBOL = "Er"
ELEMENT_NAME = "Erbium (铒·4d)"
DEFAULT_RANGE = (158.0, 182.0)

SPECIES_DEFINITIONS = {
    "Er3+_main": {
        "name": "Er3+ (Er2O3 / 上转换态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Er_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Er3+)',
        "params": [
            {"id": "pos", "label": "Er 4d5/2 初值 (eV):", "val": 168.50, "min": 167.2, "max": 169.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 3.20, "min": 1.6, "max": 5.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.20, "min": 4.80, "max": 5.60, "step": 0.01},
        ]
    }
}