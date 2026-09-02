"""
xps_database/elements/as_elem.py - As (砷) 专属物理规范 (As 3d 双峰模型, 裂分距 0.70 eV)
能区窗口: 38.0 ~ 49.0 eV
"""
ELEMENT_SYMBOL = "As"
ELEMENT_NAME = "Arsenic (砷·3d)"
DEFAULT_RANGE = (38.0, 49.0)

SPECIES_DEFINITIONS = {
    "As3_arsenide": {
        "name": "As3- (GaAs / 砷化物)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "As_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (As3-)',
        "params": [
            {"id": "pos", "label": "As 3d5/2 初值 (eV):", "val": 41.20, "min": 40.5, "max": 42.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.15, "min": 0.6, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.70, "min": 0.66, "max": 0.74, "step": 0.01},
        ]
    },
    "As3+_oxide": {
        "name": "As3+ (As2O3 氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "As_state",
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (As3+)',
        "params": [
            {"id": "pos", "label": "As3+ 3d5/2 (eV):", "val": 44.30, "min": 43.5, "max": 45.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.70, "min": 0.66, "max": 0.74, "step": 0.01},
        ]
    }
}