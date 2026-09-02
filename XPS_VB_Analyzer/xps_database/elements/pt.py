"""
xps_database/elements/pt.py - Pt (铂) 专属物理规范 (Pt 4f 裂分距 3.33 eV 模型)
"""
ELEMENT_SYMBOL = "Pt"
ELEMENT_NAME = "Platinum (铂·4f)"
DEFAULT_RANGE = (68.0, 82.0)

SPECIES_DEFINITIONS = {
    "Pt0_metal": {
        "name": "Pt0 金属态 (~71.2 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Pt_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Pt0)',
        "params": [
            {"id": "pos", "label": "Pt0 4f7/2 初值 (eV):", "val": 71.20, "min": 70.6, "max": 71.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.15, "min": 0.7, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.33, "min": 3.28, "max": 3.38, "step": 0.01},
        ]
    },
    "Pt2+_oxide": {
        "name": "Pt2+ (PtO 氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Pt_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Pt2+)',
        "params": [
            {"id": "pos", "label": "Pt2+ 4f7/2 初值 (eV):", "val": 72.40, "min": 71.8, "max": 73.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.33, "min": 3.28, "max": 3.38, "step": 0.01},
        ]
    },
    "Pt4+_oxide": {
        "name": "Pt4+ (PtO2 氧化态)",
        "grid_pos": (2, 0),
        "type": "doublet_f",
        "category": "Pt_state",
        "branching_ratio": 0.75,
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Pt4+)',
        "params": [
            {"id": "pos", "label": "Pt4+ 4f7/2 初值 (eV):", "val": 74.80, "min": 74.0, "max": 75.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.33, "min": 3.28, "max": 3.38, "step": 0.01},
        ]
    }
}