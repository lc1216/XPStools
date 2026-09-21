"""
xps_database/elements/s.py - S (硫) 专属物理规范与 2p 自旋双峰全套组件
物理规律: 
1. S 2p 自旋-轨道裂分能 (Spin-Orbit Splitting) 严格锁定为 1.18 eV (±0.02 eV)；
2. 2p1/2 与 2p3/2 简并度面积比理论锁定为 1 : 2 (branching_ratio = 0.50)；
3. 覆盖范围: 金属硫化物、二硫键/多硫化物末端硫、桥接硫/单质硫、碳硫共价键、亚硫酸/砜基、硫酸盐及 TFSI-/FSI- 磺酰亚胺盐。
"""
ELEMENT_SYMBOL = "S"
ELEMENT_NAME = "Sulfur (硫·2p全功能双峰组)"
DEFAULT_RANGE = (158.0, 174.0)

SPECIES_DEFINITIONS = {
    # ======================== 第 1 排: 离子态硫、二硫键与单质态 ========================
    # 1. 金属硫化物 (S 2-, 如 Li2S / Na2S / FeS / CoS)
    "S_sulfide": {
        "name": "S2- 金属硫化物 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "S_state",
        "branching_ratio": 0.50,
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (S2-)',
        "params": [
            {"id": "pos", "label": "S2- 2p3/2 初值 (eV):", "val": 161.40, "min": 160.5, "max": 162.2, "step": 0.05},
            {"id": "fwhm", "label": "S2- FWHM (eV):", "val": 1.15, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    },

    # 2. 二硫键 / 多硫化物末端硫 (S2 2- / S_terminal, 如 FeS2 / MoS2 / Li2Sx末端)
    "S_disulfide": {
        "name": "S2 2- 二硫键/末端硫 (2p双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "S_state",
        "branching_ratio": 0.50,
        "color": ('#059669', '#34d399'),  # 翡翠翠绿
        "label_tex": r'{pos:.2f} (S2 2-)',
        "params": [
            {"id": "pos", "label": "S2 2- 2p3/2 初值 (eV):", "val": 162.40, "min": 162.0, "max": 162.9, "step": 0.05},
            {"id": "fwhm", "label": "S2 2- FWHM (eV):", "val": 1.15, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    },

    # 3. 单质硫 / 多硫化物中间桥接硫 (S8 / S_bridge, -S-S-S-)
    "S_elemental": {
        "name": "S8 / 桥接硫 S_bridge (2p双峰)",
        "grid_pos": (0, 2),
        "type": "doublet_p_p",
        "category": "S_state",
        "branching_ratio": 0.50,
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (S8/Bridge)',
        "params": [
            {"id": "pos", "label": "S8 2p3/2 初值 (eV):", "val": 163.60, "min": 163.1, "max": 164.2, "step": 0.05},
            {"id": "fwhm", "label": "S8 FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    },

    # ======================== 第 2 排: 共价碳硫与中间氧化态 ========================
    # 4. 碳-硫共价键 (C-S / C-S-C / 硫掺杂碳基底)
    "S_CS_covalent": {
        "name": "C-S 杂化碳硫 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "S_state",
        "branching_ratio": 0.50,
        "color": ('#0891b2', '#67e8f9'),  # 孔雀青蓝
        "label_tex": r'{pos:.2f} (C-S)',
        "params": [
            {"id": "pos", "label": "C-S 2p3/2 初值 (eV):", "val": 164.20, "min": 163.8, "max": 164.9, "step": 0.05},
            {"id": "fwhm", "label": "C-S FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    },

    # 5. 亚硫酸盐 / 亚砜 / 砜基中间氧化态 (SO3 2- / C-SOx-C)
    "S_sulfoxide": {
        "name": "SO3 2- / 亚砜砜基 (2p双峰)",
        "grid_pos": (1, 1),
        "type": "doublet_p_p",
        "category": "S_state",
        "branching_ratio": 0.50,
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰
        "label_tex": r'{pos:.2f} (SO3/SOx)',
        "params": [
            {"id": "pos", "label": "SOx 2p3/2 初值 (eV):", "val": 166.40, "min": 165.5, "max": 167.3, "step": 0.05},
            {"id": "fwhm", "label": "SOx FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    },

    # ======================== 第 3 排: 高氧化态与强吸电子界面盐 ========================
    # 6. 硫酸根 / 磺酸基高价态 (SO4 2- / -SO3H)
    "S_sulfate": {
        "name": "SO4 2- 硫酸盐 (2p双峰)",
        "grid_pos": (2, 0),
        "type": "doublet_p_p",
        "category": "S_state",
        "branching_ratio": 0.50,
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (SO4 2-)',
        "params": [
            {"id": "pos", "label": "SO4 2p3/2 初值 (eV):", "val": 168.60, "min": 167.9, "max": 169.5, "step": 0.05},
            {"id": "fwhm", "label": "SO4 FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    },

    # 7. 磺酰亚胺盐 (TFSI- / FSI- / 氟化磺酸基, 如 LiTFSI / NaFSI / SEI 钝化膜)
    "S_tfsi": {
        "name": "TFSI- / FSI- 酰亚胺 (2p双峰)",
        "grid_pos": (2, 1),
        "type": "doublet_p_p",
        "category": "S_state",
        "branching_ratio": 0.50,
        "color": ('#9333ea', '#d8b4fe'),  # 明艳紫晶
        "label_tex": r'{pos:.2f} (TFSI-)',
        "params": [
            {"id": "pos", "label": "TFSI- 2p3/2 初值 (eV):", "val": 169.80, "min": 169.2, "max": 170.8, "step": 0.05},
            {"id": "fwhm", "label": "TFSI- FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    }
}