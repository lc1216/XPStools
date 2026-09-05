"""
xps_database/elements/fe.py - Fe (铁) 专属物理规范 (带母子峰耦合映射与物理边界截断)
"""
ELEMENT_SYMBOL = "Fe"
ELEMENT_NAME = "Iron (铁·2p)"
DEFAULT_RANGE = (706.0, 736.0)

SPECIES_DEFINITIONS = {
    # 1. Fe2+ 主峰 (2p双峰)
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
            {"id": "pos", "label": "Fe2+ 2p3/2 初值 (eV):", "val": 709.30, "min": 708.5, "max": 710.2, "step": 0.05},
            {"id": "fwhm", "label": "Fe2+ FWHM (eV):", "val": 1.85, "min": 1.0, "max": 2.8, "step": 0.05},
            {"id": "split", "label": "Fe2+ 裂分能 (Split):", "val": 13.20, "min": 13.10, "max": 13.30, "step": 0.01},
        ]
    },

    # 2. Fe3+ 主峰 (2p双峰)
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
            {"id": "pos", "label": "Fe3+ 2p3/2 初值 (eV):", "val": 711.00, "min": 710.3, "max": 711.8, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ FWHM (eV):", "val": 2.30, "min": 1.0, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "Fe3+ 裂分能 (Split):", "val": 13.55, "min": 13.48, "max": 13.65, "step": 0.01},
        ]
    },

    # 3. Fe2+ 卫星峰 (单峰) -> 绑定 Fe2+_main，严格限制高度比不超过 40%
    "Fe2+_sat_single": {
        "name": "Fe2+ 卫星峰 (单峰)",
        "grid_pos": (0, 1),
        "type": "satellite_single",
        "category": "Fe_sat",
        "parent_key": "Fe2+_main",
        "sat_ratio_max": 0.40,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Fe2+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe2+ Sat 初值 (eV):", "val": 715.50, "min": 714.5, "max": 716.8, "step": 0.05},
            {"id": "fwhm", "label": "Fe2+ Sat FWHM (eV):", "val": 3.20, "min": 1.8, "max": 4.5, "step": 0.05},
        ]
    },

    # 4. Fe3+ 卫星峰 (单峰) -> 绑定 Fe3+_main，严格限制高度比不超过 45%
    "Fe3+_sat_single": {
        "name": "Fe3+ 卫星峰 (单峰)",
        "grid_pos": (1, 1),
        "type": "satellite_single",
        "category": "Fe_sat",
        "parent_key": "Fe3+_main",
        "sat_ratio_max": 0.45,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Fe3+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe3+ Sat 初值 (eV):", "val": 719.00, "min": 717.8, "max": 720.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ Sat FWHM (eV):", "val": 3.20, "min": 1.8, "max": 4.2, "step": 0.05},
        ]
    },

    # 5. Fe2+ 卫星峰 (双峰) -> 绑定 Fe2+_main
    "Fe2+_sat_doublet": {
        "name": "Fe2+ 卫星峰 (双峰)",
        "grid_pos": (0, 2),
        "type": "satellite_p_fe",
        "category": "Fe_sat",
        "parent_key": "Fe2+_main",
        "sat_ratio_max": 0.40,
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Fe2+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe2+ Sat 2p3/2 (eV):", "val": 715.50, "min": 714.5, "max": 716.8, "step": 0.05},
            {"id": "fwhm", "label": "Fe2+ Sat FWHM (eV):", "val": 3.20, "min": 1.8, "max": 4.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.20, "min": 13.10, "max": 13.30, "step": 0.01},
        ]
    },

    # 6. Fe3+ 卫星峰 (双峰) -> 绑定 Fe3+_main
    "Fe3+_sat_doublet": {
        "name": "Fe3+ 卫星峰 (双峰)",
        "grid_pos": (1, 2),
        "type": "satellite_p_fe",
        "category": "Fe_sat",
        "parent_key": "Fe3+_main",
        "sat_ratio_max": 0.45,
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Fe3+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe3+ Sat 2p3/2 (eV):", "val": 719.00, "min": 717.8, "max": 720.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ Sat FWHM (eV):", "val": 3.20, "min": 1.8, "max": 4.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.55, "min": 13.48, "max": 13.65, "step": 0.01},
        ]
    },

    # 7. Fe3+ 713 eV 多重态伴峰 (8峰推荐配置)
    "Fe3+_mult": {
        "name": "Fe3+ 713eV多重态伴峰 (8峰推荐)",
        "grid_pos": (1, 3),
        "type": "fe3_mult",
        "category": "Fe_state",
        "branching_ratio": 0.55,
        "ck_broadening": 1.25,
        "color": ('#ea580c', '#fb923c'),
        "color_mult": ('#be185d', '#f472b6'),
        "label_tex": r'{pos:.2f} (Mult)',
        "params": [
            {"id": "pos", "label": "Fe3+ 主峰参考 (eV):", "val": 711.00, "min": 710.3, "max": 711.8, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ FWHM (eV):", "val": 2.30, "min": 1.0, "max": 3.2, "step": 0.05},
            {"id": "mult_shift", "label": "713 eV 伴峰位移 (eV):", "val": 1.80, "min": 1.4, "max": 2.2, "step": 0.05},
            {"id": "mult_ratio", "label": "713 eV 伴峰高度比:", "val": 0.35, "min": 0.10, "max": 0.45, "step": 0.02},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.55, "min": 13.48, "max": 13.65, "step": 0.01},
        ]
    }
}