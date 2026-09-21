"""
xps_database/elements/p.py - P (磷) 专属物理规范与原子级组件 (全功能矩阵版)
物理规律:
1. P 2p 属于 p 轨道强自旋裂分体系，裂分能锁定为 0.84 eV (±0.02 eV)；
2. 2p1/2 与 2p3/2 面积比理论严格锁定为 1 : 2 (branching_ratio = 0.50)；
3. 覆盖体系: 金属磷化物(M-P)、单质磷(P0/黑磷)、碳磷共价键(C-P)、正磷酸根(PO4)、焦磷酸根(P2O7)、
   含氟磷酸盐/电解质(LixPOyFz / PF6-) 以及深能级 P 2s 单峰交叉验证通道。
"""
ELEMENT_SYMBOL = "P"
ELEMENT_NAME = "Phosphorus (磷·2p全功能双峰组)"
DEFAULT_RANGE = (127.0, 140.0)

SPECIES_DEFINITIONS = {
    # ======================== 第 1 排: 低氧化态与单质磷 (128 - 132.5 eV) ========================
    # 1. 金属磷化物 (P 3-, 如 FeP / CoP / Ni2P / Na3P / Li3P)
    "P_phosphide": {
        "name": "M-P 金属磷化物 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "P_state",
        "branching_ratio": 0.50,
        "color": ('#475569', '#94a3b8'),  # 金属冷板岩灰
        "label_tex": r'{pos:.2f} (M-P)',
        "params": [
            {"id": "pos", "label": "M-P 2p3/2 初值 (eV):", "val": 129.20, "min": 128.2, "max": 130.0, "step": 0.05},
            {"id": "fwhm", "label": "M-P FWHM (eV):", "val": 1.15, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.88, "step": 0.01},
        ]
    },

    # 2. 单质态磷 / 黑磷 / 红磷 (P0, P-P 键合)
    "P_elemental": {
        "name": "P0 单质/黑磷 (2p双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "P_state",
        "branching_ratio": 0.50,
        "color": ('#0d9488', '#5eead4'),  # 蓝青色
        "label_tex": r'{pos:.2f} (P0)',
        "params": [
            {"id": "pos", "label": "P0 2p3/2 初值 (eV):", "val": 130.20, "min": 129.7, "max": 131.0, "step": 0.05},
            {"id": "fwhm", "label": "P0 FWHM (eV):", "val": 1.10, "min": 0.6, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.88, "step": 0.01},
        ]
    },

    # 3. 碳-磷共价键 / 表面次级氧化 (C-P / C-O-P 杂化掺杂态)
    "P_covalent_C": {
        "name": "C-P 杂化共价键 (2p双峰)",
        "grid_pos": (0, 2),
        "type": "doublet_p_p",
        "category": "P_state",
        "branching_ratio": 0.50,
        "color": ('#059669', '#34d399'),  # 翡翠绿
        "label_tex": r'{pos:.2f} (C-P)',
        "params": [
            {"id": "pos", "label": "C-P 2p3/2 初值 (eV):", "val": 131.80, "min": 131.2, "max": 132.6, "step": 0.05},
            {"id": "fwhm", "label": "C-P FWHM (eV):", "val": 1.25, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.88, "step": 0.01},
        ]
    },

    # ======================== 第 2 排: 聚阴离子电池相 (133 - 135 eV) ========================
    # 4. 正磷酸根 (PO4 3-, 如 Na3V2(PO4)3, LiFePO4, Na4Fe3(PO4)2(P2O7))
    "PO4": {
        "name": "PO4 3- 正磷酸根 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "P_state",
        "branching_ratio": 0.50,
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (PO4)',
        "params": [
            {"id": "pos", "label": "PO4 2p3/2 初值 (eV):", "val": 133.30, "min": 132.7, "max": 133.9, "step": 0.05},
            {"id": "fwhm", "label": "PO4 FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.88, "step": 0.01},
        ]
    },

    # 5. 焦磷酸根 (P2O7 4-, 桥氧吸电子使结合能偏高 ~0.8 eV)
    "P2O7": {
        "name": "P2O7 4- 焦磷酸根 (2p双峰)",
        "grid_pos": (1, 1),
        "type": "doublet_p_p",
        "category": "P_state",
        "branching_ratio": 0.50,
        "color": ('#7c3aed', '#a78bfa'),  # 紫罗兰
        "label_tex": r'{pos:.2f} (P2O7)',
        "params": [
            {"id": "pos", "label": "P2O7 2p3/2 初值 (eV):", "val": 134.10, "min": 133.8, "max": 134.8, "step": 0.05},
            {"id": "fwhm", "label": "P2O7 FWHM (eV):", "val": 1.25, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.88, "step": 0.01},
        ]
    },

    # 6. 含氟磷酸盐 / 电解液残留 (LixPOyFz / PF6- / SEI膜高价氟磷相)
    "P_fluorophosphate": {
        "name": "P-F / PF6- 氟磷酸盐 (2p双峰)",
        "grid_pos": (1, 2),
        "type": "doublet_p_p",
        "category": "P_state",
        "branching_ratio": 0.50,
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (P-F/PF6)',
        "params": [
            {"id": "pos", "label": "P-F 2p3/2 初值 (eV):", "val": 135.80, "min": 135.0, "max": 137.2, "step": 0.05},
            {"id": "fwhm", "label": "P-F FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.88, "step": 0.01},
        ]
    },

    # ======================== 第 3 排: P 2s 独立深能级通道 (188 - 195 eV) ========================
    # 7. P 2s 宽谱独立验证单峰 (无自旋裂分，用于避开浅能级干扰时校验总 P 含量)
    "P_2s": {
        "name": "P 2s 独立能级 (单峰)",
        "grid_pos": (2, 0),
        "type": "singlet",
        "category": "P_state",
        "color": ('#b45309', '#fcd34d'),  # 琥珀深金
        "label_tex": r'{pos:.2f} (P 2s)',
        "params": [
            {"id": "pos", "label": "P 2s 峰位初值 (eV):", "val": 190.00, "min": 188.0, "max": 193.0, "step": 0.05},
            {"id": "fwhm", "label": "P 2s FWHM (eV):", "val": 1.80, "min": 0.9, "max": 3.2, "step": 0.05},
        ]
    }
}