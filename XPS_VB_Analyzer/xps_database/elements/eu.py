"""
xps_database/elements/eu.py - Eu (铕) 专属物理规范 (Eu 3d 双峰模型, 裂分距 30.00 eV)
能区窗口: 1115.0 ~ 1175.0 eV
"""
ELEMENT_SYMBOL = "Eu"
ELEMENT_NAME = "Europium (铕·3d)"
DEFAULT_RANGE = (1115.0, 1175.0)

SPECIES_DEFINITIONS = {
    "Eu3+_main": {
        "name": "Eu3+ (Eu2O3 / 晶格三价)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Eu_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Eu3+)',
        "params": [
            {"id": "pos", "label": "Eu3+ 3d5/2 初值 (eV):", "val": 1135.00, "min": 1133.8, "max": 1136.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 2.60, "min": 1.4, "max": 4.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 30.00, "min": 29.80, "max": 30.20, "step": 0.01},
        ]
    },
    "Eu2+_main": {
        "name": "Eu2+ (发光/二价态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Eu_state",
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Eu2+)',
        "params": [
            {"id": "pos", "label": "Eu2+ 3d5/2 初值 (eV):", "val": 1125.50, "min": 1124.0, "max": 1127.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 2.50, "min": 1.4, "max": 3.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 30.00, "min": 29.80, "max": 30.20, "step": 0.01},
        ]
    }
}