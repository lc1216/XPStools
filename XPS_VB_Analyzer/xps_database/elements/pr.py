"""
xps_database/elements/pr.py - Pr (镨) 专属物理规范 (Pr 3d 双峰模型, 裂分距 20.40 eV)
能区窗口: 924.0 ~ 962.0 eV
"""
ELEMENT_SYMBOL = "Pr"
ELEMENT_NAME = "Praseodymium (镨·3d)"
DEFAULT_RANGE = (924.0, 962.0)

SPECIES_DEFINITIONS = {
    "Pr3+_main": {
        "name": "Pr3+ (Pr2O3 / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Pr_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Pr3+)',
        "params": [
            {"id": "pos", "label": "Pr3+ 3d5/2 初值 (eV):", "val": 933.20, "min": 932.0, "max": 934.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 2.40, "min": 1.2, "max": 3.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 20.40, "min": 20.20, "max": 20.60, "step": 0.01},
        ]
    },
    "Pr4+_main": {
        "name": "Pr4+ (PrO2 / 高氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Pr_state",
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Pr4+)',
        "params": [
            {"id": "pos", "label": "Pr4+ 3d5/2 初值 (eV):", "val": 935.00, "min": 934.0, "max": 936.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 2.60, "min": 1.4, "max": 4.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 20.40, "min": 20.20, "max": 20.60, "step": 0.01},
        ]
    }
}