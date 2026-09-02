"""
xps_database/elements/la.py - La (镧) 专属物理规范 (La 3d 主峰与强电荷转移卫星伴峰模型)
能区窗口: 830.0 ~ 865.0 eV
"""
ELEMENT_SYMBOL = "La"
ELEMENT_NAME = "Lanthanum (镧·3d)"
DEFAULT_RANGE = (830.0, 865.0)

SPECIES_DEFINITIONS = {
    # 1. La3+ 晶格主峰 (3d双峰) -> 专属海青蓝 (Royal Blue)
    "La3+_main": {
        "name": "La3+ 晶格态 (~834.8 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "La_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (La3+)',
        "params": [
            {"id": "pos", "label": "La3+ 3d5/2 初值 (eV):", "val": 834.80, "min": 834.0, "max": 836.0, "step": 0.05},
            {"id": "fwhm", "label": "La3+ FWHM (eV):", "val": 2.10, "min": 1.2, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 16.80, "min": 16.65, "max": 16.95, "step": 0.01},
        ]
    },

    # 2. La3+ 特征电荷转移卫星伴峰 (3d双峰) -> 专属明艳金橙 (Golden Amber)
    "La3+_sat": {
        "name": "La3+ 转移卫星态 (~838.5 eV)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "La_sat",
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (La Sat)',
        "params": [
            {"id": "pos", "label": "La Sat 3d5/2 初值 (eV):", "val": 838.60, "min": 837.5, "max": 839.8, "step": 0.05},
            {"id": "fwhm", "label": "Sat FWHM (eV):", "val": 2.40, "min": 1.4, "max": 3.6, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 16.80, "min": 16.65, "max": 16.95, "step": 0.01},
        ]
    }
}