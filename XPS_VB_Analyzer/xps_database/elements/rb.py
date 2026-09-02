"""
xps_database/elements/rb.py - Rb (铷) 专属物理规范 (Rb 3d 双峰模型, 裂分距 1.45 eV)
能区窗口: 104.0 ~ 116.0 eV
"""
ELEMENT_SYMBOL = "Rb"
ELEMENT_NAME = "Rubidium (铷·3d)"
DEFAULT_RANGE = (104.0, 116.0)

SPECIES_DEFINITIONS = {
    "Rb_ion": {
        "name": "Rb+ (铷离子/盐类)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Rb_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Rb+)',
        "params": [
            {"id": "pos", "label": "Rb+ 3d5/2 初值 (eV):", "val": 110.40, "min": 109.5, "max": 111.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 1.45, "min": 1.40, "max": 1.50, "step": 0.01},
        ]
    }
}