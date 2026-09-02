"""
xps_database/elements/al.py - Al (铝) 专属物理规范
"""
ELEMENT_SYMBOL = "Al"
ELEMENT_NAME = "Aluminum (铝·2p)"
DEFAULT_RANGE = (68.0, 80.0)

SPECIES_DEFINITIONS = {
    "Al3+_oxide": {
        "name": "Al3+ (Al2O3 / 氧化态)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "Al_state",
        "branching_ratio": 0.50,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Al2O3)',
        "params": [
            {"id": "pos", "label": "Al3+ 2p3/2 初值 (eV):", "val": 74.40, "min": 73.8, "max": 75.3, "step": 0.05},
            {"id": "fwhm", "label": "Al3+ FWHM (eV):", "val": 1.40, "min": 0.9, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.41, "min": 0.38, "max": 0.44, "step": 0.01},
        ]
    },
    "Al0_metal": {
        "name": "Al0 金属箔材",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "Al_state",
        "branching_ratio": 0.50,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Al0)',
        "params": [
            {"id": "pos", "label": "Al0 2p3/2 初值 (eV):", "val": 72.80, "min": 72.2, "max": 73.3, "step": 0.05},
            {"id": "fwhm", "label": "Al0 FWHM (eV):", "val": 0.85, "min": 0.5, "max": 1.6, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.41, "min": 0.38, "max": 0.44, "step": 0.01},
        ]
    }
}