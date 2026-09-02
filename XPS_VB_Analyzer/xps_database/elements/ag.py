"""
xps_database/elements/ag.py - Ag (银) 专属物理规范 (Ag 3d 裂分距 6.00 eV 模型)
"""
ELEMENT_SYMBOL = "Ag"
ELEMENT_NAME = "Silver (银·3d)"
DEFAULT_RANGE = (364.0, 378.0)

SPECIES_DEFINITIONS = {
    "Ag0_metal": {
        "name": "Ag0 金属态 (~368.2 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Ag_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ag0)',
        "params": [
            {"id": "pos", "label": "Ag0 3d5/2 初值 (eV):", "val": 368.25, "min": 367.8, "max": 368.8, "step": 0.02},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 0.85, "min": 0.5, "max": 1.6, "step": 0.02},
            {"id": "split", "label": "裂分能 (Split):", "val": 6.00, "min": 5.95, "max": 6.05, "step": 0.01},
        ]
    },
    "Ag1_oxide": {
        "name": "Ag+ (Ag2O 氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Ag_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ag+)',
        "params": [
            {"id": "pos", "label": "Ag+ 3d5/2 初值 (eV):", "val": 367.60, "min": 367.0, "max": 368.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 6.00, "min": 5.95, "max": 6.05, "step": 0.01},
        ]
    }
}