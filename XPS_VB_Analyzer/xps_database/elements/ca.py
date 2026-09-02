"""
xps_database/elements/ca.py - Ca (钙) 专属物理规范 (Ca 2p 经典自旋-轨道双峰模型)
能区窗口: 340.0 ~ 358.0 eV
物理特性:
- 轨道类型: p 轨道自旋-轨道双峰 (Ca 2p3/2 与 Ca 2p1/2)
- 简并度面积比 (Branching Ratio): 2p1/2 : 2p3/2 恒等于 1 : 2 (Area_ratio = 0.5000)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 3.55 eV (±0.05 eV)
"""
ELEMENT_SYMBOL = "Ca"
ELEMENT_NAME = "Calcium (钙·2p)"
DEFAULT_RANGE = (340.0, 358.0)

SPECIES_DEFINITIONS = {
    # 1. CaCO3 晶格态 / 碳酸盐 (2p双峰) -> 专属海青蓝 (Royal Blue)
    "Ca_CO3": {
        "name": "CaCO3 / 晶格钙 (~347.1 eV)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "Ca_state",
        "branching_ratio": 0.50,
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (CaCO3)',
        "params": [
            {"id": "pos", "label": "Ca 2p3/2 初值 (eV):", "val": 347.10, "min": 346.5, "max": 347.7, "step": 0.05},
            {"id": "fwhm", "label": "Ca 2p FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.55, "min": 3.50, "max": 3.60, "step": 0.01},
        ]
    },

    # 2. CaO / Ca(OH)2 氧化物或表面羟基化态 (2p双峰) -> 专属碧翡绿 (Emerald Green)
    "Ca_oxide": {
        "name": "CaO / Ca(OH)2 (~346.3 eV)",
        "grid_pos": (1, 0),
        "type": "doublet_p_p",
        "category": "Ca_state",
        "branching_ratio": 0.50,
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (CaO/OH)',
        "params": [
            {"id": "pos", "label": "Ca 2p3/2 初值 (eV):", "val": 346.30, "min": 345.5, "max": 346.8, "step": 0.05},
            {"id": "fwhm", "label": "Ca 2p FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.55, "min": 3.50, "max": 3.60, "step": 0.01},
        ]
    },

    # 3. CaF2 / CaSO4 强电负性阴离子键合态 (2p双峰) -> 专属明艳金橙 (Amber Orange)
    "Ca_halide": {
        "name": "CaF2 / 硫酸钙 (~348.2 eV)",
        "grid_pos": (2, 0),
        "type": "doublet_p_p",
        "category": "Ca_state",
        "branching_ratio": 0.50,
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (Ca-Halide)',
        "params": [
            {"id": "pos", "label": "Ca 2p3/2 初值 (eV):", "val": 348.20, "min": 347.6, "max": 349.2, "step": 0.05},
            {"id": "fwhm", "label": "Ca 2p FWHM (eV):", "val": 1.45, "min": 0.9, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.55, "min": 3.50, "max": 3.60, "step": 0.01},
        ]
    },

    # 4. Ca0 金属单质 (2p双峰) -> 专属石板灰 (Slate)
    "Ca0_metal": {
        "name": "Ca0 金属态 (~343.8 eV)",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "Ca_state",
        "branching_ratio": 0.50,
        "color": ('#475569', '#94a3b8'),
        "label_tex": r'{pos:.2f} (Ca0)',
        "params": [
            {"id": "pos", "label": "Ca0 2p3/2 初值 (eV):", "val": 343.80, "min": 343.0, "max": 344.8, "step": 0.05},
            {"id": "fwhm", "label": "Ca0 FWHM (eV):", "val": 1.10, "min": 0.7, "max": 1.8, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.55, "min": 3.50, "max": 3.60, "step": 0.01},
        ]
    }
}