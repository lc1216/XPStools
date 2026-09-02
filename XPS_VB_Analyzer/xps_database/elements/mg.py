"""
xps_database/elements/mg.py - Mg (镁) 专属物理规范 (Mg 2p 双峰模型)
"""
ELEMENT_SYMBOL = "Mg"
ELEMENT_NAME = "Magnesium (镁·2p)"
DEFAULT_RANGE = (45.0, 56.0)

SPECIES_DEFINITIONS = {
    "Mg2+_oxide": {
        "name": "Mg2+ (MgO / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "Mg_state",
        "branching_ratio": 0.50,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Mg2+)',
        "params": [
            {"id": "pos", "label": "Mg2+ 2p3/2 (eV):", "val": 50.40, "min": 49.5, "max": 51.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.28, "min": 0.25, "max": 0.32, "step": 0.01},
        ]
    },
    "Mg0_metal": {
        "name": "Mg0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "Mg_state",
        "branching_ratio": 0.50,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Mg0)',
        "params": [
            {"id": "pos", "label": "Mg0 2p3/2 (eV):", "val": 49.50, "min": 48.8, "max": 50.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 0.95, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.28, "min": 0.25, "max": 0.32, "step": 0.01},
        ]
    }
}