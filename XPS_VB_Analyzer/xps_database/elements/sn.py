"""
xps_database/elements/sn.py - Sn (锡) 专属物理规范 (Sn 3d 核心经典模型)
能区窗口: 480.0 ~ 502.0 eV
物理特性: 
- 轨道类型: d 轨道自旋-轨道双峰 (Sn 3d5/2 与 Sn 3d3/2)
- 简并度面积比 (Branching Ratio): 3d3/2 : 3d5/2 恒等于 2 : 3 (Area_ratio = 0.6667)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 8.41 eV (±0.05 eV)
"""
ELEMENT_SYMBOL = "Sn"
ELEMENT_NAME = "Tin (锡·3d)"
DEFAULT_RANGE = (480.0, 502.0)

SPECIES_DEFINITIONS = {
    # 1. Sn4+ 主峰 (3d双峰) -> 专属海青蓝 (Royal Blue)
    "Sn4+_main": {
        "name": "Sn4+ (SnO2 / 晶格四价)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Sn_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Sn4+)',
        "params": [
            {"id": "pos", "label": "Sn4+ 3d5/2 初值 (eV):", "val": 486.80, "min": 486.3, "max": 487.5, "step": 0.05},
            {"id": "fwhm", "label": "Sn4+ FWHM (eV):", "val": 1.45, "min": 0.9, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 8.41, "min": 8.35, "max": 8.48, "step": 0.01},
        ]
    },

    # 2. Sn2+ 主峰 (3d双峰) -> 专属碧翡绿 (Emerald Green)
    "Sn2+_main": {
        "name": "Sn2+ (SnO / 亚氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Sn_state",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Sn2+)',
        "params": [
            {"id": "pos", "label": "Sn2+ 3d5/2 初值 (eV):", "val": 485.90, "min": 485.4, "max": 486.4, "step": 0.05},
            {"id": "fwhm", "label": "Sn2+ FWHM (eV):", "val": 1.50, "min": 0.9, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 8.41, "min": 8.35, "max": 8.48, "step": 0.01},
        ]
    },

    # 3. Sn0 金属单质 (3d双峰) -> 专属石板灰 (Slate)
    "Sn0_metal": {
        "name": "Sn0 金属态 (3d双峰)",
        "grid_pos": (2, 0),
        "type": "doublet_d",
        "category": "Sn_state",
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Sn0)',
        "params": [
            {"id": "pos", "label": "Sn0 3d5/2 初值 (eV):", "val": 484.90, "min": 484.2, "max": 485.4, "step": 0.05},
            {"id": "fwhm", "label": "Sn0 FWHM (eV):", "val": 1.25, "min": 0.8, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 8.41, "min": 8.35, "max": 8.48, "step": 0.01},
        ]
    }
}