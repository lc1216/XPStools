"""
xps_database/elements/mo.py - Mo (钼) 专属物理规范与原子级组件 (标准 ASCII 命名)
"""
ELEMENT_SYMBOL = "Mo"
ELEMENT_NAME = "Molybdenum (钼)"
DEFAULT_RANGE = (225.0, 240.0)

SPECIES_DEFINITIONS = {
    "Mo4+": {
        "name": "Mo4+ (3d双峰: 3d5/2 + 3d3/2)",
        "grid_pos": (0, 0),
        "type": "doublet_d",
        "category": "Mo_state",
        "color": ('#059669', '#34d399'),
        "label_tex": r'{pos:.2f} (Mo4+)',
        "params": [
            {"id": "pos", "label": "Mo4+ 3d5/2 初值 (eV):", "val": 229.30, "min": 228.5, "max": 230.5, "step": 0.05},
            {"id": "fwhm", "label": "Mo4+ FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.14, "min": 3.10, "max": 3.20, "step": 0.01},
        ]
    },
    "Mo5+": {
        "name": "Mo5+ (3d双峰: 3d5/2 + 3d3/2)",
        "grid_pos": (1, 0),
        "type": "doublet_d",
        "category": "Mo_state",
        "color": ('#ea580c', '#fb923c'),
        "label_tex": r'{pos:.2f} (Mo5+)',
        "params": [
            {"id": "pos", "label": "Mo5+ 3d5/2 初值 (eV):", "val": 231.50, "min": 230.2, "max": 232.4, "step": 0.05},
            {"id": "fwhm", "label": "Mo5+ FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.14, "min": 3.10, "max": 3.20, "step": 0.01},
        ]
    },
    "Mo6+": {
        "name": "Mo6+ (3d双峰: 3d5/2 + 3d3/2)",
        "grid_pos": (2, 0),
        "type": "doublet_d",
        "category": "Mo_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (Mo6+)',
        "params": [
            {"id": "pos", "label": "Mo6+ 3d5/2 初值 (eV):", "val": 232.85, "min": 232.2, "max": 234.0, "step": 0.05},
            {"id": "fwhm", "label": "Mo6+ FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 3.14, "min": 3.10, "max": 3.20, "step": 0.01},
        ]
    }
}