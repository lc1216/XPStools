"""
xps_database/elements/mn.py - Mn (锰) 专属物理规范 (完全对齐 Fe 架构·模块化独立选配版)
"""
ELEMENT_SYMBOL = "Mn"
ELEMENT_NAME = "Manganese (锰)"
DEFAULT_RANGE = (636.0, 660.0)

SPECIES_DEFINITIONS = {
    # =========================================================================
    # 1. Mn2+ 体系 (Row 0)
    # =========================================================================
    # (0, 0) Mn2+ 主峰 (2p双峰) -> 专属天蓝色 (Blue)
    "Mn2+_main": {
        "name": "Mn2+ 主峰 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Mn_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Mn2+)',
        "params": [
            {"id": "pos", "label": "Mn2+ 2p3/2 初值 (eV):", "val": 641.10, "min": 640.2, "max": 641.8, "step": 0.05},
            {"id": "fwhm", "label": "Mn2+ FWHM (eV):", "val": 1.65, "min": 0.8, "max": 3.0, "step": 0.05},
            {"id": "split", "label": "Mn2+ 裂分能 (Split):", "val": 11.70, "min": 11.55, "max": 11.85, "step": 0.01},
        ]
    },

    # (0, 1) Mn2+ 卫星峰 (单峰，仅 2p3/2) -> 专属翡翠绿 (Emerald Green)
    "Mn2+_sat_single": {
        "name": "Mn2+ 卫星峰 (单峰)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "Mn_sat",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Mn2+ Sat)',
        "params": [
            {"id": "pos", "label": "Mn2+ Sat 初值 (eV):", "val": 646.60, "min": 645.5, "max": 647.8, "step": 0.05},
            {"id": "fwhm", "label": "Mn2+ Sat FWHM (eV):", "val": 2.60, "min": 1.2, "max": 4.5, "step": 0.1},
        ]
    },

    # (0, 2) Mn2+ 卫星峰 (双峰: 含 658 eV 伴峰) -> 专属翡翠绿 (Emerald Green)
    "Mn2+_sat_doublet": {
        "name": "Mn2+ 卫星峰 (双峰)",
        "grid_pos": (0, 2),
        "type": "satellite_p_fe",
        "category": "Mn_sat",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Mn2+ Sat)',
        "params": [
            {"id": "pos", "label": "Mn2+ Sat 2p3/2 (eV):", "val": 646.60, "min": 645.5, "max": 647.8, "step": 0.05},
            {"id": "fwhm", "label": "Mn2+ Sat FWHM (eV):", "val": 2.60, "min": 1.2, "max": 4.5, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 11.70, "min": 11.55, "max": 11.85, "step": 0.01},
        ]
    },

    # (0, 3) Mn2+ 多重态伴峰 (可选) -> 主峰天蓝，伴峰专属浅海蓝 (Cyan)
    "Mn2+_mult": {
        "name": "Mn2+ 642eV多重态伴峰 (选配)",
        "grid_pos": (0, 3),
        "type": "fe3_mult",
        "category": "Mn_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "color_mult": ('#0369a1', '#7dd3fc'),
        "label_tex": r'{pos:.2f} (Mn2+ Mult)',
        "params": [
            {"id": "pos", "label": "Mn2+ 主峰参考 (eV):", "val": 641.10, "min": 640.2, "max": 641.8, "step": 0.05},
            {"id": "fwhm", "label": "Mn2+ FWHM (eV):", "val": 1.50, "min": 0.8, "max": 2.8, "step": 0.05},
            {"id": "mult_shift", "label": "伴峰位移 (ΔeV):", "val": 1.10, "min": 0.8, "max": 1.5, "step": 0.05},
            {"id": "mult_ratio", "label": "伴峰高度比:", "val": 0.45, "min": 0.10, "max": 0.80, "step": 0.02},
            {"id": "split", "label": "裂分能 (Split):", "val": 11.70, "min": 11.55, "max": 11.85, "step": 0.01},
        ]
    },

    # =========================================================================
    # 2. Mn3+ 体系 (Row 1)
    # =========================================================================
    # (1, 0) Mn3+ 主峰 (2p双峰) -> 专属紫罗兰 (Purple)
    "Mn3+_main": {
        "name": "Mn3+ 主峰 (2p双峰)",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Mn_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#7c3aed', '#c4b5fd'),
        "label_tex": r'{pos:.2f} (Mn3+)',
        "params": [
            {"id": "pos", "label": "Mn3+ 2p3/2 初值 (eV):", "val": 642.00, "min": 641.4, "max": 642.7, "step": 0.05},
            {"id": "fwhm", "label": "Mn3+ FWHM (eV):", "val": 1.85, "min": 0.8, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "Mn3+ 裂分能 (Split):", "val": 11.70, "min": 11.55, "max": 11.85, "step": 0.01},
        ]
    },

    # (1, 1) Mn3+ 卫星峰 (单峰) -> 专属明艳金黄 (Golden Amber)
    "Mn3+_sat_single": {
        "name": "Mn3+ 卫星峰 (单峰)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "Mn_sat",
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Mn3+ Sat)',
        "params": [
            {"id": "pos", "label": "Mn3+ Sat 初值 (eV):", "val": 647.50, "min": 646.5, "max": 648.8, "step": 0.05},
            {"id": "fwhm", "label": "Mn3+ Sat FWHM (eV):", "val": 2.80, "min": 1.2, "max": 4.8, "step": 0.1},
        ]
    },

    # (1, 2) Mn3+ 卫星峰 (双峰) -> 专属明艳金黄 (Golden Amber)
    "Mn3+_sat_doublet": {
        "name": "Mn3+ 卫星峰 (双峰)",
        "grid_pos": (1, 2),
        "type": "satellite_p_fe",
        "category": "Mn_sat",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Mn3+ Sat)',
        "params": [
            {"id": "pos", "label": "Mn3+ Sat 2p3/2 (eV):", "val": 647.50, "min": 646.5, "max": 648.8, "step": 0.05},
            {"id": "fwhm", "label": "Mn3+ Sat FWHM (eV):", "val": 2.80, "min": 1.2, "max": 4.8, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 11.70, "min": 11.55, "max": 11.85, "step": 0.01},
        ]
    },

    # (1, 3) Mn3+ 多重态伴峰 (可选) -> 主峰紫罗兰，伴峰专属浅紫 (Light Purple)
    "Mn3+_mult": {
        "name": "Mn3+ 643eV多重态伴峰 (选配)",
        "grid_pos": (1, 3),
        "type": "fe3_mult",
        "category": "Mn_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#7c3aed', '#c4b5fd'),
        "color_mult": ('#6d28d9', '#ddd6fe'),
        "label_tex": r'{pos:.2f} (Mn3+ Mult)',
        "params": [
            {"id": "pos", "label": "Mn3+ 主峰参考 (eV):", "val": 642.00, "min": 641.4, "max": 642.7, "step": 0.05},
            {"id": "fwhm", "label": "Mn3+ FWHM (eV):", "val": 1.60, "min": 0.8, "max": 3.0, "step": 0.05},
            {"id": "mult_shift", "label": "伴峰位移 (ΔeV):", "val": 1.20, "min": 0.8, "max": 1.6, "step": 0.05},
            {"id": "mult_ratio", "label": "伴峰高度比:", "val": 0.50, "min": 0.10, "max": 0.80, "step": 0.02},
            {"id": "split", "label": "裂分能 (Split):", "val": 11.70, "min": 11.55, "max": 11.85, "step": 0.01},
        ]
    },

    # =========================================================================
    # 3. Mn4+ 与 Mn0 体系 (Row 2)
    # =========================================================================
    # (2, 0) Mn4+ 主峰 (2p双峰) -> 专属暖橙色 (Orange)
    "Mn4+_main": {
        "name": "Mn4+ 主峰 (2p双峰)",
        "grid_pos": (2, 0),
        "type": "doublet_p_fe",
        "category": "Mn_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Mn4+)',
        "params": [
            {"id": "pos", "label": "Mn4+ 2p3/2 初值 (eV):", "val": 643.00, "min": 642.4, "max": 643.8, "step": 0.05},
            {"id": "fwhm", "label": "Mn4+ FWHM (eV):", "val": 1.65, "min": 0.8, "max": 2.8, "step": 0.05},
            {"id": "split", "label": "Mn4+ 裂分能 (Split):", "val": 11.70, "min": 11.55, "max": 11.85, "step": 0.01},
        ]
    },

    # (2, 1) Mn0 金属态 (2p双峰) -> 专属金属钢灰 (Steel Grey)
    "Mn0_metal": {
        "name": "Mn0 金属态 (2p双峰)",
        "grid_pos": (2, 1),
        "type": "doublet_p_fe",
        "category": "Mn_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.20,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Mn0)',
        "params": [
            {"id": "pos", "label": "Mn0 2p3/2 初值 (eV):", "val": 638.80, "min": 638.0, "max": 639.6, "step": 0.05},
            {"id": "fwhm", "label": "Mn0 FWHM (eV):", "val": 1.25, "min": 0.6, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "Mn0 裂分能 (Split):", "val": 11.70, "min": 11.55, "max": 11.85, "step": 0.01},
        ]
    }
}