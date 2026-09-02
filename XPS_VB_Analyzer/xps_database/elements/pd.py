"""
xps_database/elements/pd.py - Pd (钯) 专属物理规范 (Pd 3d 裂分距 5.26 eV 模型)
"""
ELEMENT_SYMBOL = "Pd"
ELEMENT_NAME = "Palladium (钯·3d)"
DEFAULT_RANGE = (330.0, 346.0)

SPECIES_DEFINITIONS = {
    "Pd0_metal": {
        "name": "Pd0 金属态 (~335.2 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Pd_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Pd0)',
        "params": [
            {"id": "pos", "label": "Pd0 3d5/2 初值 (eV):", "val": 335.20, "min": 334.6, "max": 335.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.15, "min": 0.7, "max": 1.9, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.26, "min": 5.20, "max": 5.32, "step": 0.01},
        ]
    },
    "Pd2+_oxide": {
        "name": "Pd2+ (PdO 氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Pd_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Pd2+)',
        "params": [
            {"id": "pos", "label": "Pd2+ 3d5/2 初值 (eV):", "val": 336.80, "min": 336.2, "max": 337.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.26, "min": 5.20, "max": 5.32, "step": 0.01},
        ]
    }
}