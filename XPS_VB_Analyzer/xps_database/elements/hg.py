"""
xps_database/elements/hg.py - Hg (汞) 专属物理规范 (Hg 4f 裂分距 4.05 eV 模型)
能区窗口: 96.0 ~ 112.0 eV
"""
ELEMENT_SYMBOL = "Hg"
ELEMENT_NAME = "Mercury (汞·4f)"
DEFAULT_RANGE = (96.0, 112.0)

SPECIES_DEFINITIONS = {
    "Hg0_metal": {
        "name": "Hg0 金属态/吸附态 (~99.9 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Hg_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Hg0)',
        "params": [
            {"id": "pos", "label": "Hg0 4f7/2 初值 (eV):", "val": 99.90, "min": 99.2, "max": 100.6, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.15, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.05, "min": 4.00, "max": 4.10, "step": 0.01},
        ]
    },
    "Hg2+_compound": {
        "name": "Hg2+ (HgCl2 / HgS 化合物)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Hg_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Hg2+)',
        "params": [
            {"id": "pos", "label": "Hg2+ 4f7/2 初值 (eV):", "val": 101.20, "min": 100.5, "max": 102.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 4.05, "min": 4.00, "max": 4.10, "step": 0.01},
        ]
    }
}