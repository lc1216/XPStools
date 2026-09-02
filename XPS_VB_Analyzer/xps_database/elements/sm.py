"""
xps_database/elements/sm.py - Sm (钐) 专属物理规范 (Sm 3d 双峰模型, 裂分距 27.00 eV)
能区窗口: 1070.0 ~ 1120.0 eV
"""
ELEMENT_SYMBOL = "Sm"
ELEMENT_NAME = "Samarium (钐·3d)"
DEFAULT_RANGE = (1070.0, 1120.0)

SPECIES_DEFINITIONS = {
    "Sm3+_main": {
        "name": "Sm3+ (Sm2O3 / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Sm_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Sm3+)',
        "params": [
            {"id": "pos", "label": "Sm3+ 3d5/2 初值 (eV):", "val": 1083.50, "min": 1082.5, "max": 1084.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 2.60, "min": 1.5, "max": 4.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 27.00, "min": 26.80, "max": 27.20, "step": 0.01},
        ]
    },
    "Sm2+_main": {
        "name": "Sm2+ (还原态/混合价)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Sm_state",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Sm2+)',
        "params": [
            {"id": "pos", "label": "Sm2+ 3d5/2 初值 (eV):", "val": 1079.20, "min": 1078.0, "max": 1080.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 2.40, "min": 1.4, "max": 3.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 27.00, "min": 26.80, "max": 27.20, "step": 0.01},
        ]
    }
}