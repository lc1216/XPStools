"""
xps_database/elements/cs.py - Cs (铯) 专属物理规范 (以 738.4 eV 孤立纯净 3d3/2 峰为基准逆向锁定)
"""
ELEMENT_SYMBOL = "Cs"
ELEMENT_NAME = "Caesium (铯·3d)"
DEFAULT_RANGE = (718.0, 745.0)

SPECIES_DEFINITIONS = {
    # 【核心重构】采用 doublet_d_cs_rev 逆向算子：以高能端不受干扰的 738.4 eV 纯净单峰为基准
    "Cs+_main": {
        "name": "Cs+ (3d双峰: 3d5/2 + 3d3/2)",
        "grid_pos": (0, 0),
        "type": "doublet_d_cs_rev",
        "category": "Cs_state",
        "branching_ratio": 0.6667,      # 3d3/2 : 3d5/2 面积比理论锁定为 2 : 3
        "ck_broadening": 1.15,          # 3d3/2 寿命展宽比
        "color": ('#7c3aed', '#c4b5fd'),
        "label_tex": r'{pos:.2f} (Cs+ 3d3/2)',
        "params": [
            # 初值直接锚定在左侧无干扰孤立尖峰上
            {"id": "pos", "label": "Cs+ 3d3/2 初值 (eV):", "val": 738.40, "min": 737.5, "max": 739.5, "step": 0.05},
            {"id": "fwhm", "label": "Cs+ 3d3/2 FWHM (eV):", "val": 1.90, "min": 1.0, "max": 2.8, "step": 0.05},
            {"id": "split", "label": "Cs 3d 裂分能 (Split):", "val": 13.98, "min": 13.80, "max": 14.20, "step": 0.01},
        ]
    }
}