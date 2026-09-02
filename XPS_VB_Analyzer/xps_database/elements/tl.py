"""
xps_database/elements/tl.py - Tl (铊) 专属物理规范 (Tl 4f f轨道模型, 裂分距 4.40 eV)
能区窗口: 114.0 ~ 130.0 eV
"""
ELEMENT_SYMBOL = "Tl"
ELEMENT_NAME = "Thallium (铊·4f)"
DEFAULT_RANGE = (114.0, 130.0)

SPECIES_DEFINITIONS = {
    "Tl1+_oxide": {
        "name": "Tl+ (Tl2O / 氧化态)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Tl_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Tl+)',
        "params": [
            {"id": "pos", "label": "Tl+ 4f7/2 初值 (eV):", "val": 118.60, "min": 117.8, "max": 119.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.30, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.40, "min": 4.32, "max": 4.48, "step": 0.01},
        ]
    },
    "Tl0_metal": {
        "name": "Tl0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Tl_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Tl0)',
        "params": [
            {"id": "pos", "label": "Tl0 4f7/2 初值 (eV):", "val": 117.80, "min": 117.0, "max": 118.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.10, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.40, "min": 4.32, "max": 4.48, "step": 0.01},
        ]
    }
}