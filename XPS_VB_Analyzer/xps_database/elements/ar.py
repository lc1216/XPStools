"""
xps_database/elements/ar.py - Ar (氩) 专属物理规范 (Ar 2p 离子刻蚀注入态模型)
能区窗口: 236.0 ~ 248.0 eV
物理特性:
- 轨道类型: p 轨道自旋-轨道双峰 (Ar 2p3/2 与 Ar 2p1/2)
- 简并度面积比 (Branching Ratio): 2p1/2 : 2p3/2 恒等于 1 : 2 (Area_ratio = 0.5000)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 2.14 eV (±0.04 eV)
"""
ELEMENT_SYMBOL = "Ar"
ELEMENT_NAME = "Argon (氩·2p)"
DEFAULT_RANGE = (236.0, 248.0)

SPECIES_DEFINITIONS = {
    # 1. 表面离子溅射刻蚀注入态 (2p双峰) -> 专属海青蓝 (Royal Blue)
    "Ar_implanted": {
        "name": "Ar 注入态 (刻蚀残留/嵌入)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "Ar_state",
        "branching_ratio": 0.50,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Ar 2p3/2)',
        "params": [
            {"id": "pos", "label": "Ar 2p3/2 初值 (eV):", "val": 242.00, "min": 241.2, "max": 242.8, "step": 0.05},
            {"id": "fwhm", "label": "Ar 2p FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.2, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.14, "min": 2.10, "max": 2.20, "step": 0.01},
        ]
    },

    # 2. 弱结合态 / 笼状孔道捕集态 -> 专属明艳金橙 (Amber Orange)
    "Ar_trapped": {
        "name": "Ar 捕集/吸附态",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "Ar_state",
        "branching_ratio": 0.50,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Trapped Ar)',
        "params": [
            {"id": "pos", "label": "Ar 2p3/2 初值 (eV):", "val": 243.00, "min": 242.4, "max": 243.8, "step": 0.05},
            {"id": "fwhm", "label": "Ar 2p FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 2.14, "min": 2.10, "max": 2.20, "step": 0.01},
        ]
    }
}