"""
xps_database/elements/os.py - Os (锇) 专属物理规范 (Os 4f 裂分距 2.72 eV 模型)
能区窗口: 48.0 ~ 62.0 eV
"""
ELEMENT_SYMBOL = "Os"
ELEMENT_NAME = "Osmium (锇·4f)"
DEFAULT_RANGE = (48.0, 62.0)

SPECIES_DEFINITIONS = {
    "Os0_metal": {
        "name": "Os0 金属态 (~50.8 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Os_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Os0)',
        "params": [
            {"id": "pos", "label": "Os0 4f7/2 初值 (eV):", "val": 50.80, "min": 50.2, "max": 51.4, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.10, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.72, "min": 2.68, "max": 2.76, "step": 0.01},
        ]
    },
    "Os4+_oxide": {
        "name": "Os4+ (OsO2 氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Os_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Os4+)',
        "params": [
            {"id": "pos", "label": "Os4+ 4f7/2 初值 (eV):", "val": 53.40, "min": 52.6, "max": 54.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.72, "min": 2.68, "max": 2.76, "step": 0.01},
        ]
    }
}