"""
xps_database/elements/ga.py - Ga (镓) 专属物理规范 (Ga 2p 高截面双峰模型)
"""
ELEMENT_SYMBOL = "Ga"
ELEMENT_NAME = "Gallium (镓·2p)"
DEFAULT_RANGE = (1110.0, 1150.0)

SPECIES_DEFINITIONS = {
    "Ga3+_oxide": {
        "name": "Ga3+ (Ga2O3 / 氧化态)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Ga_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ga3+)',
        "params": [
            {"id": "pos", "label": "Ga3+ 2p3/2 初值 (eV):", "val": 1117.80, "min": 1117.0, "max": 1118.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.55, "min": 0.9, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 26.84, "min": 26.70, "max": 27.00, "step": 0.01},
        ]
    },
    "Ga0_metal": {
        "name": "Ga0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Ga_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.20,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ga0)',
        "params": [
            {"id": "pos", "label": "Ga0 2p3/2 初值 (eV):", "val": 1116.50, "min": 1115.8, "max": 1117.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.20, "min": 0.7, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 26.84, "min": 26.70, "max": 27.00, "step": 0.01},
        ]
    }
}