"""
xps_database/elements/nd.py - Nd (钕) 专属物理规范 (Nd 3d 双峰模型, 裂分距 22.50 eV)
能区窗口: 970.0 ~ 1012.0 eV
"""
ELEMENT_SYMBOL = "Nd"
ELEMENT_NAME = "Neodymium (钕·3d)"
DEFAULT_RANGE = (970.0, 1012.0)

SPECIES_DEFINITIONS = {
    "Nd3+_main": {
        "name": "Nd3+ (Nd2O3 / 晶格三价)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Nd_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Nd3+)',
        "params": [
            {"id": "pos", "label": "Nd3+ 3d5/2 初值 (eV):", "val": 982.50, "min": 981.5, "max": 983.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 2.50, "min": 1.4, "max": 4.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 22.50, "min": 22.30, "max": 22.70, "step": 0.01},
        ]
    },
    "Nd0_metal": {
        "name": "Nd0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Nd_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Nd0)',
        "params": [
            {"id": "pos", "label": "Nd0 3d5/2 初值 (eV):", "val": 980.20, "min": 979.2, "max": 981.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.80, "min": 1.0, "max": 3.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 22.50, "min": 22.30, "max": 22.70, "step": 0.01},
        ]
    }
}