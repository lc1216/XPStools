"""
xps_database/elements/u.py - U (铀) 专属物理规范 (U 4f 裂分距 10.80 eV 模型)
能区窗口: 370.0 ~ 405.0 eV
"""
ELEMENT_SYMBOL = "U"
ELEMENT_NAME = "Uranium (铀·4f)"
DEFAULT_RANGE = (370.0, 405.0)

SPECIES_DEFINITIONS = {
    "U4+_main": {
        "name": "U4+ (UO2 / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "U_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (U4+)',
        "params": [
            {"id": "pos", "label": "U4+ 4f7/2 初值 (eV):", "val": 380.00, "min": 379.2, "max": 380.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.65, "min": 1.0, "max": 2.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 10.80, "min": 10.65, "max": 10.95, "step": 0.01},
        ]
    },
    "U6+_main": {
        "name": "U6+ (UO3 / 铀酰态)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "U_state",
        "branching_ratio": 0.75,
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (U6+)',
        "params": [
            {"id": "pos", "label": "U6+ 4f7/2 初值 (eV):", "val": 381.80, "min": 381.0, "max": 382.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.70, "min": 1.0, "max": 2.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 10.80, "min": 10.65, "max": 10.95, "step": 0.01},
        ]
    }
}