"""
xps_database/elements/fe.py - Fe (铁) 专属物理规范 (高对比度多态独立着色版)
"""
ELEMENT_SYMBOL = "Fe"
ELEMENT_NAME = "Iron (铁)"
DEFAULT_RANGE = (706.0, 736.0)

SPECIES_DEFINITIONS = {
    # 1. Fe2+ 主峰 (2p双峰) -> 专属天蓝色 (Blue)
    "Fe2+_main": {
        "name": "Fe2+ 主峰 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Fe_state",
        "branching_ratio": 0.55,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Fe2+)',
        "params": [
            {"id": "pos", "label": "Fe2+ 2p3/2 初值 (eV):", "val": 709.30, "min": 708.5, "max": 710.0, "step": 0.05},
            {"id": "fwhm", "label": "Fe2+ FWHM (eV):", "val": 1.85, "min": 1.0, "max": 3.0, "step": 0.05},
            {"id": "split", "label": "Fe2+ 裂分能 (Split):", "val": 13.20, "min": 13.10, "max": 13.30, "step": 0.01},
        ]
    },

    # 2. Fe3+ 主峰 (2p双峰) -> 专属暖橙色 (Orange)
    "Fe3+_main": {
        "name": "Fe3+ 主峰 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Fe_state",
        "branching_ratio": 0.55,
        "ck_broadening": 1.25,
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Fe3+)',
        "params": [
            {"id": "pos", "label": "Fe3+ 2p3/2 初值 (eV):", "val": 711.00, "min": 710.3, "max": 711.6, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ FWHM (eV):", "val": 2.30, "min": 1.0, "max": 3.5, "step": 0.05},
            {"id": "split", "label": "Fe3+ 裂分能 (Split):", "val": 13.55, "min": 13.48, "max": 13.65, "step": 0.01},
        ]
    },

    # 3. Fe2+ 卫星峰 (单峰，仅 2p3/2) -> 专属翡翠绿 (Emerald Green)
    "Fe2+_sat_single": {
        "name": "Fe2+ 卫星峰 (单峰)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "Fe_sat",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Fe2+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe2+ Sat 初值 (eV):", "val": 715.50, "min": 714.5, "max": 716.8, "step": 0.05},
            {"id": "fwhm", "label": "Fe2+ Sat FWHM (eV):", "val": 3.80, "min": 2.0, "max": 6.0, "step": 0.1},
        ]
    },

    # 4. Fe3+ 卫星峰 (单峰，仅 2p3/2) -> 专属明艳金黄 (Golden Amber)
    "Fe3+_sat_single": {
        "name": "Fe3+ 卫星峰 (单峰)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "Fe_sat",
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Fe3+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe3+ Sat 初值 (eV):", "val": 719.00, "min": 717.8, "max": 720.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ Sat FWHM (eV):", "val": 3.60, "min": 2.0, "max": 6.0, "step": 0.1},
        ]
    },

    # 5. Fe2+ 卫星峰 (双峰: 含 729 eV 伴峰) -> 专属翡翠绿 (Emerald Green)
    "Fe2+_sat_doublet": {
        "name": "Fe2+ 卫星峰 (双峰)",
        "grid_pos": (0, 2),
        "type": "satellite_p_fe",
        "category": "Fe_sat",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Fe2+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe2+ Sat 2p3/2 (eV):", "val": 715.50, "min": 714.5, "max": 716.8, "step": 0.05},
            {"id": "fwhm", "label": "Fe2+ Sat FWHM (eV):", "val": 3.80, "min": 2.0, "max": 6.0, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.20, "min": 13.10, "max": 13.30, "step": 0.01},
        ]
    },

    # 6. Fe3+ 卫星峰 (双峰) -> 专属明艳金黄 (Golden Amber)
    "Fe3+_sat_doublet": {
        "name": "Fe3+ 卫星峰 (双峰)",
        "grid_pos": (1, 2),
        "type": "satellite_p_fe",
        "category": "Fe_sat",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Fe3+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe3+ Sat 2p3/2 (eV):", "val": 719.00, "min": 717.8, "max": 720.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ Sat FWHM (eV):", "val": 3.60, "min": 2.0, "max": 6.0, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.55, "min": 13.48, "max": 13.65, "step": 0.01},
        ]
    },

    # 7. Fe3+ 713 eV 多重态伴峰 -> 主峰保持橙色，伴峰专属玫瑰洋红 (Rose / Magenta)
    "Fe3+_mult": {
        "name": "Fe3+ 713eV多重态伴峰 (8峰推荐)",
        "grid_pos": (1, 3),
        "type": "fe3_mult",
        "category": "Fe_state",
        "branching_ratio": 0.55,
        "ck_broadening": 1.25,
        "color": ('#ea580c', '#fb923c'),
        "color_mult": ('#be185d', '#f472b6'),  # 伴峰色块与图例统一使用玫瑰洋红
        "label_tex": r'{pos:.2f} (Mult)',
        "params": [
            {"id": "pos", "label": "Fe3+ 主峰参考 (eV):", "val": 711.00, "min": 710.3, "max": 711.6, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ FWHM (eV):", "val": 2.30, "min": 1.0, "max": 3.5, "step": 0.05},
            {"id": "mult_shift", "label": "713 eV 伴峰位移 (eV):", "val": 1.80, "min": 1.4, "max": 2.2, "step": 0.05},
            {"id": "mult_ratio", "label": "713 eV 伴峰高度比:", "val": 0.35, "min": 0.10, "max": 0.60, "step": 0.02},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.55, "min": 13.48, "max": 13.65, "step": 0.01},
        ]
    }
}