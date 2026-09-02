"""
xps_database/elements/bi.py - Bi (铋) 专属物理规范 (Bi 4f 高精度 f 轨道模型)
能区窗口: 153.0 ~ 170.0 eV
物理特性:
- 轨道类型: f 轨道自旋-轨道双峰 (Bi 4f7/2 与 Bi 4f5/2)
- 简并度面积比 (Branching Ratio): 4f5/2 : 4f7/2 恒等于 3 : 4 (Area_ratio = 0.7500)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 5.31 eV (±0.05 eV)
"""
ELEMENT_SYMBOL = "Bi"
ELEMENT_NAME = "Bismuth (铋·4f)"
DEFAULT_RANGE = (153.0, 170.0)

SPECIES_DEFINITIONS = {
    # 1. Bi3+ 主峰 (4f双峰) -> 专属海青蓝 (Royal Blue)
    "Bi3+_main": {
        "name": "Bi3+ (Bi2O3 / 晶格三价)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Bi_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Bi3+)',
        "params": [
            {"id": "pos", "label": "Bi3+ 4f7/2 初值 (eV):", "val": 159.20, "min": 158.5, "max": 160.2, "step": 0.05},
            {"id": "fwhm", "label": "Bi3+ FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.31, "min": 5.25, "max": 5.38, "step": 0.01},
        ]
    },

    # 2. Bi 亚氧化态 / 表面缺氧态 (4f双峰) -> 专属碧翡绿 (Emerald Green)
    "Bi_suboxide": {
        "name": "Bi(3-x)+ (亚氧化物/表面态)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Bi_state",
        "branching_ratio": 0.75,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Sub-Bi)',
        "params": [
            {"id": "pos", "label": "Bi 亚氧化态 4f7/2 (eV):", "val": 158.10, "min": 157.5, "max": 158.7, "step": 0.05},
            {"id": "fwhm", "label": "亚氧化态 FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.31, "min": 5.25, "max": 5.38, "step": 0.01},
        ]
    },

    # 3. Bi0 金属单质 (4f双峰) -> 专属石板灰 (Slate)
    "Bi0_metal": {
        "name": "Bi0 金属态 (4f双峰)",
        "grid_pos": (2, 0),
        "type": "doublet_f",
        "category": "Bi_state",
        "branching_ratio": 0.75,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Bi0)',
        "params": [
            {"id": "pos", "label": "Bi0 4f7/2 初值 (eV):", "val": 157.00, "min": 156.4, "max": 157.6, "step": 0.05},
            {"id": "fwhm", "label": "Bi0 FWHM (eV):", "val": 1.15, "min": 0.7, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 5.31, "min": 5.25, "max": 5.38, "step": 0.01},
        ]
    }
}