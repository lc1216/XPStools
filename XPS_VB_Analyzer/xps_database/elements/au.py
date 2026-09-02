"""
xps_database/elements/au.py - Au (金) 专属物理规范 (Au 4f 高精度 f 轨道模型)
能区窗口: 80.0 ~ 95.0 eV
物理特性:
- 轨道类型: f 轨道自旋-轨道双峰 (Au 4f7/2 与 Au 4f5/2)
- 简并度面积比 (Branching Ratio): 4f5/2 : 4f7/2 恒等于 3 : 4 (Area_ratio = 0.7500)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 3.67 eV (±0.03 eV)
- 物理标样参考: Au0 4f7/2 恒定对齐于 84.00 eV
"""
ELEMENT_SYMBOL = "Au"
ELEMENT_NAME = "Gold (金·4f)"
DEFAULT_RANGE = (80.0, 95.0)

SPECIES_DEFINITIONS = {
    # 1. Au0 金属单质态 (4f双峰 / XPS标定基准) -> 专属明艳金黄 (Golden Amber)
    "Au0_metal": {
        "name": "Au0 金属单质 (84.00 eV 基准)",
        "grid_pos": (0, 0),
        "type": "doublet_f",
        "category": "Au_state",
        "branching_ratio": 0.75,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Au0)',
        "params": [
            {"id": "pos", "label": "Au0 4f7/2 初值 (eV):", "val": 84.00, "min": 83.6, "max": 84.4, "step": 0.02},
            {"id": "fwhm", "label": "Au0 FWHM (eV):", "val": 0.85, "min": 0.5, "max": 1.5, "step": 0.02},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.67, "min": 3.64, "max": 3.70, "step": 0.01},
        ]
    },

    # 2. Au+ 一价氧化态 / 配位态 (4f双峰) -> 专属翡翠绿 (Emerald Green)
    "Au1_state": {
        "name": "Au+ (一价氧化/络合态)",
        "grid_pos": (1, 0),
        "type": "doublet_f",
        "category": "Au_state",
        "branching_ratio": 0.75,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Au+)',
        "params": [
            {"id": "pos", "label": "Au+ 4f7/2 初值 (eV):", "val": 85.30, "min": 84.8, "max": 86.0, "step": 0.05},
            {"id": "fwhm", "label": "Au+ FWHM (eV):", "val": 1.20, "min": 0.8, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.67, "min": 3.64, "max": 3.70, "step": 0.01},
        ]
    },

    # 3. Au3+ 三价高氧化态 (4f双峰) -> 专属海青蓝 (Royal Blue)
    "Au3_state": {
        "name": "Au3+ (Au2O3 / 高氧化态)",
        "grid_pos": (2, 0),
        "type": "doublet_f",
        "category": "Au_state",
        "branching_ratio": 0.75,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Au3+)',
        "params": [
            {"id": "pos", "label": "Au3+ 4f7/2 初值 (eV):", "val": 86.60, "min": 86.0, "max": 87.5, "step": 0.05},
            {"id": "fwhm", "label": "Au3+ FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.67, "min": 3.64, "max": 3.70, "step": 0.01},
        ]
    }
}