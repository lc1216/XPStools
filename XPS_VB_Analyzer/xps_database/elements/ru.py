"""
xps_database/elements/ru.py - Ru (钌) 专属物理规范 (Ru 3d 裂分距 4.17 eV 模型)
"""
ELEMENT_SYMBOL = "Ru"
ELEMENT_NAME = "Ruthenium (钌·3d)"
DEFAULT_RANGE = (278.0, 290.0)

SPECIES_DEFINITIONS = {
    "Ru0_metal": {
        "name": "Ru0 金属态 (~280.0 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Ru_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ru0)',
        "params": [
            {"id": "pos", "label": "Ru0 3d5/2 初值 (eV):", "val": 280.00, "min": 279.4, "max": 280.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.15, "min": 0.7, "max": 1.9, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.17, "min": 4.10, "max": 4.25, "step": 0.01},
        ]
    },
    "Ru4+_oxide": {
        "name": "Ru4+ (RuO2 氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Ru_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ru4+)',
        "params": [
            {"id": "pos", "label": "Ru4+ 3d5/2 初值 (eV):", "val": 280.80, "min": 280.4, "max": 281.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.45, "min": 0.9, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.17, "min": 4.10, "max": 4.25, "step": 0.01},
        ]
    }
}