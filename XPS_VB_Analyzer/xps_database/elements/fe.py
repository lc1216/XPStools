"""
xps_database/elements/fe.py - Fe (铁) 专属物理规范与原子级组件 (标准 ASCII 命名)
"""
ELEMENT_SYMBOL = "Fe"
ELEMENT_NAME = "Iron (铁)"
DEFAULT_RANGE = (706.0, 736.0)

SPECIES_DEFINITIONS = {
    # 第一列：主峰 (2p双峰)
    "Fe2+_main": {
        "name": "Fe2+ 主峰 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Fe_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Fe2+)',
        "params": [
            {"id": "pos", "label": "Fe2+ 2p3/2 初值 (eV):", "val": 709.30, "min": 708.5, "max": 710.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe2+ FWHM (eV):", "val": 1.90, "min": 1.0, "max": 4.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.62, "min": 13.0, "max": 14.5, "step": 0.05},
        ]
    },
    "Fe3+_main": {
        "name": "Fe3+ 主峰 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Fe_state",
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Fe3+)',
        "params": [
            {"id": "pos", "label": "Fe3+ 2p3/2 初值 (eV):", "val": 711.20, "min": 710.5, "max": 712.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ FWHM (eV):", "val": 2.40, "min": 1.0, "max": 4.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.62, "min": 13.0, "max": 14.5, "step": 0.05},
        ]
    },

    # 第二列：卫星峰 (单峰)
    "Fe2+_sat_single": {
        "name": "Fe2+ 卫星峰 (单峰)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "Fe_sat",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Fe2+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe2+ Sat 初值 (eV):", "val": 715.50, "min": 714.5, "max": 717.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe2+ Sat FWHM (eV):", "val": 4.20, "min": 2.0, "max": 8.0, "step": 0.1},
        ]
    },
    "Fe3+_sat_single": {
        "name": "Fe3+ 卫星峰 (单峰)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "Fe_sat",
        "color": ('#047857', '#6ee7b7'),
        "label_tex": r'{pos:.2f} (Fe3+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe3+ Sat 初值 (eV):", "val": 719.00, "min": 717.8, "max": 721.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ Sat FWHM (eV):", "val": 3.80, "min": 2.0, "max": 8.0, "step": 0.1},
        ]
    },

    # 第三列：卫星峰 (双峰)
    "Fe2+_sat_doublet": {
        "name": "Fe2+ 卫星峰 (双峰)",
        "grid_pos": (0, 2),
        "type": "satellite_p_fe",
        "category": "Fe_sat",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Fe2+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe2+ Sat 2p3/2 (eV):", "val": 715.50, "min": 714.5, "max": 717.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe2+ Sat FWHM (eV):", "val": 4.20, "min": 2.0, "max": 8.0, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.62, "min": 13.0, "max": 14.5, "step": 0.05},
        ]
    },
    "Fe3+_sat_doublet": {
        "name": "Fe3+ 卫星峰 (双峰)",
        "grid_pos": (1, 2),
        "type": "satellite_p_fe",
        "category": "Fe_sat",
        "color": ('#047857', '#6ee7b7'),
        "label_tex": r'{pos:.2f} (Fe3+ Sat)',
        "params": [
            {"id": "pos", "label": "Fe3+ Sat 2p3/2 (eV):", "val": 719.00, "min": 717.8, "max": 721.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ Sat FWHM (eV):", "val": 3.80, "min": 2.0, "max": 8.0, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.62, "min": 13.0, "max": 14.5, "step": 0.05},
        ]
    },

    # 第四列：Fe3+ 713 eV 多重态伴峰 (8峰推荐)
    "Fe3+_mult": {
        "name": "Fe3+ 713eV多重态伴峰 (8峰推荐)",
        "grid_pos": (1, 3),
        "type": "fe3_mult",
        "category": "Fe_state",
        "color": ('#ea580c', '#fb923c'),
        "color_mult": ('#c2410c', '#fdba74'),
        "label_tex": r'{pos:.2f} (Mult)',
        "params": [
            {"id": "pos", "label": "Fe3+ 主峰参考 (eV):", "val": 711.20, "min": 710.5, "max": 712.5, "step": 0.05},
            {"id": "fwhm", "label": "Fe3+ FWHM (eV):", "val": 2.40, "min": 1.0, "max": 4.0, "step": 0.05},
            {"id": "mult_shift", "label": "713 eV 伴峰位移 (eV):", "val": 1.90, "min": 1.5, "max": 2.5, "step": 0.05},
            {"id": "mult_ratio", "label": "713 eV 伴峰高度比:", "val": 0.30, "min": 0.10, "max": 0.60, "step": 0.02},
            {"id": "split", "label": "裂分能 (Split):", "val": 13.62, "min": 13.0, "max": 14.5, "step": 0.05},
        ]
    }
}