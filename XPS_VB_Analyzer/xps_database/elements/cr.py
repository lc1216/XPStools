"""
xps_database/elements/cr.py - Cr (铬) 专属物理规范 (Cr 2p 裂分距 9.30 eV 模型)
"""
ELEMENT_SYMBOL = "Cr"
ELEMENT_NAME = "Chromium (铬·2p)"
DEFAULT_RANGE = (570.0, 592.0)

SPECIES_DEFINITIONS = {
    "Cr3+_main": {
        "name": "Cr3+ (Cr2O3 晶格态)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Cr_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Cr3+)',
        "params": [
            {"id": "pos", "label": "Cr3+ 2p3/2 初值 (eV):", "val": 576.80, "min": 576.0, "max": 577.8, "step": 0.05},
            {"id": "fwhm", "label": "Cr3+ FWHM (eV):", "val": 2.10, "min": 1.2, "max": 3.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 9.30, "min": 9.15, "max": 9.45, "step": 0.01},
        ]
    },
    "Cr6+_main": {
        "name": "Cr6+ (高氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Cr_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.20,
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Cr6+)',
        "params": [
            {"id": "pos", "label": "Cr6+ 2p3/2 初值 (eV):", "val": 579.50, "min": 578.8, "max": 580.5, "step": 0.05},
            {"id": "fwhm", "label": "Cr6+ FWHM (eV):", "val": 1.70, "min": 1.0, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 9.30, "min": 9.15, "max": 9.45, "step": 0.01},
        ]
    },
    "Cr0_metal": {
        "name": "Cr0 金属态",
        "grid_pos": (2, 0),
        "type": "doublet_p_fe",
        "category": "Cr_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.20,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Cr0)',
        "params": [
            {"id": "pos", "label": "Cr0 2p3/2 初值 (eV):", "val": 574.20, "min": 573.5, "max": 575.0, "step": 0.05},
            {"id": "fwhm", "label": "Cr0 FWHM (eV):", "val": 1.20, "min": 0.8, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 9.30, "min": 9.15, "max": 9.45, "step": 0.01},
        ]
    }
}