"""
xps_database/elements/y.py - Y (钇) 专属物理规范与 3d 原子级组件
物理规律: Y 3d 自旋裂分能 ΔBE 严格等于 2.05 eV，3d5/2 与 3d3/2 严格遵守 3:2 (0.6667) 简并度面积比
"""
ELEMENT_SYMBOL = "Y"
ELEMENT_NAME = "Yttrium (钇)"
DEFAULT_RANGE = (153.0, 164.0)

SPECIES_DEFINITIONS = {
    # 1. Y3+ 主晶格氧化态 (3d5/2 + 3d3/2) - 最核心常见态
    "Y3+_main": {
        "name": "Y3+ 晶格态 (3d双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Y_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝 (Blue)
        "label_tex": r'{pos:.2f} (Y3+)',
        "params": [
            {"id": "pos", "label": "Y3+ 3d5/2 初值 (eV):", "val": 156.80, "min": 156.0, "max": 157.5, "step": 0.05},
            {"id": "fwhm", "label": "Y3+ FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Y 3d 裂分能 (Split):", "val": 2.05, "min": 2.00, "max": 2.10, "step": 0.01},
        ]
    },

    # 2. Y-OH / 表面水解与吸附态 (3d双峰)
    "Y_OH": {
        "name": "Y-OH / 表面态 (3d双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_d",
        "category": "Y_state",
        "color": ('#ea580c', '#fb923c'),  # 暖橙色 (Orange)
        "label_tex": r'{pos:.2f} (Y-OH)',
        "params": [
            {"id": "pos", "label": "Y-OH 3d5/2 初值 (eV):", "val": 157.90, "min": 157.4, "max": 158.6, "step": 0.05},
            {"id": "fwhm", "label": "Y-OH FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Y 3d 裂分能 (Split):", "val": 2.05, "min": 2.00, "max": 2.10, "step": 0.01},
        ]
    },

    # 3. Y0 单质金属态 (3d双峰)
    "Y0_metal": {
        "name": "Y0 金属态 (3d双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Y_state",
        "color": ('#475569', '#94a3b8'),  # 金属钢灰 (Slate)
        "label_tex": r'{pos:.2f} (Y0)',
        "params": [
            {"id": "pos", "label": "Y0 3d5/2 初值 (eV):", "val": 155.90, "min": 155.2, "max": 156.4, "step": 0.05},
            {"id": "fwhm", "label": "Y0 FWHM (eV):", "val": 1.15, "min": 0.6, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "Y 3d 裂分能 (Split):", "val": 2.05, "min": 2.00, "max": 2.10, "step": 0.01},
        ]
    }
}