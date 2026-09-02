"""
xps_database/elements/ce.py - Ce (铈) 专属物理规范 (Ce 3d 经典 Burroughs 多体终态模型)
能区窗口: 875.0 ~ 925.0 eV
物理特性:
- 轨道类型: d 轨道自旋-轨道双峰 (Ce 3d5/2 标记为 v, Ce 3d3/2 标记为 u)
- 简并度面积比 (Branching Ratio): 3d3/2 : 3d5/2 恒等于 2 : 3 (Area_ratio = 0.6667)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 18.60 eV (±0.10 eV)
"""
ELEMENT_SYMBOL = "Ce"
ELEMENT_NAME = "Cerium (铈·3d)"
DEFAULT_RANGE = (875.0, 925.0)

SPECIES_DEFINITIONS = {
    # ======================== 1. Ce4+ 物种组分 (v/u, v''/u'', v'''/u''') ========================
    # 1.1 Ce4+ 基底贡献主峰 (v / u 双峰) -> 专属海青蓝 (Royal Blue)
    "Ce4+_main": {
        "name": "Ce4+ v/u 主态 (~882.5 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Ce_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (v)',
        "params": [
            {"id": "pos", "label": "Ce4+ v (3d5/2) 初值 (eV):", "val": 882.50, "min": 881.8, "max": 883.2, "step": 0.05},
            {"id": "fwhm", "label": "Ce4+ v FWHM (eV):", "val": 2.20, "min": 1.4, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 18.60, "min": 18.40, "max": 18.75, "step": 0.01},
        ]
    },

    # 1.2 Ce4+ 杂化配位双峰 (v'' / u'' 双峰) -> 专属蔚蓝 (Sky Blue)
    "Ce4+_mult": {
        "name": "Ce4+ v''/u'' 杂化态 (~888.8 eV)",
        "grid_pos": (0, 1),
        "type": "doublet_d",
        "category": "Ce_state",
        "color": ('#0369a1', '#7dd3fc'),
        "label_tex": r'{pos:.2f} (v\'\')',
        "params": [
            {"id": "pos", "label": "Ce4+ v'' (3d5/2) 初值 (eV):", "val": 888.80, "min": 888.0, "max": 889.6, "step": 0.05},
            {"id": "fwhm", "label": "Ce4+ v'' FWHM (eV):", "val": 2.40, "min": 1.5, "max": 3.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 18.60, "min": 18.40, "max": 18.75, "step": 0.01},
        ]
    },

    # 1.3 Ce4+ 特征高能指纹峰 (v''' / u''' 双峰) -> 专属深海湛蓝 (Deep Indigo)
    "Ce4+_fingerprint": {
        "name": "Ce4+ v'''/u''' 指纹态 (~916.6 eV)",
        "grid_pos": (0, 2),
        "type": "doublet_d",
        "category": "Ce_state",
        "color": ('#1e40af', '#93c5fd'),
        "label_tex": r'{pos:.2f} (v\'\'\')',
        "params": [
            {"id": "pos", "label": "Ce4+ v''' (3d5/2) 初值 (eV):", "val": 916.60, "min": 915.8, "max": 917.4, "step": 0.05},
            {"id": "fwhm", "label": "Ce4+ v''' FWHM (eV):", "val": 2.20, "min": 1.4, "max": 3.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 18.60, "min": 18.40, "max": 18.75, "step": 0.01},
        ]
    },

    # ======================== 2. Ce3+ 物种组分 (v0/u0, v'/u') ========================
    # 2.1 Ce3+ 缺陷低能态 (v0 / u0 双峰) -> 专属碧翡绿 (Emerald Green)
    "Ce3+_v0": {
        "name": "Ce3+ v0/u0 低能态 (~880.6 eV)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Ce_state",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (v0)',
        "params": [
            {"id": "pos", "label": "Ce3+ v0 (3d5/2) 初值 (eV):", "val": 880.60, "min": 879.8, "max": 881.4, "step": 0.05},
            {"id": "fwhm", "label": "Ce3+ v0 FWHM (eV):", "val": 2.30, "min": 1.4, "max": 3.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 18.60, "min": 18.40, "max": 18.75, "step": 0.01},
        ]
    },

    # 2.2 Ce3+ 特征主激发态 (v' / u' 双峰) -> 专属明艳金橙 (Amber Orange)
    "Ce3+_vprime": {
        "name": "Ce3+ v'/u' 激发态 (~885.5 eV)",
        "grid_pos": (1, 1),
        "type": "doublet_d",
        "category": "Ce_state",
        "color": ('#d97706', '#fbbf24'),
        "label_tex": r'{pos:.2f} (v\')',
        "params": [
            {"id": "pos", "label": "Ce3+ v' (3d5/2) 初值 (eV):", "val": 885.50, "min": 884.7, "max": 886.3, "step": 0.05},
            {"id": "fwhm", "label": "Ce3+ v' FWHM (eV):", "val": 2.40, "min": 1.5, "max": 3.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 18.60, "min": 18.40, "max": 18.75, "step": 0.01},
        ]
    }
}