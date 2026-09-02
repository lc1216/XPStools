"""
xps_database/elements/re.py - Re (铼) 专属物理规范 (Re 4f f轨道模型, 裂分距 2.43 eV)
能区窗口: 38.0 ~ 52.0 eV
"""
ELEMENT_SYMBOL = "Re"
ELEMENT_NAME = "Rhenium (铼·4f)"
DEFAULT_RANGE = (38.0, 52.0)

SPECIES_DEFINITIONS = {
    "Re0_metal": {
        "name": "Re0 金属态 (~40.5 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Re_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Re0)',
        "params": [
            {"id": "pos", "label": "Re0 4f7/2 初值 (eV):", "val": 40.50, "min": 39.8, "max": 41.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.05, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.43, "min": 2.38, "max": 2.48, "step": 0.01},
        ]
    },
    "Re4+_oxide": {
        "name": "Re4+ (ReO2 氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Re_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Re4+)',
        "params": [
            {"id": "pos", "label": "Re4+ 4f7/2 初值 (eV):", "val": 42.80, "min": 42.0, "max": 43.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.43, "min": 2.38, "max": 2.48, "step": 0.01},
        ]
    },
    "Re7+_oxide": {
        "name": "Re7+ (Re2O7 高氧化态)",
        "grid_pos": (2, 0),
        "type": "doublet_f",
        "category": "Re_state",
        "branching_ratio": 0.75,
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Re7+)',
        "params": [
            {"id": "pos", "label": "Re7+ 4f7/2 初值 (eV):", "val": 46.80, "min": 46.0, "max": 47.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.43, "min": 2.38, "max": 2.48, "step": 0.01},
        ]
    }
}