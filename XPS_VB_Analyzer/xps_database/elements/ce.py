"""
xps_database/elements/ce.py - Ce (铈) 专属物理规范 (包含 Ce 4d 纯净抗干扰体系与 Ce 3d 经典体系)

规范说明:
1. Ce 4d 能区 (102.0 ~ 128.0 eV):
   - 极其适用于含 Co (如 CoFe 普鲁士蓝 PBA)、Ni 等严重覆盖 Ce 3d 俄歇区间的复杂体系；
   - 4d 自旋-轨道裂分能: ~3.15 eV (面积比 4d3/2 : 4d5/2 锁定为 2:3)；
   - Ce3+ 4d 双峰: 4d5/2 位于 ~108.5 eV；
   - Ce4+ 4d 双峰: 4d5/2 位于 ~110.8 eV；
   - Ce4+ 特征指纹伴峰: 位于 ~122.2 eV (单电子电荷转移关联态，Ce4+ 判据)。

2. Ce 3d 能区 (875.0 ~ 928.0 eV):
   - 经典的 5 对自旋双峰 Burroughs 关联模型。
"""
ELEMENT_SYMBOL = "Ce"
ELEMENT_NAME = "Cerium (铈·含4d与3d)"
DEFAULT_RANGE = (102.0, 128.0)  # 默认优先载入纯净抗干扰的 4d 区间

SPECIES_DEFINITIONS = {
    # =========================================================================
    # 【方案 A】Ce 4d 抗俄歇干扰标准体系 (推荐含 Co 材料优先勾选此组)
    # =========================================================================
    # 1. Ce3+ 4d 双峰 (4d5/2 + 4d3/2) -> 专属碧翡绿 (Emerald Green)
    "Ce3+_4d": {
        "name": "Ce3+ 4d 双峰 (~108.5 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Ce_state",
        "branching_ratio": 0.6667,      # 4d3/2 : 4d5/2 面积比理论锁定为 2 : 3
        "ck_broadening": 1.10,          # 寿命展宽修正
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Ce3+ 4d)',
        "params": [
            {"id": "pos", "label": "Ce3+ 4d5/2 初值 (eV):", "val": 108.50, "min": 107.5, "max": 109.5, "step": 0.05},
            {"id": "fwhm", "label": "Ce3+ 4d FWHM (eV):", "val": 2.20, "min": 1.2, "max": 3.5, "step": 0.05},
            {"id": "split", "label": "4d 裂分能 (Split):", "val": 3.15, "min": 3.00, "max": 3.35, "step": 0.01},
        ]
    },

    # 2. Ce4+ 4d 双峰 (4d5/2 + 4d3/2) -> 专属海青蓝 (Royal Blue)
    "Ce4+_4d": {
        "name": "Ce4+ 4d 双峰 (~110.8 eV)",
        "grid_pos": (0, 1),
        "type": "doublet_d",
        "category": "Ce_state",
        "branching_ratio": 0.6667,      # 面积比 2 : 3
        "ck_broadening": 1.10,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ce4+ 4d)',
        "params": [
            {"id": "pos", "label": "Ce4+ 4d5/2 初值 (eV):", "val": 110.80, "min": 109.8, "max": 111.8, "step": 0.05},
            {"id": "fwhm", "label": "Ce4+ 4d FWHM (eV):", "val": 2.30, "min": 1.2, "max": 3.5, "step": 0.05},
            {"id": "split", "label": "4d 裂分能 (Split):", "val": 3.15, "min": 3.00, "max": 3.35, "step": 0.01},
        ]
    },

    # 3. Ce4+ 4d 专属高能特征伴峰 (~122.2 eV 指纹峰) -> 专属明艳深靛蓝 (Deep Indigo)
    "Ce4+_4d_sat": {
        "name": "Ce4+ 4d 指纹伴峰 (~122.2 eV)",
        "grid_pos": (0, 2),
        "type": "singlet",
        "category": "Ce_sat",
        "color": ('#4338ca', '#818cf8'),
        "label_tex": r'{pos:.2f} (Ce4+ 4d Sat)',
        "params": [
            {"id": "pos", "label": "Ce4+ 4d 伴峰初值 (eV):", "val": 122.20, "min": 120.8, "max": 123.5, "step": 0.05},
            {"id": "fwhm", "label": "伴峰 FWHM (eV):", "val": 2.80, "min": 1.5, "max": 4.5, "step": 0.05},
        ]
    },

    # =========================================================================
    # 【方案 B】Ce 3d 强关联 10 峰双峰组 (仅在无 Co/Ni 俄歇干扰的常规体系使用)
    # =========================================================================
    # 4. Ce3+ v0/u0 双峰态 (~880.6 eV / ~899.1 eV)
    "Ce3+_3d_v0_u0": {
        "name": "Ce3+ 3d v0/u0 双峰 (~880.6 eV)",
        "grid_pos": (1, 0),
        "type": "doublet_d_ce",
        "category": "Ce_state",
        "branching_ratio": 0.70,
        "ck_broadening": 1.05,
        "color": ('#047857', '#6ee7b7'),
        "suffix_v": " (v0, 3d5/2)",
        "suffix_u": " (u0, 3d3/2)",
        "label_tex": r'{pos:.2f} (v0/u0)',
        "params": [
            {"id": "pos", "label": "Ce3+ v0 初值 (eV):", "val": 880.60, "min": 879.6, "max": 881.5, "step": 0.05},
            {"id": "fwhm", "label": "Ce3+ v0 FWHM (eV):", "val": 2.10, "min": 1.2, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "3d 裂分能 (Split):", "val": 18.50, "min": 18.20, "max": 18.80, "step": 0.01},
        ]
    },

    # 5. Ce4+ v/u 主态双峰 (~882.5 eV / ~901.0 eV)
    "Ce4+_3d_v_u": {
        "name": "Ce4+ 3d v/u 主态双峰 (~882.5 eV)",
        "grid_pos": (1, 1),
        "type": "doublet_d_ce",
        "category": "Ce_state",
        "branching_ratio": 0.75,
        "ck_broadening": 1.05,
        "color": ('#0369a1', '#7dd3fc'),
        "suffix_v": " (v, 3d5/2)",
        "suffix_u": " (u, 3d3/2)",
        "label_tex": r'{pos:.2f} (v/u)',
        "params": [
            {"id": "pos", "label": "Ce4+ v 初值 (eV):", "val": 882.50, "min": 881.5, "max": 883.5, "step": 0.05},
            {"id": "fwhm", "label": "Ce4+ v FWHM (eV):", "val": 2.10, "min": 1.2, "max": 3.0, "step": 0.05},
            {"id": "split", "label": "3d 裂分能 (Split):", "val": 18.50, "min": 18.20, "max": 18.80, "step": 0.01},
        ]
    },

    # 6. Ce3+ v'/u' 激发态双峰 (~885.5 eV / ~904.0 eV)
    "Ce3+_3d_vprime_uprime": {
        "name": "Ce3+ 3d v'/u' 激发态 (~885.5 eV)",
        "grid_pos": (1, 2),
        "type": "doublet_d_ce",
        "category": "Ce_state",
        "branching_ratio": 0.70,
        "ck_broadening": 1.05,
        "color": ('#d97706', '#fbbf24'),
        "suffix_v": " (v', 3d5/2)",
        "suffix_u": " (u', 3d3/2)",
        "label_tex": r'{pos:.2f} (v\'/u\')',
        "params": [
            {"id": "pos", "label": "Ce3+ v' 初值 (eV):", "val": 885.50, "min": 884.5, "max": 886.5, "step": 0.05},
            {"id": "fwhm", "label": "Ce3+ v' FWHM (eV):", "val": 2.30, "min": 1.2, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "3d 裂分能 (Split):", "val": 18.50, "min": 18.20, "max": 18.80, "step": 0.01},
        ]
    },

    # 7. Ce4+ v''/u'' 杂化态双峰 (~888.8 eV / ~907.4 eV)
    "Ce4+_3d_vmult_umult": {
        "name": "Ce4+ 3d v''/u'' 杂化态 (~888.8 eV)",
        "grid_pos": (2, 0),
        "type": "doublet_d_ce",
        "category": "Ce_state",
        "branching_ratio": 0.75,
        "ck_broadening": 1.05,
        "color": ('#0891b2', '#67e8f9'),
        "suffix_v": " (v'', 3d5/2)",
        "suffix_u": " (u'', 3d3/2)",
        "label_tex": r'{pos:.2f} (v\'\'/u\'\')',
        "params": [
            {"id": "pos", "label": "Ce4+ v'' 初值 (eV):", "val": 888.80, "min": 887.8, "max": 889.8, "step": 0.05},
            {"id": "fwhm", "label": "Ce4+ v'' FWHM (eV):", "val": 2.30, "min": 1.2, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "3d 裂分能 (Split):", "val": 18.60, "min": 18.30, "max": 18.90, "step": 0.01},
        ]
    },

    # 8. Ce4+ v'''/u''' 指纹态双峰 (~898.4 / 916.6 eV)
    "Ce4+_3d_vfp_ufp": {
        "name": "Ce4+ 3d v'''/u''' 指纹态 (~916.6 eV)",
        "grid_pos": (2, 1),
        "type": "doublet_d_ce",
        "category": "Ce_state",
        "branching_ratio": 0.80,
        "ck_broadening": 1.05,
        "color": ('#4f46e5', '#a5b4fc'),
        "suffix_v": " (v''', 3d5/2)",
        "suffix_u": " (u''', 3d3/2)",
        "label_tex": r'{pos:.2f} (v\'\'\'/u\'\'\')',
        "params": [
            {"id": "pos", "label": "Ce4+ v''' 初值 (eV):", "val": 898.20, "min": 897.2, "max": 899.2, "step": 0.05},
            {"id": "fwhm", "label": "Ce4+ v''' FWHM (eV):", "val": 2.20, "min": 1.2, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "3d 裂分能 (Split):", "val": 18.40, "min": 18.10, "max": 18.70, "step": 0.01},
        ]
    }
}