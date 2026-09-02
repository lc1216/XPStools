"""
xps_database/elements/cd.py - Cd (镉) 专属物理规范 (Cd 3d 双峰模型, 裂分距 6.74 eV)
能区窗口: 400.0 ~ 418.0 eV
"""
ELEMENT_SYMBOL = "Cd"
ELEMENT_NAME = "Cadmium (镉·3d)"
DEFAULT_RANGE = (400.0, 418.0)

SPECIES_DEFINITIONS = {
    "Cd2+_main": {
        "name": "Cd2+ (CdS / CdO 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Cd_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Cd2+)',
        "params": [
            {"id": "pos", "label": "Cd2+ 3d5/2 初值 (eV):", "val": 405.20, "min": 404.2, "max": 406.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 6.74, "min": 6.65, "max": 6.85, "step": 0.01},
        ]
    },
    "Cd0_metal": {
        "name": "Cd0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Cd_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Cd0)',
        "params": [
            {"id": "pos", "label": "Cd0 3d5/2 初值 (eV):", "val": 404.40, "min": 403.5, "max": 405.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.05, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 6.74, "min": 6.65, "max": 6.85, "step": 0.01},
        ]
    }
}