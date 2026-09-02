"""
xps_database/elements/ge.py - Ge (锗) 专属物理规范 (Ge 2p 双峰高灵敏度模型)
能区窗口: 1210.0 ~ 1255.0 eV
"""
ELEMENT_SYMBOL = "Ge"
ELEMENT_NAME = "Germanium (锗·2p)"
DEFAULT_RANGE = (1210.0, 1255.0)

SPECIES_DEFINITIONS = {
    # 1. Ge4+ 氧化物 / LGPS 等超离子导体晶格态 -> 专属海青蓝 (Royal Blue)
    "Ge4+_main": {
        "name": "Ge4+ (LGPS骨架/GeO2)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Ge_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ge4+)',
        "params": [
            {"id": "pos", "label": "Ge4+ 2p3/2 初值 (eV):", "val": 1220.40, "min": 1219.5, "max": 1221.5, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.60, "min": 0.9, "max": 2.6, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 31.10, "min": 30.90, "max": 31.30, "step": 0.01},
        ]
    },

    # 2. Ge0 金属单质态 -> 专属石板灰 (Slate)
    "Ge0_metal": {
        "name": "Ge0 金属态 (~1217.2 eV)",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Ge_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.20,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ge0)',
        "params": [
            {"id": "pos", "label": "Ge0 2p3/2 初值 (eV):", "val": 1217.20, "min": 1216.5, "max": 1218.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.30, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 31.10, "min": 30.90, "max": 31.30, "step": 0.01},
        ]
    }
}