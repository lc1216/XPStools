"""
xps_database/elements/pb.py - Pb (铅) 专属物理规范 (Pb 4f 裂分距 4.86 eV 模型)
"""
ELEMENT_SYMBOL = "Pb"
ELEMENT_NAME = "Lead (铅·4f)"
DEFAULT_RANGE = (134.0, 148.0)

SPECIES_DEFINITIONS = {
    "Pb2+_halide": {
        "name": "Pb2+ (钙钛矿/氧化态)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Pb_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Pb2+)',
        "params": [
            {"id": "pos", "label": "Pb2+ 4f7/2 初值 (eV):", "val": 138.40, "min": 137.6, "max": 139.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.25, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.86, "min": 4.80, "max": 4.92, "step": 0.01},
        ]
    },
    "Pb0_metal": {
        "name": "Pb0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Pb_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Pb0)',
        "params": [
            {"id": "pos", "label": "Pb0 4f7/2 初值 (eV):", "val": 136.60, "min": 135.8, "max": 137.4, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.10, "min": 0.7, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.86, "min": 4.80, "max": 4.92, "step": 0.01},
        ]
    }
}