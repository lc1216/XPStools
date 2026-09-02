"""
xps_database/elements/zn.py - Zn (锌) 专属物理规范
"""
ELEMENT_SYMBOL = "Zn"
ELEMENT_NAME = "Zinc (锌·2p)"
DEFAULT_RANGE = (1016.0, 1048.0)

SPECIES_DEFINITIONS = {
    "Zn2+_main": {
        "name": "Zn2+ (ZnO / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Zn_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Zn2+)',
        "params": [
            {"id": "pos", "label": "Zn2+ 2p3/2 初值 (eV):", "val": 1021.80, "min": 1021.0, "max": 1022.6, "step": 0.05},
            {"id": "fwhm", "label": "Zn2+ FWHM (eV):", "val": 1.65, "min": 1.0, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 23.10, "min": 22.95, "max": 23.25, "step": 0.01},
        ]
    },
    "Zn0_metal": {
        "name": "Zn0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Zn_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.20,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Zn0)',
        "params": [
            {"id": "pos", "label": "Zn0 2p3/2 初值 (eV):", "val": 1021.50, "min": 1020.8, "max": 1022.2, "step": 0.05},
            {"id": "fwhm", "label": "Zn0 FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 23.10, "min": 22.95, "max": 23.25, "step": 0.01},
        ]
    }
}