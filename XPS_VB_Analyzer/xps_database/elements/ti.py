"""
xps_database/elements/ti.py - Ti (钛) 专属物理规范
"""
ELEMENT_SYMBOL = "Ti"
ELEMENT_NAME = "Titanium (钛·2p)"
DEFAULT_RANGE = (450.0, 468.0)

SPECIES_DEFINITIONS = {
    "Ti4+_main": {
        "name": "Ti4+ (TiO2 晶格四价)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Ti_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ti4+)',
        "params": [
            {"id": "pos", "label": "Ti4+ 2p3/2 初值 (eV):", "val": 458.60, "min": 458.0, "max": 459.5, "step": 0.05},
            {"id": "fwhm", "label": "Ti4+ FWHM (eV):", "val": 1.30, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.70, "min": 5.60, "max": 5.80, "step": 0.01},
        ]
    },
    "Ti3+_main": {
        "name": "Ti3+ (亚氧化物/缺陷态)",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Ti_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Ti3+)',
        "params": [
            {"id": "pos", "label": "Ti3+ 2p3/2 初值 (eV):", "val": 457.00, "min": 456.2, "max": 457.8, "step": 0.05},
            {"id": "fwhm", "label": "Ti3+ FWHM (eV):", "val": 1.50, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.70, "min": 5.60, "max": 5.80, "step": 0.01},
        ]
    },
    "Ti0_metal": {
        "name": "Ti0 金属态",
        "grid_pos": (2, 0),
        "type": "doublet_p_fe",
        "category": "Ti_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.20,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ti0)',
        "params": [
            {"id": "pos", "label": "Ti0 2p3/2 初值 (eV):", "val": 453.80, "min": 453.0, "max": 454.6, "step": 0.05},
            {"id": "fwhm", "label": "Ti0 FWHM (eV):", "val": 1.10, "min": 0.7, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 6.10, "min": 6.00, "max": 6.25, "step": 0.01},
        ]
    }
}