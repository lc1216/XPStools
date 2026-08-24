"""
xps_database/elements/p.py - P (磷) 专属物理规范与原子级组件 (标准 ASCII 命名)
"""
ELEMENT_SYMBOL = "P"
ELEMENT_NAME = "Phosphorus (磷)"
DEFAULT_RANGE = (128.0, 138.0)

SPECIES_DEFINITIONS = {
    "PO4": {
        "name": "正磷酸根 PO4 (2p双峰)",
        "grid_pos": (0, 0),
        "type": "doublet_p_p",
        "category": "P_state",
        "color": ('#0284c7', '#38bdf8'),
        "label_tex": r'{pos:.2f} (PO4)',
        "params": [
            {"id": "pos", "label": "PO4 2p3/2 初值 (eV):", "val": 133.20, "min": 131.0, "max": 136.0, "step": 0.05},
            {"id": "fwhm", "label": "PO4 FWHM (eV):", "val": 1.25, "min": 0.6, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.90, "step": 0.01},
        ]
    },
    "P2O7": {
        "name": "焦磷酸根 P2O7 (2p双峰)",
        "grid_pos": (0, 1),
        "type": "doublet_p_p",
        "category": "P_state",
        "color": ('#7c3aed', '#a78bfa'),
        "label_tex": r'{pos:.2f} (P2O7)',
        "params": [
            {"id": "pos", "label": "P2O7 2p3/2 初值 (eV):", "val": 134.00, "min": 133.0, "max": 136.0, "step": 0.05},
            {"id": "fwhm", "label": "P2O7 FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.5, "step": 0.05},
            {"id": "split", "label": "裂分能 (Split):", "val": 0.84, "min": 0.80, "max": 0.90, "step": 0.01},
        ]
    }
}