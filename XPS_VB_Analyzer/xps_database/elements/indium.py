"""
xps_database/elements/indium.py - In (铟) 专属物理规范与 3d 原子级组件
物理规律: In 3d 自旋裂分能 ΔBE 严格等于 7.55 eV，3d5/2 与 3d3/2 面积比严格满足 3:2 (0.6667)
"""
ELEMENT_SYMBOL = "In"
ELEMENT_NAME = "Indium (铟)"
DEFAULT_RANGE = (440.0, 456.0)

SPECIES_DEFINITIONS = {
    # 1. In3+ 主晶格态 (3d5/2 + 3d3/2) - 最核心推荐
    "In3+_main": {
        "name": "In3+ 主晶格态 (3d双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "In_state",
        "color": ('#4f46e5', '#818cf8'),  # 经典靓丽靛蓝 (Indigo)
        "label_tex": r'{pos:.2f} (In3+)',
        "params": [
            {"id": "pos", "label": "In3+ 3d5/2 初值 (eV):", "val": 444.80, "min": 444.2, "max": 445.4, "step": 0.05},
            {"id": "fwhm", "label": "In3+ FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "In 3d 裂分能 (Split):", "val": 7.55, "min": 7.50, "max": 7.60, "step": 0.01},
        ]
    },

    # 2. In-OH / 表面吸附羟基与氧化物相 (3d双峰)
    "In_OH": {
        "name": "In-OH 表面态 (3d双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_d",
        "category": "In_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄 (Amber)
        "label_tex": r'{pos:.2f} (In-OH)',
        "params": [
            {"id": "pos", "label": "In-OH 3d5/2 初值 (eV):", "val": 445.60, "min": 445.2, "max": 446.4, "step": 0.05},
            {"id": "fwhm", "label": "In-OH FWHM (eV):", "val": 1.55, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "In 3d 裂分能 (Split):", "val": 7.55, "min": 7.50, "max": 7.60, "step": 0.01},
        ]
    },

    # 3. In0 单质金属态 (3d双峰)
    "In0_metal": {
        "name": "In0 金属态 (3d双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "In_state",
        "color": ('#475569', '#94a3b8'),  # 金属钢灰 (Slate)
        "label_tex": r'{pos:.2f} (In0)',
        "params": [
            {"id": "pos", "label": "In0 3d5/2 初值 (eV):", "val": 443.85, "min": 443.2, "max": 444.2, "step": 0.05},
            {"id": "fwhm", "label": "In0 FWHM (eV):", "val": 1.25, "min": 0.6, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "In 3d 裂分能 (Split):", "val": 7.55, "min": 7.50, "max": 7.60, "step": 0.01},
        ]
    }
}