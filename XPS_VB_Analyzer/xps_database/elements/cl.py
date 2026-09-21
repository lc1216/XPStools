"""
xps_database/elements/cl.py - Cl (氯) 专属物理规范与 2p 自旋双峰全套组件
物理规律:
1. Cl 2p 自旋-轨道裂分能 (Spin-Orbit Splitting) 严格锁定为 1.60 eV (±0.02 eV)；
2. 2p1/2 与 2p3/2 简并度面积比理论锁定为 1 : 2 (branching_ratio = 0.50)；
3. 覆盖体系: 金属离子氯化物(Cl-)、配位氯/硫卤固态电解质(M-Cl/Li6PS5Cl)、有机共价氯(C-Cl)、
   亚氯酸/氯酸盐中间氧化态(ClO2-/ClO3-) 以及高氯酸根(ClO4-)。
"""
ELEMENT_SYMBOL = "Cl"
ELEMENT_NAME = "Chlorine (氯·2p双峰全功能组)"
DEFAULT_RANGE = (194.0, 212.0)

SPECIES_DEFINITIONS = {
    # ======================== 第 1 排: 离子态、配位态与共价氯 (197 - 202 eV) ========================
    # 1. 典型无机离子氯化物 (Cl-, 如 NaCl / LiCl / KCl / 自由离子态)
    "Cl_inorganic": {
        "name": "Cl- 典型无机氯化物 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "Cl_state",
        "branching_ratio": 0.50,
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (Cl-)',
        "params": [
            {"id": "pos", "label": "Cl- 2p3/2 初值 (eV):", "val": 198.30, "min": 197.5, "max": 199.0, "step": 0.05},
            {"id": "fwhm", "label": "Cl- FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "Cl 2p 裂分能 (Split):", "val": 1.60, "min": 1.55, "max": 1.65, "step": 0.01},
        ]
    },

    # 2. 配位氯化物 / 硫卤固态电解质 (M-Cl / Li6PS5Cl 骨架氯)
    "Cl_coord": {
        "name": "M-Cl 配位氯/固态电解质 (2p双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "Cl_state",
        "branching_ratio": 0.50,
        "color": ('#0891b2', '#67e8f9'),  # 孔雀湖青
        "label_tex": r'{pos:.2f} (M-Cl)',
        "params": [
            {"id": "pos", "label": "M-Cl 2p3/2 初值 (eV):", "val": 199.30, "min": 198.8, "max": 200.0, "step": 0.05},
            {"id": "fwhm", "label": "M-Cl FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "Cl 2p 裂分能 (Split):", "val": 1.60, "min": 1.55, "max": 1.65, "step": 0.01},
        ]
    },

    # 3. 有机氯 / 碳氯共价键 (C-Cl / 芳基-Cl / 烷基-Cl)
    "Cl_organic": {
        "name": "C-Cl 有机共价氯 (2p双峰)",
        "grid_pos": (0, 2),
        "type": "doublet_p_p",
        "category": "Cl_state",
        "branching_ratio": 0.50,
        "color": ('#059669', '#34d399'),  # 翡翠绿
        "label_tex": r'{pos:.2f} (C-Cl)',
        "params": [
            {"id": "pos", "label": "C-Cl 2p3/2 初值 (eV):", "val": 200.60, "min": 200.0, "max": 201.8, "step": 0.05},
            {"id": "fwhm", "label": "C-Cl FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "Cl 2p 裂分能 (Split):", "val": 1.60, "min": 1.55, "max": 1.65, "step": 0.01},
        ]
    },

    # ======================== 第 2 排: 中间及高氧化态含氧酸盐 (204 - 210 eV) ========================
    # 4. 亚氯酸根 / 氯酸根中间氧化态 (ClO2- / ClO3-)
    "Cl_chlorate": {
        "name": "ClO2- / ClO3- 氯酸盐 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "Cl_state",
        "branching_ratio": 0.50,
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (ClO2/3-)',
        "params": [
            {"id": "pos", "label": "ClO3- 2p3/2 初值 (eV):", "val": 205.80, "min": 204.8, "max": 206.8, "step": 0.05},
            {"id": "fwhm", "label": "ClO3- FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Cl 2p 裂分能 (Split):", "val": 1.60, "min": 1.55, "max": 1.65, "step": 0.01},
        ]
    },

    # 5. 高价高氯酸根 (ClO4-, 最高氧化态)
    "Cl_perchlorate": {
        "name": "ClO4- 高氯酸盐 (2p双峰)",
        "grid_pos": (1, 1),
        "type": "doublet_p_p",
        "category": "Cl_state",
        "branching_ratio": 0.50,
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (ClO4-)',
        "params": [
            {"id": "pos", "label": "ClO4- 2p3/2 初值 (eV):", "val": 208.20, "min": 207.2, "max": 209.5, "step": 0.05},
            {"id": "fwhm", "label": "ClO4- FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "Cl 2p 裂分能 (Split):", "val": 1.60, "min": 1.55, "max": 1.65, "step": 0.01},
        ]
    }
}