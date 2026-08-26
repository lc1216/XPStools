"""
xps_database/elements/b.py - B (硼) 专属物理规范与 1s 单峰原子级组件
物理规律: B 1s 属于 s 轨道无自旋裂分的单峰体系 (singlet)，涵盖金属硼化物、B-C、B-N、B-O-C 及高价氧化硼/硼酸盐
"""
ELEMENT_SYMBOL = "B"
ELEMENT_NAME = "Boron (硼)"
DEFAULT_RANGE = (185.0, 196.0)

SPECIES_DEFINITIONS = {
    # 1. 氧化硼 / 硼酸盐 / 高价含氧态 (B2O3 / BO3 3-) - 最常见氧化态
    "B_oxide": {
        "name": "B2O3 / 硼酸盐 (1s单峰)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "B_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (B2O3/BO3)',
        "params": [
            {"id": "pos", "label": "B2O3 初值 (eV):", "val": 193.00, "min": 192.2, "max": 194.2, "step": 0.05},
            {"id": "fwhm", "label": "B2O3 FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # 2. B-O-C 亚氧化物 / 表面修饰态
    "B_BOC": {
        "name": "B-O-C / 亚氧化态 (1s单峰)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "B_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰
        "label_tex": r'{pos:.2f} (B-O-C)',
        "params": [
            {"id": "pos", "label": "B-O-C 初值 (eV):", "val": 191.80, "min": 191.0, "max": 192.6, "step": 0.05},
            {"id": "fwhm", "label": "B-O-C FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # 3. B-N 氮化硼键合相
    "B_BN": {
        "name": "B-N 氮化硼 (1s单峰)",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "B_state",
        "color": ('#059669', '#34d399'),  # 翡翠绿
        "label_tex": r'{pos:.2f} (B-N)',
        "params": [
            {"id": "pos", "label": "B-N 初值 (eV):", "val": 190.60, "min": 190.0, "max": 191.2, "step": 0.05},
            {"id": "fwhm", "label": "B-N FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.0, "step": 0.05},
        ]
    },

    # 4. B-C 碳化硼 / 碳晶格掺杂相
    "B_BC": {
        "name": "B-C 碳化/掺杂 (1s单峰)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "B_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (B-C)',
        "params": [
            {"id": "pos", "label": "B-C 初值 (eV):", "val": 189.40, "min": 188.8, "max": 190.2, "step": 0.05},
            {"id": "fwhm", "label": "B-C FWHM (eV):", "val": 1.25, "min": 0.6, "max": 2.0, "step": 0.05},
        ]
    },

    # 5. B0 单质 / 金属硼化物相 (M-B)
    "B0_metal": {
        "name": "B0/M-B 金属硼化物 (1s单峰)",
        "grid_pos": (2, 0),
        "type": "singlet",
        "category": "B_state",
        "color": ('#475569', '#94a3b8'),  # 金属钢灰
        "label_tex": r'{pos:.2f} (B0/M-B)',
        "params": [
            {"id": "pos", "label": "B0/M-B 初值 (eV):", "val": 187.80, "min": 186.8, "max": 188.6, "step": 0.05},
            {"id": "fwhm", "label": "B0/M-B FWHM (eV):", "val": 1.10, "min": 0.5, "max": 1.8, "step": 0.05},
        ]
    }
}