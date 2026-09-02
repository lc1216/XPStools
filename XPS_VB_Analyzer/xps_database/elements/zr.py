"""
xps_database/elements/zr.py - Zr (锆) 专属物理规范 (Zr 3d 裂分距 2.43 eV 模型)
"""
ELEMENT_SYMBOL = "Zr"
ELEMENT_NAME = "Zirconium (锆·3d)"
DEFAULT_RANGE = (176.0, 188.0)

SPECIES_DEFINITIONS = {
    "Zr4+_main": {
        "name": "Zr4+ (ZrO2 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Zr_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Zr4+)',
        "params": [
            {"id": "pos", "label": "Zr4+ 3d5/2 初值 (eV):", "val": 182.50, "min": 181.8, "max": 183.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.40, "min": 0.9, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.43, "min": 2.38, "max": 2.48, "step": 0.01},
        ]
    },
    "Zr0_metal": {
        "name": "Zr0 金属态",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Zr_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Zr0)',
        "params": [
            {"id": "pos", "label": "Zr0 3d5/2 初值 (eV):", "val": 178.80, "min": 178.0, "max": 179.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.10, "min": 0.7, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.43, "min": 2.38, "max": 2.48, "step": 0.01},
        ]
    }
}