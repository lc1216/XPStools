"""
xps_database/elements/cs.py - Cs (铯) 专属物理规范与 3d 原子级组件
物理规律: Cs 3d 自旋裂分能 ΔBE ≈ 13.90 eV，3d5/2 (~724.5 eV) 与 3d3/2 (~738.4 eV) 严格遵守 3:2 (0.6667) 简并度面积比
"""
ELEMENT_SYMBOL = "Cs"
ELEMENT_NAME = "Caesium (铯)"
DEFAULT_RANGE = (718.0, 745.0)

SPECIES_DEFINITIONS = {
    # Cs+ 3d 自旋双峰 (3d5/2 + 3d3/2)
    "Cs+_main": {
        "name": "Cs+ (3d双峰: 3d5/2 + 3d3/2)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Cs_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫色系，便于与 Fe 区分
        "label_tex": r'{pos:.2f} (Cs+)',
        "params": [
            {"id": "pos", "label": "Cs+ 3d5/2 初值 (eV):", "val": 724.50, "min": 723.0, "max": 726.0, "step": 0.05},
            {"id": "fwhm", "label": "Cs+ FWHM (eV):", "val": 1.60, "min": 0.8, "max": 3.0, "step": 0.05},
            {"id": "split", "label": "Cs 3d 裂分能 (Split):", "val": 13.90, "min": 13.70, "max": 14.10, "step": 0.01},
        ]
    }
}