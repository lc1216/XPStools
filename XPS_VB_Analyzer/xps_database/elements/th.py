"""
xps_database/elements/th.py - Th (钍) 专属物理规范 (Th 4f 裂分距 9.30 eV 模型)
能区窗口: 82.0 ~ 98.0 eV
"""
ELEMENT_SYMBOL = "Th"
ELEMENT_NAME = "Thorium (钍·4f)"
DEFAULT_RANGE = (82.0, 98.0)

SPECIES_DEFINITIONS = {
    "Th4+_oxide": {
        "name": "Th4+ (ThO2 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Th_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Th4+)',
        "params": [
            {"id": "pos", "label": "Th4+ 4f7/2 初值 (eV):", "val": 85.60, "min": 84.8, "max": 86.4, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 9.30, "min": 9.20, "max": 9.40, "step": 0.01},
        ]
    },
    "Th0_metal": {
        "name": "Th0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Th_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Th0)',
        "params": [
            {"id": "pos", "label": "Th0 4f7/2 初值 (eV):", "val": 84.20, "min": 83.5, "max": 85.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.20, "min": 0.7, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 9.30, "min": 9.20, "max": 9.40, "step": 0.01},
        ]
    }
}