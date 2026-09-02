"""
xps_database/elements/ni.py - Ni (镍) 专属物理规范 (高对比度多态独立着色版)
严格遵循 Ni 2p 自旋-轨道分裂距 (17.30 eV) 及强烈卫星峰 (Shake-up) 物理约束
"""
ELEMENT_SYMBOL = "Ni"
ELEMENT_NAME = "Nickel (镍)"
DEFAULT_RANGE = (848.0, 886.0)

SPECIES_DEFINITIONS = {
    # 1. Ni2+ 主峰 (2p双峰) -> 专属青蓝色 (Cyan/Sky)
    "Ni2+_main": {
        "name": "Ni2+ 主峰 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",  # 沿用固定 FWHM 展宽比与分支比约束的 2p 引擎
        "category": "Ni_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.28,
        "color": ('#0891b2', '#22d3ee'),
        "label_tex": r'{pos:.2f} (Ni2+)',
        "params": [
            {"id": "pos", "label": "Ni2+ 2p3/2 初值 (eV):", "val": 855.80, "min": 854.8, "max": 856.8, "step": 0.05},
            {"id": "fwhm", "label": "Ni2+ FWHM (eV):", "val": 2.20, "min": 1.2, "max": 3.5, "step": 0.05},
            {"id": "split", "label": "Ni2+ 裂分能 (Split):", "val": 17.30, "min": 17.15, "max": 17.45, "step": 0.01},
        ]
    },

    # 2. Ni3+ 主峰 (2p双峰) -> 专属金橙色 (Amber/Orange)
    "Ni3+_main": {
        "name": "Ni3+ 主峰 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Ni_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.28,
        "color": ('#c2410c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Ni3+)',
        "params": [
            {"id": "pos", "label": "Ni3+ 2p3/2 初值 (eV):", "val": 857.30, "min": 856.6, "max": 858.5, "step": 0.05},
            {"id": "fwhm", "label": "Ni3+ FWHM (eV):", "val": 2.30, "min": 1.2, "max": 3.5, "step": 0.05},
            {"id": "split", "label": "Ni3+ 裂分能 (Split):", "val": 17.30, "min": 17.15, "max": 17.45, "step": 0.01},
        ]
    },

    # 3. Ni0 金属单质 (2p双峰) -> 专属石板灰 (Slate)
    "Ni0_metal": {
        "name": "Ni0 金属态 (2p双峰)",
        "grid_pos": (2, 0),
        "type": "doublet_p_fe",
        "category": "Ni_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ni0)',
        "params": [
            {"id": "pos", "label": "Ni0 2p3/2 初值 (eV):", "val": 852.65, "min": 852.0, "max": 853.3, "step": 0.05},
            {"id": "fwhm", "label": "Ni0 FWHM (eV):", "val": 1.30, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "Ni0 裂分能 (Split):", "val": 17.27, "min": 17.18, "max": 17.35, "step": 0.01},
        ]
    },

    # 4. Ni2+ 卫星峰 (双峰: 含 861.5 eV 及 2p1/2 伴生峰) -> 专属薄荷翠绿 (Emerald)
    "Ni2+_sat_doublet": {
        "name": "Ni2+ 卫星峰 (双峰推荐)",
        "grid_pos": (0, 1),
        "type": "satellite_p_fe",
        "category": "Ni_sat",
        "branching_ratio": 0.50,
        "ck_broadening": 1.30,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Ni2+ Sat)',
        "params": [
            {"id": "pos", "label": "Ni2+ Sat 2p3/2 (eV):", "val": 861.60, "min": 860.5, "max": 863.0, "step": 0.05},
            {"id": "fwhm", "label": "Ni2+ Sat FWHM (eV):", "val": 4.20, "min": 2.5, "max": 6.5, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 17.30, "min": 17.15, "max": 17.45, "step": 0.01},
        ]
    },

    # 5. Ni3+ 卫星峰 (双峰) -> 专属明艳金黄 (Golden Amber)
    "Ni3+_sat_doublet": {
        "name": "Ni3+ 卫星峰 (双峰)",
        "grid_pos": (1, 1),
        "type": "satellite_p_fe",
        "category": "Ni_sat",
        "branching_ratio": 0.50,
        "ck_broadening": 1.30,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Ni3+ Sat)',
        "params": [
            {"id": "pos", "label": "Ni3+ Sat 2p3/2 (eV):", "val": 864.50, "min": 863.5, "max": 866.0, "step": 0.05},
            {"id": "fwhm", "label": "Ni3+ Sat FWHM (eV):", "val": 4.00, "min": 2.5, "max": 6.5, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 17.30, "min": 17.15, "max": 17.45, "step": 0.01},
        ]
    },

    # 6. Ni2+ 卫星峰 (单峰，仅 2p3/2 窄窗快速分析时使用)
    "Ni2+_sat_single": {
        "name": "Ni2+ 卫星峰 (单峰)",
        "grid_pos": (0, 2),
        "type": "singlet",
        "category": "Ni_sat",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Ni2+ Sat)',
        "params": [
            {"id": "pos", "label": "Ni2+ Sat 2p3/2 (eV):", "val": 861.60, "min": 860.5, "max": 863.0, "step": 0.05},
            {"id": "fwhm", "label": "Ni2+ Sat FWHM (eV):", "val": 4.20, "min": 2.5, "max": 6.5, "step": 0.1},
        ]
    }
}