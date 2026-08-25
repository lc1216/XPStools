"""
xps_database/elements/sb.py - Sb (锑) 专属物理规范与 3d/4d 原子级组件
物理规律:
1. Sb 3d 自旋裂分能 ΔBE 严格等于 9.34 eV，3d5/2 与 3d3/2 严格遵守 3:2 (0.6667) 面积比。
2. 3d3/2 (~537.5-541.0 eV) 独立无干扰，用于精准锚定解耦 3d5/2 与 O 1s (~530-533 eV) 的强重叠能区。
"""
ELEMENT_SYMBOL = "Sb"
ELEMENT_NAME = "Antimony (锑)"
DEFAULT_RANGE = (525.0, 545.0)

SPECIES_DEFINITIONS = {
    # 1. Sb3+ 主氧化/晶格态 (3d5/2 + 3d3/2) - 最核心常见态
    "Sb3+_main": {
        "name": "Sb3+ 晶格态 (3d双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Sb_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝 (Blue)
        "label_tex": r'{pos:.2f} (Sb3+)',
        "params": [
            {"id": "pos", "label": "Sb3+ 3d5/2 初值 (eV):", "val": 530.30, "min": 529.5, "max": 531.0, "step": 0.05},
            {"id": "fwhm", "label": "Sb3+ FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Sb 3d 裂分能 (Split):", "val": 9.34, "min": 9.28, "max": 9.40, "step": 0.01},
        ]
    },

    # 2. Sb5+ 高价氧化态 (3d双峰)
    "Sb5+_main": {
        "name": "Sb5+ 高价态 (3d双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_d",
        "category": "Sb_state",
        "color": ('#ea580c', '#fb923c'),  # 暖橙色 (Orange)
        "label_tex": r'{pos:.2f} (Sb5+)',
        "params": [
            {"id": "pos", "label": "Sb5+ 3d5/2 初值 (eV):", "val": 531.40, "min": 530.8, "max": 532.2, "step": 0.05},
            {"id": "fwhm", "label": "Sb5+ FWHM (eV):", "val": 1.50, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Sb 3d 裂分能 (Split):", "val": 9.34, "min": 9.28, "max": 9.40, "step": 0.01},
        ]
    },

    # 3. Sb0 金属单质态 (3d双峰)
    "Sb0_metal": {
        "name": "Sb0 金属态 (3d双峰)",
        "grid_pos": (0, 2),
        "type": "doublet_d",
        "category": "Sb_state",
        "color": ('#475569', '#94a3b8'),  # 金属灰 (Slate)
        "label_tex": r'{pos:.2f} (Sb0)',
        "params": [
            {"id": "pos", "label": "Sb0 3d5/2 初值 (eV):", "val": 528.30, "min": 527.5, "max": 529.0, "step": 0.05},
            {"id": "fwhm", "label": "Sb0 FWHM (eV):", "val": 1.15, "min": 0.6, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "Sb 3d 裂分能 (Split):", "val": 9.34, "min": 9.28, "max": 9.40, "step": 0.01},
        ]
    },

    # 4. Sb 4d 浅能区轨道 (4d5/2 + 4d3/2, 适用于 30-40 eV 避开氧干扰)
    "Sb_4d": {
        "name": "Sb 4d (4d5/2 + 4d3/2)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Sb_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰 (Violet)
        "label_tex": r'{pos:.2f} (Sb 4d)',
        "params": [
            {"id": "pos", "label": "Sb 4d5/2 初值 (eV):", "val": 33.80, "min": 32.5, "max": 35.5, "step": 0.05},
            {"id": "fwhm", "label": "Sb 4d FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Sb 4d 裂分能 (Split):", "val": 1.25, "min": 1.20, "max": 1.30, "step": 0.01},
        ]
    }
}