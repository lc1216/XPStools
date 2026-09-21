"""
xps_database/elements/ce.py - Ce (铈) 专属物理规范 (Ce 3d 强关联自旋双峰 Burroughs 模型)
能区窗口: 875.0 ~ 925.0 eV
物理特性:
- 采用 5 对自旋-轨道耦合双峰 (doublet_d_ce)，裂分能锁定在 ~18.3 - 18.6 eV
- 彻底根除 30 参数维数灾难，自动将 u 峰与 v 峰联动锚定，防止高结合能侧漏空
"""
ELEMENT_SYMBOL = "Ce"
ELEMENT_NAME = "Cerium (铈·3d 经典双峰组)"
DEFAULT_RANGE = (875.0, 928.0)

SPECIES_DEFINITIONS = {
    # 1. Ce3+ v0/u0 低能态 (~880.6 eV / ~899.1 eV)
    "Ce3+_v0_u0": {
        "name": "Ce3+ v0/u0 低能态 (~880.6 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_d_ce",
        "category": "Ce_state",
        "branching_ratio": 0.70,
        "ck_broadening": 1.05,
        "color": ('#059669', '#34d399'),
        "suffix_v": " (v0, 3d5/2)",
        "suffix_u": " (u0, 3d3/2)",
        "label_tex": r'{pos:.2f} (v0/u0)',
        "params": [
            {"id": "pos", "label": "Ce3+ v0 初值 (eV):", "val": 880.60, "min": 879.6, "max": 881.5, "step": 0.05},
            {"id": "fwhm", "label": "Ce3+ v0 FWHM (eV):", "val": 2.10, "min": 1.2, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 18.50, "min": 18.20, "max": 18.80, "step": 0.01},
        ]
    },

    # 2. Ce4+ v/u 基态主峰 (~882.5 eV / ~901.0 eV) -> 吸收中间巨大包峰的关键！
    "Ce4+_v_u": {
        "name": "Ce4+ v/u 主态 (~882.5 eV)",
        "grid_pos": (0, 1),
        "type": "doublet_d_ce",
        "category": "Ce_state",
        "branching_ratio": 0.75,
        "ck_broadening": 1.05,
        "color": ('#0284c7', '#38bdf8'),
        "suffix_v": " (v, 3d5/2)",
        "suffix_u": " (u, 3d3/2)",
        "label_tex": r'{pos:.2f} (v/u)',
        "params": [
            {"id": "pos", "label": "Ce4+ v 初值 (eV):", "val": 882.50, "min": 881.5, "max": 883.5, "step": 0.05},
            {"id": "fwhm", "label": "Ce4+ v FWHM (eV):", "val": 2.10, "min": 1.2, "max": 3.0, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 18.50, "min": 18.20, "max": 18.80, "step": 0.01},
        ]
    },

    # 3. Ce3+ v'/u' 激发态 (~885.5 eV / ~904.0 eV)
    "Ce3+_vprime_uprime": {
        "name": "Ce3+ v'/u' 激发态 (~885.5 eV)",
        "grid_pos": (0, 2),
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
            {"id": "split", "label": "裂分能 (Split):", "val": 18.50, "min": 18.20, "max": 18.80, "step": 0.01},
        ]
    },

    # 4. Ce4+ v''/u'' 杂化态 (~888.8 eV / ~907.4 eV)
    "Ce4+_vmult_umult": {
        "name": "Ce4+ v''/u'' 杂化态 (~888.8 eV)",
        "grid_pos": (1, 0),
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
            {"id": "split", "label": "裂分能 (Split):", "val": 18.60, "min": 18.30, "max": 18.90, "step": 0.01},
        ]
    },

    # 5. Ce4+ v'''/u''' 特征指纹态 (~898.4 eV / ~916.6 eV 指纹峰)
    "Ce4+_vfp_ufp": {
        "name": "Ce4+ v'''/u''' 指纹态 (~898.4 / 916.6 eV)",
        "grid_pos": (1, 1),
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
            {"id": "split", "label": "裂分能 (Split):", "val": 18.40, "min": 18.10, "max": 18.70, "step": 0.01},
        ]
    }
}