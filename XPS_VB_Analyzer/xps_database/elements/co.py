"""
xps_database/elements/co.py - Co (钴) 专属物理规范
"""
ELEMENT_SYMBOL = "Co"
ELEMENT_NAME = "Cobalt (钴·2p)"
DEFAULT_RANGE = (772.0, 810.0)

SPECIES_DEFINITIONS = {
    "Co3+_main": {
        "name": "Co3+ 主峰 (低自旋)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Co_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Co3+)',
        "params": [
            {"id": "pos", "label": "Co3+ 2p3/2 初值 (eV):", "val": 779.80, "min": 779.0, "max": 780.8, "step": 0.05},
            {"id": "fwhm", "label": "Co3+ FWHM (eV):", "val": 1.60, "min": 1.0, "max": 2.6, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.05, "min": 14.90, "max": 15.20, "step": 0.01},
        ]
    },
    "Co2+_main": {
        "name": "Co2+ 主峰 (高自旋)",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Co_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Co2+)',
        "params": [
            {"id": "pos", "label": "Co2+ 2p3/2 初值 (eV):", "val": 781.00, "min": 780.2, "max": 782.2, "step": 0.05},
            {"id": "fwhm", "label": "Co2+ FWHM (eV):", "val": 2.20, "min": 1.2, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.50, "min": 15.30, "max": 15.70, "step": 0.01},
        ]
    },
    "Co2+_sat_doublet": {
        "name": "Co2+ 强烈特征卫星峰",
        "grid_pos": (1, 1),
        "type": "satellite_p_fe",
        "category": "Co_sat",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Co2+ Sat)',
        "params": [
            {"id": "pos", "label": "Co2+ Sat 初值 (eV):", "val": 786.20, "min": 784.8, "max": 788.0, "step": 0.05},
            {"id": "fwhm", "label": "Co2+ Sat FWHM (eV):", "val": 3.80, "min": 2.2, "max": 6.0, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.50, "min": 15.30, "max": 15.70, "step": 0.01},
        ]
    },
    "Co0_metal": {
        "name": "Co0 金属态",
        "grid_pos": (2, 0),
        "type": "doublet_p_fe",
        "category": "Co_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.20,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Co0)',
        "params": [
            {"id": "pos", "label": "Co0 2p3/2 初值 (eV):", "val": 778.20, "min": 777.5, "max": 779.0, "step": 0.05},
            {"id": "fwhm", "label": "Co0 FWHM (eV):", "val": 1.15, "min": 0.7, "max": 1.9, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.05, "min": 14.90, "max": 15.20, "step": 0.01},
        ]
    }
}