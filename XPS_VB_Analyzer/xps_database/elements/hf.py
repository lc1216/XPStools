"""
xps_database/elements/hf.py - Hf (铪) 专属物理规范 (Hf 4f 裂分距 1.66 eV 模型)
"""
ELEMENT_SYMBOL = "Hf"
ELEMENT_NAME = "Hafnium (铪·4f)"
DEFAULT_RANGE = (12.0, 24.0)

SPECIES_DEFINITIONS = {
    "Hf4+_oxide": {
        "name": "Hf4+ (HfO2 氧化态)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Hf_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Hf4+)',
        "params": [
            {"id": "pos", "label": "Hf4+ 4f7/2 初值 (eV):", "val": 16.80, "min": 16.2, "max": 17.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.30, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 1.66, "min": 1.60, "max": 1.72, "step": 0.01},
        ]
    },
    "Hf0_metal": {
        "name": "Hf0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Hf_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Hf0)',
        "params": [
            {"id": "pos", "label": "Hf0 4f7/2 初值 (eV):", "val": 14.30, "min": 13.8, "max": 14.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 0.95, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 1.66, "min": 1.60, "max": 1.72, "step": 0.01},
        ]
    }
}