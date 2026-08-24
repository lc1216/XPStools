"""
xps_database/elements/v.py - V (钒) 专属物理规范与原子级组件 (标准 ASCII 命名)
"""
ELEMENT_SYMBOL = "V"
ELEMENT_NAME = "Vanadium (钒)"
DEFAULT_RANGE = (511.0, 528.0)

SPECIES_DEFINITIONS = {
    # 第一列：主峰 (2p双峰)
    "V3+_main": {
        "name": "V3+ 主峰 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p",
        "category": "V_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (V3+)',
        "params": [
            {"id": "pos", "label": "V3+ 2p3/2 初值 (eV):", "val": 516.20, "min": 514.8, "max": 517.5, "step": 0.05},
            {"id": "fwhm", "label": "V3+ FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "V 2p 裂分能 (Split):", "val": 7.40, "min": 7.30, "max": 7.50, "step": 0.01},
            {"id": "fwhm_fac", "label": "2p1/2 展宽因子:", "val": 1.15, "min": 1.0, "max": 1.4, "step": 0.05},
        ]
    },
    "V4+_main": {
        "name": "V4+ 主峰 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p",
        "category": "V_state",
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (V4+)',
        "params": [
            {"id": "pos", "label": "V4+ 2p3/2 初值 (eV):", "val": 517.15, "min": 516.4, "max": 518.2, "step": 0.05},
            {"id": "fwhm", "label": "V4+ FWHM (eV):", "val": 1.50, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "V 2p 裂分能 (Split):", "val": 7.40, "min": 7.30, "max": 7.50, "step": 0.01},
            {"id": "fwhm_fac", "label": "2p1/2 展宽因子:", "val": 1.15, "min": 1.0, "max": 1.4, "step": 0.05},
        ]
    },

    # 第二列：卫星峰 (单峰)
    "V3+_sat_single": {
        "name": "V3+ 卫星峰 (单峰)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "V_sat",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (V3+ Sat)',
        "params": [
            {"id": "pos", "label": "V3+ Sat 初值 (eV):", "val": 521.20, "min": 519.8, "max": 522.8, "step": 0.05},
            {"id": "fwhm", "label": "V3+ Sat FWHM (eV):", "val": 2.50, "min": 1.5, "max": 5.0, "step": 0.1},
        ]
    },
    "V4+_sat_single": {
        "name": "V4+ 卫星峰 (单峰)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "V_sat",
        "color": ('#16a34a', '#86efac'),
        "label_tex": r'{pos:.2f} (V4+ Sat)',
        "params": [
            {"id": "pos", "label": "V4+ Sat 初值 (eV):", "val": 522.40, "min": 521.0, "max": 524.0, "step": 0.05},
            {"id": "fwhm", "label": "V4+ Sat FWHM (eV):", "val": 2.60, "min": 1.5, "max": 5.0, "step": 0.1},
        ]
    },

    # 第三列：卫星峰 (双峰)
    "V3+_sat_doublet": {
        "name": "V3+ 卫星峰 (双峰)",
        "grid_pos": (0, 2),
        "type": "satellite_p",
        "category": "V_sat",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (V3+ Sat)',
        "params": [
            {"id": "pos", "label": "V3+ Sat 2p3/2 (eV):", "val": 521.20, "min": 519.8, "max": 522.8, "step": 0.05},
            {"id": "fwhm", "label": "V3+ Sat FWHM (eV):", "val": 2.60, "min": 1.5, "max": 5.0, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 7.40, "min": 7.30, "max": 7.50, "step": 0.01},
        ]
    },
    "V4+_sat_doublet": {
        "name": "V4+ 卫星峰 (双峰)",
        "grid_pos": (1, 2),
        "type": "satellite_p",
        "category": "V_sat",
        "color": ('#16a34a', '#86efac'),
        "label_tex": r'{pos:.2f} (V4+ Sat)',
        "params": [
            {"id": "pos", "label": "V4+ Sat 2p3/2 (eV):", "val": 522.40, "min": 521.0, "max": 524.0, "step": 0.05},
            {"id": "fwhm", "label": "V4+ Sat FWHM (eV):", "val": 2.60, "min": 1.5, "max": 5.0, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 7.40, "min": 7.30, "max": 7.50, "step": 0.01},
        ]
    }
}