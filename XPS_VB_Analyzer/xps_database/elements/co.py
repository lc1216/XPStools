"""
xps_database/elements/co.py - Co (钴·2p) PBA普鲁士蓝类似物规范 (左右解耦与主峰动态分支版)
物理设计规则:
1. 主峰 (Co 3+, Co 2+) 采用 doublet_p_p 5参数算子:
   - 允许自旋面积分支比在 [0.45, 0.58] 动态区间内微调，彻底包容 Coster-Kronig 寿命展宽与仪器透射差异；
   - 裂分能覆盖 15.40-15.95 eV，对准 797.6 eV 实验尖顶。
2. 卫星峰 (Co 2+ Sat. 1, Co 2+ Sat. 2) 采用 satellite_p 5参数算子:
   - 左右两翼高度完全独立解耦优化，不设固定比例，左翼可平缓贴底、右翼可自由吸收；
   - 唯一硬性物理红线: 无论左侧还是右侧，卫星峰高度均严格受限于对应主峰 (sat_ratio_max <= 0.45 / 0.35)。
3. 纯净 ASCII 命名，杜绝字符集方块缺字与 GUI 控件代码溢出。
"""
ELEMENT_SYMBOL = "Co"
ELEMENT_NAME = "Cobalt (钴·CoFe-PBA解耦双价态标准组)"
DEFAULT_RANGE = (770.0, 812.0)

SPECIES_DEFINITIONS = {
    # 1. Co 3+ 主峰态 (对标文献低结合能尖锐主峰)
    "Co3+_main": {
        "name": "Co 3+",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "Co_state",
        "branching_ratio": 0.50,              # 初始参考分支比
        "branching_ratio_bounds": (0.45, 0.58), # 允许算法在物理容差范围内动态调优
        "ck_broadening": 1.15,
        "color": ('#f43f5e', '#fda4af'),      # 珊瑚粉红
        "label_tex": r'{pos:.2f} (Co 3+)',
        "params": [
            {"id": "pos", "label": "Co 3+ 2p3/2 初值 (eV):", "val": 781.30, "min": 780.6, "max": 781.8, "step": 0.05},
            {"id": "fwhm", "label": "Co 3+ FWHM (eV):", "val": 2.00, "min": 1.4, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.35, "min": 15.00, "max": 15.60, "step": 0.01},
        ]
    },

    # 2. Co 2+ 主峰态 (对标高结合能配位肩峰)
    "Co2+_main": {
        "name": "Co 2+",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "Co_state",
        "branching_ratio": 0.54,              # 提升初值，包容 797.6 eV 峰高
        "branching_ratio_bounds": (0.45, 0.58), # 允许算法在物理容差范围内动态调优
        "ck_broadening": 1.18,
        "color": ('#0284c7', '#7dd3fc'),      # 天空宝蓝
        "label_tex": r'{pos:.2f} (Co 2+)',
        "params": [
            {"id": "pos", "label": "Co 2+ 2p3/2 初值 (eV):", "val": 782.10, "min": 781.5, "max": 782.9, "step": 0.05},
            {"id": "fwhm", "label": "Co 2+ FWHM (eV):", "val": 2.00, "min": 1.4, "max": 2.6, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.70, "min": 15.40, "max": 15.95, "step": 0.01},
        ]
    },

    # 3. Co 2+ 第一特征震激伴峰 (左右解耦，唯一约束: 峰高小于主峰)
    "Co2+_sat1": {
        "name": "Co 2+ Sat. 1",
        "grid_pos": (1, 0),
        "type": "satellite_p",
        "category": "Co_sat",
        "parent_key": "Co2+_main",
        "sat_ratio_max": 0.45,                # 唯一红线: 高度必须小于主峰 (上限锁定在 45% 以内)
        "ck_broadening": 1.15,
        "color": ('#10b981', '#a7f3d0'),      # 浅薄荷绿
        "label_tex": r'{pos:.2f} (Co 2+ Sat. 1)',
        "params": [
            {"id": "pos", "label": "Sat 1 初值 (eV):", "val": 785.10, "min": 784.0, "max": 786.5, "step": 0.05},
            {"id": "fwhm", "label": "Sat 1 FWHM (eV):", "val": 2.60, "min": 1.2, "max": 4.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.65, "min": 15.20, "max": 16.00, "step": 0.01},
        ]
    },

    # 4. Co 2+ 第二特征震激伴峰 (左右解耦，唯一约束: 峰高小于主峰)
    "Co2+_sat2": {
        "name": "Co 2+ Sat. 2",
        "grid_pos": (1, 1),
        "type": "satellite_p",
        "category": "Co_sat",
        "parent_key": "Co2+_main",
        "sat_ratio_max": 0.35,                # 唯一红线: 高度必须小于主峰 (上限锁定在 35% 以内)
        "ck_broadening": 1.15,
        "color": ('#8b5cf6', '#ddd6fe'),      # 浅淡紫
        "label_tex": r'{pos:.2f} (Co 2+ Sat. 2)',
        "params": [
            {"id": "pos", "label": "Sat 2 初值 (eV):", "val": 788.20, "min": 787.0, "max": 789.8, "step": 0.05},
            {"id": "fwhm", "label": "Sat 2 FWHM (eV):", "val": 2.80, "min": 1.4, "max": 4.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 15.65, "min": 15.20, "max": 16.00, "step": 0.01},
        ]
    }
}