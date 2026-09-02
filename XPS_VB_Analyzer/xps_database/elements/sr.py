"""
xps_database/elements/sr.py - Sr (锶) 专属物理规范 (Sr 3d 裂分距 1.78 eV 模型)
"""
ELEMENT_SYMBOL = "Sr"
ELEMENT_NAME = "Strontium (锶·3d)"
DEFAULT_RANGE = (128.0, 142.0)

SPECIES_DEFINITIONS = {
    "Sr2+_main": {
        "name": "Sr2+ (SrTiO3 / 碳酸盐)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Sr_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Sr2+)',
        "params": [
            {"id": "pos", "label": "Sr2+ 3d5/2 初值 (eV):", "val": 133.60, "min": 132.8, "max": 134.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 1.78, "min": 1.72, "max": 1.84, "step": 0.01},
        ]
    },
    "Sr0_metal": {
        "name": "Sr0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Sr_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Sr0)',
        "params": [
            {"id": "pos", "label": "Sr0 3d5/2 初值 (eV):", "val": 131.50, "min": 130.5, "max": 132.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.10, "min": 0.7, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 1.78, "min": 1.72, "max": 1.84, "step": 0.01},
        ]
    }
}