"""
xps_database/elements/ir.py - Ir (铱) 专属物理规范 (Ir 4f 裂分距 2.95 eV 模型)
"""
ELEMENT_SYMBOL = "Ir"
ELEMENT_NAME = "Iridium (铱·4f)"
DEFAULT_RANGE = (58.0, 72.0)

SPECIES_DEFINITIONS = {
    "Ir0_metal": {
        "name": "Ir0 金属态 (~60.9 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Ir_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ir0)',
        "params": [
            {"id": "pos", "label": "Ir0 4f7/2 初值 (eV):", "val": 60.90, "min": 60.4, "max": 61.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.10, "min": 0.6, "max": 1.9, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.95, "min": 2.90, "max": 3.00, "step": 0.01},
        ]
    },
    "Ir4+_oxide": {
        "name": "Ir4+ (IrO2 氧化态/OER活性态)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Ir_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ir4+)',
        "params": [
            {"id": "pos", "label": "Ir4+ 4f7/2 初值 (eV):", "val": 62.50, "min": 61.8, "max": 63.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.95, "min": 2.90, "max": 3.00, "step": 0.01},
        ]
    }
}