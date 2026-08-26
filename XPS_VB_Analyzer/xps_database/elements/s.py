"""
xps_database/elements/s.py - S (硫) 专属物理规范与 2p 原子级组件
物理规律: S 2p 自旋裂分能 ΔBE 严格等于 1.18 eV，2p1/2 与 2p3/2 面积比严格遵守 1:2 (0.50)
"""
ELEMENT_SYMBOL = "S"
ELEMENT_NAME = "Sulfur (硫)"
DEFAULT_RANGE = (158.0, 172.0)

SPECIES_DEFINITIONS = {
    # 1. 金属硫化物 / 低价态硫 (S 2-, 2p3/2 + 2p1/2)
    "S_sulfide": {
        "name": "S2- 硫化物 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "S_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (S2-)',
        "params": [
            {"id": "pos", "label": "S2- 2p3/2 初值 (eV):", "val": 161.60, "min": 160.5, "max": 162.6, "step": 0.05},
            {"id": "fwhm", "label": "S2- FWHM (eV):", "val": 1.15, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    },

    # 2. C-S 键 / 单质硫 / 硫-硫键 (最常见主峰)
    "S_CS_covalent": {
        "name": "C-S / S-S 共价硫 (2p双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "S_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (C-S/S-S)',
        "params": [
            {"id": "pos", "label": "C-S 2p3/2 初值 (eV):", "val": 163.80, "min": 163.0, "max": 164.6, "step": 0.05},
            {"id": "fwhm", "label": "C-S FWHM (eV):", "val": 1.20, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    },

    # 3. 亚砜 / 砜基中间氧化态 (C-SOx-C)
    "S_sulfoxide": {
        "name": "C-SOx-C 亚砜/砜 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "S_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰
        "label_tex": r'{pos:.2f} (SOx)',
        "params": [
            {"id": "pos", "label": "SOx 2p3/2 初值 (eV):", "val": 166.20, "min": 165.2, "max": 167.3, "step": 0.05},
            {"id": "fwhm", "label": "SOx FWHM (eV):", "val": 1.30, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    },

    # 4. 硫酸根 / 磺酸基高价态 (SO4 2-)
    "S_sulfate": {
        "name": "SO4 2- 硫酸盐 (2p双峰)",
        "grid_pos": (1, 1),
        "type": "doublet_p_p",
        "category": "S_state",
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (SO4 2-)',
        "params": [
            {"id": "pos", "label": "SO4 2p3/2 初值 (eV):", "val": 168.60, "min": 167.8, "max": 170.0, "step": 0.05},
            {"id": "fwhm", "label": "SO4 FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "S 2p 裂分能 (Split):", "val": 1.18, "min": 1.14, "max": 1.22, "step": 0.01},
        ]
    }
}