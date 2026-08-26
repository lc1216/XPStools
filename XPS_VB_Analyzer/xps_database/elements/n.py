"""
xps_database/elements/n.py - N (氮) 专属物理规范与 1s 单峰原子级组件
物理规律: N 1s 属于 s 轨道无自旋裂分的单峰体系 (singlet)，包含吡啶氮、吡咯氮、石墨氮等经典五大构型
"""
ELEMENT_SYMBOL = "N"
ELEMENT_NAME = "Nitrogen (氮)"
DEFAULT_RANGE = (393.0, 409.0)

SPECIES_DEFINITIONS = {
    # 1. 吡啶氮 (Pyridinic N) - 碳层边缘活性位
    "N_pyridinic": {
        "name": "Pyridinic N (吡啶氮)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "N_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (Pyridinic N)',
        "params": [
            {"id": "pos", "label": "吡啶氮 初值 (eV):", "val": 398.40, "min": 397.8, "max": 398.9, "step": 0.05},
            {"id": "fwhm", "label": "吡啶氮 FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # 2. 吡咯氮 / 胺基氮 (Pyrrolic / Amine N)
    "N_pyrrolic": {
        "name": "Pyrrolic N (吡咯氮/胺基)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "N_state",
        "color": ('#059669', '#34d399'),  # 翡翠绿
        "label_tex": r'{pos:.2f} (Pyrrolic N)',
        "params": [
            {"id": "pos", "label": "吡咯氮 初值 (eV):", "val": 400.10, "min": 399.5, "max": 400.7, "step": 0.05},
            {"id": "fwhm", "label": "吡咯氮 FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # 3. 石墨氮 / 季铵氮 (Graphitic / Quaternary N) - 提升导电性
    "N_graphitic": {
        "name": "Graphitic N (石墨氮)",
        "grid_pos": (0, 2),
        "type": "singlet",
        "category": "N_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (Graphitic N)',
        "params": [
            {"id": "pos", "label": "石墨氮 初值 (eV):", "val": 401.30, "min": 400.8, "max": 402.0, "step": 0.05},
            {"id": "fwhm", "label": "石墨氮 FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # 4. 氧化氮 (N-Oxide / Pyridinic N-O)
    "N_oxide": {
        "name": "N-Oxide (氧化氮)",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "N_state",
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (N-Oxide)',
        "params": [
            {"id": "pos", "label": "氧化氮 初值 (eV):", "val": 402.80, "min": 402.2, "max": 404.2, "step": 0.05},
            {"id": "fwhm", "label": "氧化氮 FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    },

    # 5. 硝酸盐 / 高价硝基态 (NO3 -)
    "N_nitrate": {
        "name": "NO3- 硝酸根 (SEI膜/无机盐)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "N_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰
        "label_tex": r'{pos:.2f} (NO3-)',
        "params": [
            {"id": "pos", "label": "硝酸盐 初值 (eV):", "val": 406.80, "min": 405.5, "max": 407.8, "step": 0.05},
            {"id": "fwhm", "label": "硝酸盐 FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    },

    # 6. 金属-氮键 / 氮化物 (Metal-N)
    "N_metal": {
        "name": "Metal-N (金属氮化物)",
        "grid_pos": (1, 2),
        "type": "singlet",
        "category": "N_state",
        "color": ('#475569', '#94a3b8'),  # 金属钢灰
        "label_tex": r'{pos:.2f} (Metal-N)',
        "params": [
            {"id": "pos", "label": "金属氮 初值 (eV):", "val": 397.00, "min": 396.0, "max": 397.7, "step": 0.05},
            {"id": "fwhm", "label": "金属氮 FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.0, "step": 0.05},
        ]
    }
}