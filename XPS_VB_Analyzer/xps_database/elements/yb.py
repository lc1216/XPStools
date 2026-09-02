"""
xps_database/elements/yb.py - Yb (镱) 专属物理规范 (Yb 4d 模型, 裂分距 8.80 eV)
能区窗口: 175.0 ~ 205.0 eV
"""
ELEMENT_SYMBOL = "Yb"
ELEMENT_NAME = "Ytterbium (镱·4d)"
DEFAULT_RANGE = (175.0, 205.0)

SPECIES_DEFINITIONS = {
    "Yb3+_main": {
        "name": "Yb3+ (Yb2O3 / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Yb_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Yb3+)',
        "params": [
            {"id": "pos", "label": "Yb3+ 4d5/2 初值 (eV):", "val": 185.00, "min": 183.8, "max": 186.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 3.20, "min": 1.6, "max": 5.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 8.80, "min": 8.50, "max": 9.10, "step": 0.01},
        ]
    },
    "Yb2+_main": {
        "name": "Yb2+ (二价还原态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Yb_state",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Yb2+)',
        "params": [
            {"id": "pos", "label": "Yb2+ 4d5/2 初值 (eV):", "val": 181.50, "min": 180.2, "max": 182.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 2.60, "min": 1.4, "max": 4.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 8.80, "min": 8.50, "max": 9.10, "step": 0.01},
        ]
    }
}