"""
xps_database/elements/nb.py - Nb (铌) 专属物理规范与 3d 原子级组件
物理规律: Nb 3d 自旋裂分能 ΔBE 严格等于 2.72 eV，3d5/2 与 3d3/2 面积比严格满足 3:2 (0.6667)
"""
ELEMENT_SYMBOL = "Nb"
ELEMENT_NAME = "Niobium (铌)"
DEFAULT_RANGE = (198.0, 214.0)

SPECIES_DEFINITIONS = {
    # 1. Nb5+ 主氧化/晶格态 (3d5/2 + 3d3/2) - 最核心常见态
    "Nb5+_oxide": {
        "name": "Nb5+ 晶格态 (3d双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Nb_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰 (Violet)
        "label_tex": r'{pos:.2f} (Nb5+ 3d)',
        "params": [
            {"id": "pos", "label": "Nb5+ 3d5/2 初值 (eV):", "val": 207.20, "min": 206.6, "max": 208.0, "step": 0.05},
            {"id": "fwhm", "label": "Nb5+ FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "Nb 3d 裂分能 (Split):", "val": 2.72, "min": 2.68, "max": 2.76, "step": 0.01},
        ]
    },

    # 2. Nb4+ 还原态/中间价态 (3d双峰)
    "Nb4+_oxide": {
        "name": "Nb4+ 中间态 (3d双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_d",
        "category": "Nb_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝 (Blue)
        "label_tex": r'{pos:.2f} (Nb4+ 3d)',
        "params": [
            {"id": "pos", "label": "Nb4+ 3d5/2 初值 (eV):", "val": 206.00, "min": 205.2, "max": 206.6, "step": 0.05},
            {"id": "fwhm", "label": "Nb4+ FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "Nb 3d 裂分能 (Split):", "val": 2.72, "min": 2.68, "max": 2.76, "step": 0.01},
        ]
    },

    # 3. Nb2+ 亚氧化物相 (3d双峰)
    "Nb2+_oxide": {
        "name": "Nb2+ 亚氧化物 (3d双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Nb_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄 (Amber)
        "label_tex": r'{pos:.2f} (Nb2+ 3d)',
        "params": [
            {"id": "pos", "label": "Nb2+ 3d5/2 初值 (eV):", "val": 204.30, "min": 203.6, "max": 205.0, "step": 0.05},
            {"id": "fwhm", "label": "Nb2+ FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Nb 3d 裂分能 (Split):", "val": 2.72, "min": 2.68, "max": 2.76, "step": 0.01},
        ]
    },

    # 4. Nb0 金属单质态 (3d双峰)
    "Nb0_metal": {
        "name": "Nb0 金属态 (3d双峰)",
        "grid_pos": (1, 1),
        "type": "doublet_d",
        "category": "Nb_state",
        "color": ('#475569', '#94a3b8'),  # 金属钢灰 (Slate)
        "label_tex": r'{pos:.2f} (Nb0 3d)',
        "params": [
            {"id": "pos", "label": "Nb0 3d5/2 初值 (eV):", "val": 202.20, "min": 201.5, "max": 202.8, "step": 0.05},
            {"id": "fwhm", "label": "Nb0 FWHM (eV):", "val": 1.05, "min": 0.5, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "Nb 3d 裂分能 (Split):", "val": 2.72, "min": 2.68, "max": 2.76, "step": 0.01},
        ]
    }
}