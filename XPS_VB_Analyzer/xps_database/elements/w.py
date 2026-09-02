"""
xps_database/elements/w.py - W (钨) 专属物理规范 (W 4f 裂分距 2.18 eV 模型)
"""
ELEMENT_SYMBOL = "W"
ELEMENT_NAME = "Tungsten (钨·4f)"
DEFAULT_RANGE = (30.0, 42.0)

SPECIES_DEFINITIONS = {
    "W6+_oxide": {
        "name": "W6+ (WO3 氧化态)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "W_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (W6+)',
        "params": [
            {"id": "pos", "label": "W6+ 4f7/2 初值 (eV):", "val": 35.60, "min": 35.0, "max": 36.4, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.25, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.18, "min": 2.12, "max": 2.24, "step": 0.01},
        ]
    },
    "W4+_oxide": {
        "name": "W4+ (WO2 亚氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "W_state",
        "branching_ratio": 0.75,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (W4+)',
        "params": [
            {"id": "pos", "label": "W4+ 4f7/2 初值 (eV):", "val": 32.80, "min": 32.2, "max": 33.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.30, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.18, "min": 2.12, "max": 2.24, "step": 0.01},
        ]
    },
    "W0_metal": {
        "name": "W0 金属态",
        "grid_pos": (2, 0),
        "type": "doublet_f",
        "category": "W_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (W0)',
        "params": [
            {"id": "pos", "label": "W0 4f7/2 初值 (eV):", "val": 31.40, "min": 30.8, "max": 32.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 0.90, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.18, "min": 2.12, "max": 2.24, "step": 0.01},
        ]
    }
}