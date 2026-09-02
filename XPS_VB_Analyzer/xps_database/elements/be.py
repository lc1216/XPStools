"""
xps_database/elements/be.py - Be (铍) 专属物理规范 (Be 1s 单峰模型)
能区窗口: 108.0 ~ 120.0 eV
"""
ELEMENT_SYMBOL = "Be"
ELEMENT_NAME = "Beryllium (铍·1s)"
DEFAULT_RANGE = (108.0, 120.0)

SPECIES_DEFINITIONS = {
    "Be2+_oxide": {
        "name": "Be2+ (BeO 氧化态)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "Be_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (BeO)',
        "params": [
            {"id": "pos", "label": "Be2+ 1s 初值 (eV):", "val": 114.20, "min": 113.2, "max": 115.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.4, "step": 0.05},
        ]
    },
    "Be0_metal": {
        "name": "Be0 金属态",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "Be_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Be0)',
        "params": [
            {"id": "pos", "label": "Be0 1s 初值 (eV):", "val": 111.80, "min": 111.0, "max": 112.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.10, "min": 0.6, "max": 1.8, "step": 0.05},
        ]
    }
}