"""
xps_database/elements/te.py - Te (碲) 专属物理规范 (Te 3d 裂分距 10.40 eV 模型)
"""
ELEMENT_SYMBOL = "Te"
ELEMENT_NAME = "Tellurium (碲·3d)"
DEFAULT_RANGE = (568.0, 592.0)

SPECIES_DEFINITIONS = {
    "Te0_metal": {
        "name": "Te0 单质碲",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Te_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Te0)',
        "params": [
            {"id": "pos", "label": "Te0 3d5/2 初值 (eV):", "val": 573.00, "min": 572.2, "max": 573.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 10.40, "min": 10.30, "max": 10.50, "step": 0.01},
        ]
    },
    "Te4+_oxide": {
        "name": "Te4+ (TeO2 氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Te_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Te4+)',
        "params": [
            {"id": "pos", "label": "Te4+ 3d5/2 初值 (eV):", "val": 576.20, "min": 575.4, "max": 577.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 10.40, "min": 10.30, "max": 10.50, "step": 0.01},
        ]
    }
}