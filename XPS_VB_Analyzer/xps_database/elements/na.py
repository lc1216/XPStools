"""
xps_database/elements/na.py - Na (钠) 专属物理规范 (Na 1s 单峰模型)
"""
ELEMENT_SYMBOL = "Na"
ELEMENT_NAME = "Sodium (钠·1s)"
DEFAULT_RANGE = (1066.0, 1076.0)

SPECIES_DEFINITIONS = {
    "Na_salt": {
        "name": "Na+ (晶格钠/盐类)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "Na_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Na+)',
        "params": [
            {"id": "pos", "label": "Na+ 1s 初值 (eV):", "val": 1071.60, "min": 1070.5, "max": 1072.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.4, "step": 0.05},
        ]
    },
    "Na0_metal": {
        "name": "Na0 金属态",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "Na_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Na0)',
        "params": [
            {"id": "pos", "label": "Na0 1s 初值 (eV):", "val": 1071.00, "min": 1070.0, "max": 1072.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.20, "min": 0.7, "max": 2.0, "step": 0.05},
        ]
    }
}