"""
xps_database/elements/gd.py - Gd (钆) 专属物理规范与 3d/4d 原子级组件
物理规律: 
1. Gd 3d 强自旋裂分能 ΔBE ≈ 32.30 eV，3d5/2 (~1187.5 eV) 与 3d3/2 (~1219.8 eV) 严格遵守 3:2 (0.6667) 简并度面积比。
2. 包含 ~+4.8 eV 的电荷转移 (Shake-up) 卫星双峰。
3. 包含 Gd 4d (~142.5 eV 与 ~147.8 eV, ΔBE ≈ 5.3 eV) 多重态能量轨道。
"""
ELEMENT_SYMBOL = "Gd"
ELEMENT_NAME = "Gadolinium (钆)"
DEFAULT_RANGE = (1180.0, 1232.0)

SPECIES_DEFINITIONS = {
    # 1. Gd3+ 3d 主峰 (自旋双峰: 3d5/2 + 3d3/2) - 国际标准主峰
    "Gd3+_3d_main": {
        "name": "Gd3+ 3d主峰 (3d5/2 + 3d3/2)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Gd_state",
        "color": ('#0891b2', '#67e8f9'),  # 青碧蓝
        "label_tex": r'{pos:.2f} (Gd3+ 3d)',
        "params": [
            {"id": "pos", "label": "Gd3+ 3d5/2 初值 (eV):", "val": 1187.50, "min": 1185.0, "max": 1190.0, "step": 0.05},
            {"id": "fwhm", "label": "Gd3+ 3d FWHM (eV):", "val": 2.50, "min": 1.2, "max": 4.5, "step": 0.05},
            {"id": "split", "label": "Gd 3d 裂分能 (Split):", "val": 32.30, "min": 32.00, "max": 32.60, "step": 0.01},
        ]
    },

    # 2. Gd3+ 3d 电荷转移伴随卫星峰 (双峰)
    "Gd3+_3d_sat": {
        "name": "Gd3+ 3d卫星峰 (Shake-up双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_d",
        "category": "Gd_sat",
        "color": ('#0e7490', '#a5f3fc'),
        "label_tex": r'{pos:.2f} (Gd3+ Sat)',
        "params": [
            {"id": "pos", "label": "Gd3+ Sat 3d5/2 (eV):", "val": 1192.30, "min": 1190.0, "max": 1195.0, "step": 0.05},
            {"id": "fwhm", "label": "Gd3+ Sat FWHM (eV):", "val": 3.20, "min": 1.5, "max": 6.0, "step": 0.1},
            {"id": "split", "label": "Gd 3d 裂分能 (Split):", "val": 32.30, "min": 32.00, "max": 32.60, "step": 0.01},
        ]
    },

    # 3. Gd 4d 多重态分裂峰 (适用于 135-160 eV 浅能区分析)
    "Gd3+_4d_main": {
        "name": "Gd 4d (4d5/2 + 4d3/2 / 多重态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Gd_state",
        "color": ('#0284c7', '#7dd3fc'),
        "label_tex": r'{pos:.2f} (Gd 4d)',
        "params": [
            {"id": "pos", "label": "Gd 4d5/2 初值 (eV):", "val": 142.50, "min": 140.0, "max": 145.0, "step": 0.05},
            {"id": "fwhm", "label": "Gd 4d FWHM (eV):", "val": 3.00, "min": 1.5, "max": 6.0, "step": 0.05},
            {"id": "split", "label": "Gd 4d 裂分能 (Split):", "val": 5.30, "min": 4.80, "max": 5.80, "step": 0.01},
        ]
    }
}