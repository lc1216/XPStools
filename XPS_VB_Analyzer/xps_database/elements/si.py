"""
xps_database/elements/si.py - Si (硅) 专属物理规范与 2p/2s 原子级组件
物理规律:
1. Si 2p 自旋裂分能 ΔBE 严格等于 0.61 eV，2p1/2 与 2p3/2 面积比严格遵守 1:2 (0.50)。
2. Si 2s 为单能级轨道 (singlet)，位于 150-155 eV 浅能区。
"""
ELEMENT_SYMBOL = "Si"
ELEMENT_NAME = "Silicon (硅)"
DEFAULT_RANGE = (97.0, 107.0)

SPECIES_DEFINITIONS = {
    # 1. Si4+ 二氧化硅 / 硅酸盐 / 表面氧化层 (2p双峰) - 最常见态
    "Si4+_oxide": {
        "name": "Si4+ 二氧化硅 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "Si_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (Si4+ 2p)',
        "params": [
            {"id": "pos", "label": "Si4+ 2p3/2 初值 (eV):", "val": 103.40, "min": 102.5, "max": 104.5, "step": 0.05},
            {"id": "fwhm", "label": "Si4+ FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "Si 2p 裂分能 (Split):", "val": 0.61, "min": 0.58, "max": 0.64, "step": 0.01},
        ]
    },

    # 2. Si0 单质硅 / 衬底态 (2p双峰)
    "Si0_metal": {
        "name": "Si0 单质/衬底 (2p双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "Si_state",
        "color": ('#475569', '#94a3b8'),  # 金属钢灰
        "label_tex": r'{pos:.2f} (Si0 2p)',
        "params": [
            {"id": "pos", "label": "Si0 2p3/2 初值 (eV):", "val": 99.40, "min": 98.8, "max": 100.2, "step": 0.05},
            {"id": "fwhm", "label": "Si0 FWHM (eV):", "val": 0.75, "min": 0.4, "max": 1.5, "step": 0.05},
            {"id": "split", "label": "Si 2p 裂分能 (Split):", "val": 0.61, "min": 0.58, "max": 0.64, "step": 0.01},
        ]
    },

    # 3. Si-C 碳化硅 / 界面共价键 (2p双峰)
    "Si_C_bond": {
        "name": "Si-C 共价键 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "Si_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (Si-C 2p)',
        "params": [
            {"id": "pos", "label": "Si-C 2p3/2 初值 (eV):", "val": 100.60, "min": 100.0, "max": 101.4, "step": 0.05},
            {"id": "fwhm", "label": "Si-C FWHM (eV):", "val": 1.10, "min": 0.6, "max": 2.0, "step": 0.05},
            {"id": "split", "label": "Si 2p 裂分能 (Split):", "val": 0.61, "min": 0.58, "max": 0.64, "step": 0.01},
        ]
    },

    # 4. Six+ 亚氧化物过渡态 (Si2O / SiO / Si2O3, 2p双峰)
    "Si_suboxide": {
        "name": "Six+ 亚氧化物 (2p双峰)",
        "grid_pos": (1, 1),
        "type": "doublet_p_p",
        "category": "Si_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰
        "label_tex": r'{pos:.2f} (Six+ 2p)',
        "params": [
            {"id": "pos", "label": "Six+ 2p3/2 初值 (eV):", "val": 101.80, "min": 101.0, "max": 102.5, "step": 0.05},
            {"id": "fwhm", "label": "Six+ FWHM (eV):", "val": 1.25, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "Si 2p 裂分能 (Split):", "val": 0.61, "min": 0.58, "max": 0.64, "step": 0.01},
        ]
    },

    # 5. Si 2s 单峰 (位于 150-155 eV，用于多元素联合解耦)
    "Si_2s": {
        "name": "Si 2s (单峰)",
        "grid_pos": (2, 0),
        "type": "singlet",
        "category": "Si_state",
        "color": ('#0891b2', '#67e8f9'),  # 青碧蓝
        "label_tex": r'{pos:.2f} (Si 2s)',
        "params": [
            {"id": "pos", "label": "Si 2s 峰位 (eV):", "val": 153.20, "min": 151.0, "max": 155.0, "step": 0.05},
            {"id": "fwhm", "label": "Si 2s FWHM (eV):", "val": 1.50, "min": 0.8, "max": 3.0, "step": 0.05},
        ]
    }
}