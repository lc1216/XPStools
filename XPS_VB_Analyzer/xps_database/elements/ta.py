"""
xps_database/elements/ta.py - Ta (钽) 专属物理规范 (Ta 4f 高精度 f 轨道模型)
能区窗口: 20.0 ~ 34.0 eV
"""
ELEMENT_SYMBOL = "Ta"
ELEMENT_NAME = "Tantalum (钽·4f)"
DEFAULT_RANGE = (20.0, 34.0)

SPECIES_DEFINITIONS = {
    # 1. Ta5+ 晶格态 (如 Ta 掺杂 LLZO 固态电解质) -> 专属海青蓝 (Royal Blue)
    "Ta5+_main": {
        "name": "Ta5+ 氧化态 (~26.5 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Ta_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ta5+)',
        "params": [
            {"id": "pos", "label": "Ta5+ 4f7/2 初值 (eV):", "val": 26.50, "min": 25.8, "max": 27.2, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 1.91, "min": 1.86, "max": 1.96, "step": 0.01},
        ]
    },

    # 2. Ta0 金属态 -> 专属石板灰 (Slate)
    "Ta0_metal": {
        "name": "Ta0 金属态 (~21.8 eV)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Ta_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ta0)',
        "params": [
            {"id": "pos", "label": "Ta0 4f7/2 初值 (eV):", "val": 21.80, "min": 21.2, "max": 22.4, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 0.95, "min": 0.6, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 1.91, "min": 1.86, "max": 1.96, "step": 0.01},
        ]
    }
}