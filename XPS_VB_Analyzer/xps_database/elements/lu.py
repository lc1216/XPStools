"""
xps_database/elements/lu.py - Lu (镥) 专属物理规范与 4d 原子级组件
物理规律: Lu 4d 自旋裂分能 ΔBE 严格等于 9.80 eV，4d5/2 与 4d3/2 面积比严格满足 3:2 (0.6667)
"""
ELEMENT_SYMBOL = "Lu"
ELEMENT_NAME = "Lutetium (镥)"
DEFAULT_RANGE = (190.0, 215.0)

SPECIES_DEFINITIONS = {
    # 1. Lu3+ 主晶格氧化态 (4d5/2 + 4d3/2) - 最核心常见态
    "Lu3+_oxide": {
        "name": "Lu3+ 晶格态 (4d双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Lu_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (Lu3+ 4d)',
        "params": [
            {"id": "pos", "label": "Lu3+ 4d5/2 初值 (eV):", "val": 197.20, "min": 196.2, "max": 198.4, "step": 0.05},
            {"id": "fwhm", "label": "Lu3+ FWHM (eV):", "val": 1.60, "min": 0.8, "max": 2.6, "step": 0.05},
            {"id": "split", "label": "Lu 4d 裂分能 (Split):", "val": 9.80, "min": 9.70, "max": 9.90, "step": 0.01},
        ]
    },

    # 2. Lu-OH / 表面配位与水解态 (4d双峰)
    "Lu_surface": {
        "name": "Lu-OH / 表面态 (4d双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_d",
        "category": "Lu_state",
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (Lu-OH 4d)',
        "params": [
            {"id": "pos", "label": "Lu-OH 4d5/2 初值 (eV):", "val": 198.50, "min": 197.6, "max": 199.5, "step": 0.05},
            {"id": "fwhm", "label": "Lu-OH FWHM (eV):", "val": 1.70, "min": 0.8, "max": 2.8, "step": 0.05},
            {"id": "split", "label": "Lu 4d 裂分能 (Split):", "val": 9.80, "min": 9.70, "max": 9.90, "step": 0.01},
        ]
    },

    # 3. Lu0 金属单质态 (4d双峰)
    "Lu0_metal": {
        "name": "Lu0 金属态 (4d双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Lu_state",
        "color": ('#475569', '#94a3b8'),  # 金属钢灰
        "label_tex": r'{pos:.2f} (Lu0 4d)',
        "params": [
            {"id": "pos", "label": "Lu0 4d5/2 初值 (eV):", "val": 195.00, "min": 194.2, "max": 196.0, "step": 0.05},
            {"id": "fwhm", "label": "Lu0 FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "Lu 4d 裂分能 (Split):", "val": 9.80, "min": 9.70, "max": 9.90, "step": 0.01},
        ]
    }
}