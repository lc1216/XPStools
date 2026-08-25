"""
xps_database/elements/o.py - O (氧) 专属物理规范与原子级组件 (4组分矩阵标准版)
"""
ELEMENT_SYMBOL = "O"
ELEMENT_NAME = "Oxygen (氧)"
DEFAULT_RANGE = (527.0, 540.0)

SPECIES_DEFINITIONS = {
    # 1. 晶格氧
    "O_latt": {
        "name": "晶格氧 O_latt (~530.0-531.5 eV)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "O_state",
        "color": ('#e11d48', '#fda4af'),
        "label_tex": r'{pos:.2f} (O_latt)',
        "params": [
            {"id": "pos", "label": "O_latt 峰位 (eV):", "val": 530.80, "min": 529.5, "max": 532.0, "step": 0.05},
            {"id": "fwhm", "label": "O_latt FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.5, "step": 0.05},
        ]
    },

    # 2. 缺陷氧 / 羟基氧
    "O_def": {
        "name": "缺陷氧/羟基氧 O_def/OOH (~531.8-533.2 eV)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "O_state",
        "color": ('#d97706', '#fde68a'),
        "label_tex": r'{pos:.2f} (O_def)',
        "params": [
            {"id": "pos", "label": "O_def 峰位 (eV):", "val": 532.20, "min": 531.2, "max": 533.6, "step": 0.05},
            {"id": "fwhm", "label": "O_def FWHM (eV):", "val": 1.45, "min": 0.7, "max": 2.8, "step": 0.05},
        ]
    },

    # 3. 表面吸附水 / 有机吸附相
    "O_ads": {
        "name": "吸附氧/吸附水 O_ads/H2O (~533.2-534.8 eV)",
        "grid_pos": (0, 2),
        "type": "singlet",
        "category": "O_state",
        "color": ('#854d0e', '#fef08a'),
        "label_tex": r'{pos:.2f} (O_ads)',
        "params": [
            {"id": "pos", "label": "O_ads 峰位 (eV):", "val": 533.80, "min": 532.8, "max": 535.2, "step": 0.05},
            {"id": "fwhm", "label": "O_ads FWHM (eV):", "val": 1.60, "min": 0.7, "max": 3.0, "step": 0.05},
        ]
    },

    # 4. 等离子体激元能量损失峰 (Plasmon Loss Peak，最左侧 535.6 eV 专属组件)
    "O_loss": {
        "name": "能量损失峰/Plasmon (~535.2-537.5 eV)",
        "grid_pos": (0, 3),
        "type": "singlet",
        "category": "O_sat",  # 设为 sat 分类，保证物理拟合的同时不干扰本征化学价态占比
        "color": ('#475569', '#cbd5e1'),
        "label_tex": r'{pos:.2f} (Loss)',
        "params": [
            {"id": "pos", "label": "能量损失峰位 (eV):", "val": 535.80, "min": 534.8, "max": 538.0, "step": 0.05},
            {"id": "fwhm", "label": "损失峰 FWHM (eV):", "val": 2.20, "min": 1.0, "max": 4.5, "step": 0.05},
        ]
    }
}