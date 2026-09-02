"""
xps_database/elements/rh.py - Rh (铑) 专属物理规范 (Rh 3d 裂分距 4.74 eV 模型)
"""
ELEMENT_SYMBOL = "Rh"
ELEMENT_NAME = "Rhodium (铑·3d)"
DEFAULT_RANGE = (302.0, 318.0)

SPECIES_DEFINITIONS = {
    "Rh0_metal": {
        "name": "Rh0 金属态 (~307.2 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Rh_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Rh0)',
        "params": [
            {"id": "pos", "label": "Rh0 3d5/2 初值 (eV):", "val": 307.20, "min": 306.6, "max": 307.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.15, "min": 0.7, "max": 1.9, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.74, "min": 4.68, "max": 4.80, "step": 0.01},
        ]
    },
    "Rh3+_oxide": {
        "name": "Rh3+ (Rh2O3 氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Rh_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Rh3+)',
        "params": [
            {"id": "pos", "label": "Rh3+ 3d5/2 初值 (eV):", "val": 309.60, "min": 308.8, "max": 310.4, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.74, "min": 4.68, "max": 4.80, "step": 0.01},
        ]
    }
}