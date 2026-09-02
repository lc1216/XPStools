"""
xps_database/elements/ba.py - Ba (钡) 专属物理规范 (Ba 3d 裂分距 15.30 eV 模型)
"""
ELEMENT_SYMBOL = "Ba"
ELEMENT_NAME = "Barium (钡·3d)"
DEFAULT_RANGE = (772.0, 802.0)

SPECIES_DEFINITIONS = {
    "Ba2+_main": {
        "name": "Ba2+ (BaTiO3 / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Ba_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ba2+)',
        "params": [
            {"id": "pos", "label": "Ba2+ 3d5/2 初值 (eV):", "val": 779.80, "min": 778.8, "max": 780.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.50, "min": 0.9, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.30, "min": 15.15, "max": 15.45, "step": 0.01},
        ]
    },
    "Ba0_metal": {
        "name": "Ba0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Ba_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ba0)',
        "params": [
            {"id": "pos", "label": "Ba0 3d5/2 初值 (eV):", "val": 777.60, "min": 776.8, "max": 778.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.20, "min": 0.7, "max": 1.9, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.30, "min": 15.15, "max": 15.45, "step": 0.01},
        ]
    }
}