"""
xps_database/elements/tb.py - Tb (铽) 专属物理规范 (Tb 4d 模型)
能区窗口: 140.0 ~ 165.0 eV
"""
ELEMENT_SYMBOL = "Tb"
ELEMENT_NAME = "Terbium (铽·4d)"
DEFAULT_RANGE = (140.0, 165.0)

SPECIES_DEFINITIONS = {
    "Tb3+_main": {
        "name": "Tb3+ (Tb2O3 / 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Tb_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Tb3+)',
        "params": [
            {"id": "pos", "label": "Tb 4d5/2 初值 (eV):", "val": 150.50, "min": 149.2, "max": 151.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 3.20, "min": 1.6, "max": 5.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.50, "min": 4.20, "max": 4.80, "step": 0.01},
        ]
    }
}