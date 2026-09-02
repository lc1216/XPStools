"""
xps_database/elements/iodine.py - I (碘) 专属物理规范 (I 3d 双峰模型)
能区窗口: 614.0 ~ 636.0 eV
"""
ELEMENT_SYMBOL = "I"
ELEMENT_NAME = "Iodine (碘·3d)"
DEFAULT_RANGE = (614.0, 636.0)

SPECIES_DEFINITIONS = {
    # 1. I- 无机碘化物 (固态电解质/卤化物骨架/LiI) -> 专属海青蓝 (Royal Blue)
    "I_inorganic": {
        "name": "I- (无机碘化物/骨架)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "I_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (I-)',
        "params": [
            {"id": "pos", "label": "I- 3d5/2 初值 (eV):", "val": 619.40, "min": 618.6, "max": 620.4, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.4, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 11.50, "min": 11.40, "max": 11.60, "step": 0.01},
        ]
    },

    # 2. IO3- 氧化态 (碘酸盐) -> 专属明艳金橙 (Golden Amber)
    "I_iodate": {
        "name": "IO3- (高氧化态)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "I_state",
        "color": ('#d97706', '#fcd34d'),
        "label_tex": r'{pos:.2f} (IO3-)',
        "params": [
            {"id": "pos", "label": "IO3- 3d5/2 (eV):", "val": 624.00, "min": 623.2, "max": 625.0, "step": 0.05},
            {"id": "fwhm", "label": "FWHM (eV):", "val": 1.50, "min": 0.9, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 11.50, "min": 11.40, "max": 11.60, "step": 0.01},
        ]
    }
}