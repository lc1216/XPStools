"""
xps_database/elements/se.py - Se (硒) 专属物理规范 (Se 3d 裂分距 0.86 eV 模型)
"""
ELEMENT_SYMBOL = "Se"
ELEMENT_NAME = "Selenium (硒·3d)"
DEFAULT_RANGE = (50.0, 62.0)

SPECIES_DEFINITIONS = {
    "Se2_selenide": {
        "name": "Se2- (金属硒化物)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Se_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Se2-)',
        "params": [
            {"id": "pos", "label": "Se2- 3d5/2 初值 (eV):", "val": 54.40, "min": 53.6, "max": 54.9, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.86, "min": 0.82, "max": 0.90, "step": 0.01},
        ]
    },
    "Se0_metal": {
        "name": "Se0 单质硒",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Se_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Se0)',
        "params": [
            {"id": "pos", "label": "Se0 3d5/2 初值 (eV):", "val": 55.20, "min": 54.8, "max": 55.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.15, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.86, "min": 0.82, "max": 0.90, "step": 0.01},
        ]
    },
    "Se4+_oxide": {
        "name": "Se4+ (SeO2 氧化态)",
        "grid_pos": (2, 0),
        "type": "doublet_d",
        "category": "Se_state",
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Se4+)',
        "params": [
            {"id": "pos", "label": "Se4+ 3d5/2 初值 (eV):", "val": 59.00, "min": 58.2, "max": 59.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.86, "min": 0.82, "max": 0.90, "step": 0.01},
        ]
    }
}