"""
xps_database/elements/k.py - K (钾) 专属物理规范 (K 2p 紧邻 C 1s 高能端双峰模型)
"""
ELEMENT_SYMBOL = "K"
ELEMENT_NAME = "Potassium (钾·2p)"
DEFAULT_RANGE = (290.0, 302.0)

SPECIES_DEFINITIONS = {
    "K_ion": {
        "name": "K+ (晶格钾/盐类)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "K_state",
        "branching_ratio": 0.50,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (K+)',
        "params": [
            {"id": "pos", "label": "K+ 2p3/2 初值 (eV):", "val": 292.80, "min": 292.0, "max": 293.8, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.30, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.80, "min": 2.70, "max": 2.90, "step": 0.01},
        ]
    }
}