"""
xps_database/elements/sc.py - Sc (钪) 专属物理规范与 2p 原子级组件
物理规律: Sc 2p 自旋裂分能 ΔBE 严格等于 4.55 eV，2p1/2 与 2p3/2 面积比严格遵守 1:2 (0.50)
"""
ELEMENT_SYMBOL = "Sc"
ELEMENT_NAME = "Scandium (钪)"
DEFAULT_RANGE = (395.0, 412.0)

SPECIES_DEFINITIONS = {
    # 1. Sc3+ 主晶格氧化态 (2p3/2 + 2p1/2) - 最核心常见态
    "Sc3+_oxide": {
        "name": "Sc3+ 晶格态 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "Sc_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (Sc3+)',
        "params": [
            {"id": "pos", "label": "Sc3+ 2p3/2 初值 (eV):", "val": 402.20, "min": 401.2, "max": 403.2, "step": 0.05},
            {"id": "fwhm", "label": "Sc3+ FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "Sc 2p 裂分能 (Split):", "val": 4.55, "min": 4.50, "max": 4.60, "step": 0.01},
        ]
    },

    # 2. Sc-OH / 表面配位缺陷态 (2p双峰)
    "Sc_surface": {
        "name": "Sc-OH / 表面态 (2p双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "Sc_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (Sc-OH)',
        "params": [
            {"id": "pos", "label": "Sc-OH 2p3/2 初值 (eV):", "val": 403.40, "min": 402.8, "max": 404.5, "step": 0.05},
            {"id": "fwhm", "label": "Sc-OH FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Sc 2p 裂分能 (Split):", "val": 4.55, "min": 4.50, "max": 4.60, "step": 0.01},
        ]
    },

    # 3. Sc0 金属单质态 (2p双峰)
    "Sc0_metal": {
        "name": "Sc0 金属态 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "Sc_state",
        "color": ('#475569', '#94a3b8'),  # 金属钢灰
        "label_tex": r'{pos:.2f} (Sc0)',
        "params": [
            {"id": "pos", "label": "Sc0 2p3/2 初值 (eV):", "val": 398.80, "min": 398.0, "max": 399.8, "step": 0.05},
            {"id": "fwhm", "label": "Sc0 FWHM (eV):", "val": 1.00, "min": 0.5, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "Sc 2p 裂分能 (Split):", "val": 4.55, "min": 4.50, "max": 4.60, "step": 0.01},
        ]
    }
}