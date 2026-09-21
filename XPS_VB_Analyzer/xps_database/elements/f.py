"""
xps_database/elements/f.py - F (氟) 专属物理规范与 1s 全能级原子级组件
物理规律:
1. F 1s 属于 s 轨道无自旋裂分的纯单峰 (singlet) 体系；
2. 结合能受氟原子局部电荷转移主导: 离子性越强结核能越低 (LiF ~684.8 eV)，共价及高氟代聚合物结合能逐渐向高能移动；
3. 覆盖体系: 无机金属氟化物(LiF/MF)、半离子性氟(Semi-ionic C-F)、氟磷酸盐(LixPOyFz)、聚偏氟乙烯(PVDF/PTFE) 以及 TFSI-/PF6- 阴离子盐。
"""
ELEMENT_SYMBOL = "F"
ELEMENT_NAME = "Fluorine (氟·1s全功能体系)"
DEFAULT_RANGE = (680.0, 696.0)

SPECIES_DEFINITIONS = {
    # ======================== 第 1 排: 离子态与界面转化相 (683 - 688 eV) ========================
    # 1. 金属氟化物 (完全离子键，如 LiF / NaF / KF / MFx, 电池 SEI 膜最核心成分)
    "F_metal": {
        "name": "LiF / M-F (金属离子氟化物)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "F_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (LiF/MF)',
        "params": [
            {"id": "pos", "label": "LiF/M-F 初值 (eV):", "val": 684.80, "min": 684.0, "max": 685.6, "step": 0.05},
            {"id": "fwhm", "label": "LiF/M-F FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
        ]
    },

    # 2. 半离子型/弱配位氟 (Semi-ionic C-F / 氟化碳层间氟)
    "F_semi_ionic": {
        "name": "Semi-ionic C-F (半离子态氟)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "F_state",
        "color": ('#0d9488', '#5eead4'),  # 蓝青色
        "label_tex": r'{pos:.2f} (Semi-ionic)',
        "params": [
            {"id": "pos", "label": "半离子氟 初值 (eV):", "val": 686.40, "min": 685.8, "max": 687.0, "step": 0.05},
            {"id": "fwhm", "label": "半离子氟 FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.4, "step": 0.05},
        ]
    },

    # 3. 氟磷酸盐中间相 (LixPOyFz / P-F 键, LiPF6 电解液分解界面相)
    "F_phosphate": {
        "name": "LixPOyFz / P-F (氟磷酸化合物)",
        "grid_pos": (0, 2),
        "type": "singlet",
        "category": "F_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (P-F/POyFz)',
        "params": [
            {"id": "pos", "label": "P-F 初值 (eV):", "val": 687.20, "min": 686.7, "max": 687.8, "step": 0.05},
            {"id": "fwhm", "label": "P-F FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.4, "step": 0.05},
        ]
    },

    # ======================== 第 2 排: 聚合物与吸电子电解质盐 (688 - 692 eV) ========================
    # 4. 共价氟 / 聚合物粘结剂 (C-F / -CF2-, PVDF / PTFE 粘结剂特征峰)
    "F_organic": {
        "name": "C-F / PVDF (有机共价氟)",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "F_state",
        "color": ('#059669', '#34d399'),  # 翡翠绿
        "label_tex": r'{pos:.2f} (PVDF/C-F)',
        "params": [
            {"id": "pos", "label": "PVDF/C-F 初值 (eV):", "val": 688.20, "min": 687.6, "max": 688.9, "step": 0.05},
            {"id": "fwhm", "label": "PVDF FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    },

    # 5. 强吸电子氟化物 (TFSI- / FSI- / PF6- 阴离子盐 / -CF3 端基)
    "F_salt": {
        "name": "TFSI- / PF6- / -CF3 (强吸电子盐)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "F_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰
        "label_tex": r'{pos:.2f} (TFSI/PF6)',
        "params": [
            {"id": "pos", "label": "阴离子盐 初值 (eV):", "val": 689.40, "min": 688.8, "max": 690.5, "step": 0.05},
            {"id": "fwhm", "label": "阴离子盐 FWHM (eV):", "val": 1.50, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    }
}