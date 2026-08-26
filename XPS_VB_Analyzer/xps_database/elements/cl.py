"""
xps_database/elements/cl.py - Cl (氯) 专属物理规范与 2p 原子级组件
物理规律: Cl 2p 自旋裂分能 ΔBE 严格等于 1.60 eV，2p1/2 与 2p3/2 面积比严格遵守 1:2 (0.50)
"""
ELEMENT_SYMBOL = "Cl"
ELEMENT_NAME = "Chlorine (氯)"
DEFAULT_RANGE = (194.0, 210.0)

SPECIES_DEFINITIONS = {
    # 1. 无机离子态氯 / 金属氯化物 (Cl-, 2p双峰) - 最核心常见态
    "Cl_inorganic": {
        "name": "Cl- 无机氯化物 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "Cl_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (Cl- 2p)',
        "params": [
            {"id": "pos", "label": "Cl- 2p3/2 初值 (eV):", "val": 198.40, "min": 197.5, "max": 199.5, "step": 0.05},
            {"id": "fwhm", "label": "Cl- FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "Cl 2p 裂分能 (Split):", "val": 1.60, "min": 1.55, "max": 1.65, "step": 0.01},
        ]
    },

    # 2. 有机氯 / C-Cl 共价键 (2p双峰)
    "Cl_organic": {
        "name": "C-Cl 共价/有机氯 (2p双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "Cl_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (C-Cl 2p)',
        "params": [
            {"id": "pos", "label": "C-Cl 2p3/2 初值 (eV):", "val": 200.60, "min": 199.8, "max": 201.8, "step": 0.05},
            {"id": "fwhm", "label": "C-Cl FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "Cl 2p 裂分能 (Split):", "val": 1.60, "min": 1.55, "max": 1.65, "step": 0.01},
        ]
    },

    # 3. 高价氯酸盐 / 高氯酸根 (ClO4-, 2p双峰)
    "Cl_perchlorate": {
        "name": "ClO4- 高氯酸盐 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "Cl_state",
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (ClO4- 2p)',
        "params": [
            {"id": "pos", "label": "ClO4- 2p3/2 初值 (eV):", "val": 208.00, "min": 207.0, "max": 209.2, "step": 0.05},
            {"id": "fwhm", "label": "ClO4- FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Cl 2p 裂分能 (Split):", "val": 1.60, "min": 1.55, "max": 1.65, "step": 0.01},
        ]
    }
}