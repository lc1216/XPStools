"""
xps_database/elements/br.py - Br (溴) 专属物理规范 (Br 3d 双峰模型)
能区窗口: 64.0 ~ 75.0 eV
"""
ELEMENT_SYMBOL = "Br"
ELEMENT_NAME = "Bromine (溴·3d)"
DEFAULT_RANGE = (64.0, 75.0)

SPECIES_DEFINITIONS = {
    # 1. Br- 离子态 (固态电解质/卤化物骨架/LiBr) -> 专属海青蓝 (Royal Blue)
    "Br_inorganic": {
        "name": "Br- (无机溴化物/骨架)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Br_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Br-)',
        "params": [
            {"id": "pos", "label": "Br- 3d5/2 初值 (eV):", "val": 68.60, "min": 68.0, "max": 69.4, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 1.05, "min": 1.00, "max": 1.10, "step": 0.01},
        ]
    },

    # 2. C-Br 有机共价溴态 -> 专属翡翠绿 (Emerald Green)
    "Br_organic": {
        "name": "C-Br (有机溴)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Br_state",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (C-Br)',
        "params": [
            {"id": "pos", "label": "C-Br 3d5/2 (eV):", "val": 70.40, "min": 69.8, "max": 71.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.30, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 1.05, "min": 1.00, "max": 1.10, "step": 0.01},
        ]
    }
}