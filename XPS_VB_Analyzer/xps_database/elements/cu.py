"""
xps_database/elements/cu.py - Cu (铜) 专属物理规范 (Cu 2p 经典主峰与强烈卫星峰模型)
能区窗口: 928.0 ~ 968.0 eV
物理特性:
- 轨道类型: p 轨道自旋-轨道双峰 (Cu 2p3/2 与 Cu 2p1/2)
- 简并度面积比 (Branching Ratio): 2p1/2 : 2p3/2 恒等于 1 : 2 (Area_ratio = 0.5000)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 19.85 eV (±0.10 eV)
- 标志特征: Cu2+ 伴随 940~945 eV 强烈特征震激卫星峰 (Shake-up Satellite)
"""
ELEMENT_SYMBOL = "Cu"
ELEMENT_NAME = "Copper (铜·2p)"
DEFAULT_RANGE = (928.0, 968.0)

SPECIES_DEFINITIONS = {
    # 1. Cu2+ 晶格二价态主峰 (2p双峰) -> 专属海青蓝 (Royal Blue)
    "Cu2+_main": {
        "name": "Cu2+ 主峰 (2p双峰, ~933.8 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_p_fe",
        "category": "Cu_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Cu2+)',
        "params": [
            {"id": "pos", "label": "Cu2+ 2p3/2 初值 (eV):", "val": 933.80, "min": 933.0, "max": 934.8, "step": 0.05},
            {"id": "fwhm", "label": "Cu2+ FWHM (eV):", "val": 2.20, "min": 1.4, "max": 3.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 19.85, "min": 19.75, "max": 19.95, "step": 0.01},
        ]
    },

    # 2. Cu+ / Cu0 (一价/零价态 2p双峰，无卫星峰) -> 专属石板灰蓝 (Slate)
    "Cu1_0_main": {
        "name": "Cu+ / Cu0 (2p双峰, ~932.6 eV)",
        "grid_pos": (1, 0),
        "type": "doublet_p_fe",
        "category": "Cu_state",
        "branching_ratio": 0.50,
        "ck_broadening": 1.20,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Cu+/Cu0)',
        "params": [
            {"id": "pos", "label": "Cu+/Cu0 2p3/2 初值 (eV):", "val": 932.60, "min": 932.0, "max": 933.2, "step": 0.05},
            {"id": "fwhm", "label": "Cu+/Cu0 FWHM (eV):", "val": 1.40, "min": 0.9, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 19.85, "min": 19.75, "max": 19.95, "step": 0.01},
        ]
    },

    # 3. Cu2+ 标志性强震激卫星峰 (双峰: 含 942 eV 与 962 eV 伴峰) -> 专属明艳金橙 (Golden Amber)
    "Cu2+_sat_doublet": {
        "name": "Cu2+ 特征强卫星峰 (双峰推荐)",
        "grid_pos": (0, 1),
        "type": "satellite_p_fe",
        "category": "Cu_sat",
        "branching_ratio": 0.50,
        "ck_broadening": 1.25,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Cu2+ Sat)',
        "params": [
            {"id": "pos", "label": "Cu2+ Sat 2p3/2 初值 (eV):", "val": 942.50, "min": 940.5, "max": 944.5, "step": 0.05},
            {"id": "fwhm", "label": "Cu2+ Sat FWHM (eV):", "val": 3.80, "min": 2.5, "max": 6.0, "step": 0.1},
            {"id": "split", "label": "裂分能 (Split):", "val": 19.85, "min": 19.75, "max": 19.95, "step": 0.01},
        ]
    },

    # 4. Cu2+ 卫星峰 (单峰，仅 2p3/2 窄谱拟合使用)
    "Cu2+_sat_single": {
        "name": "Cu2+ 特征卫星峰 (单峰)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "Cu_sat",
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Cu2+ Sat)',
        "params": [
            {"id": "pos", "label": "Cu2+ Sat 中心 (eV):", "val": 942.50, "min": 940.5, "max": 944.5, "step": 0.05},
            {"id": "fwhm", "label": "Cu2+ Sat FWHM (eV):", "val": 3.80, "min": 2.5, "max": 6.0, "step": 0.1},
        ]
    }
}