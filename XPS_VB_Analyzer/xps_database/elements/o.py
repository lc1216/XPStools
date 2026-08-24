"""
xps_database/elements/o.py - O (氧) 专属物理规范与原子级组件
"""
ELEMENT_SYMBOL = "O"
ELEMENT_NAME = "Oxygen (氧)"
DEFAULT_RANGE = (527.0, 536.0)

SPECIES_DEFINITIONS = {
    "O_latt": {
        "name": "晶格氧 O_latt (~530.0-531.0 eV)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "O_state",
        "color": ('#e11d48', '#fda4af'),
        "label_tex": r'{pos:.2f} $\mathrm{{(O_{{latt}})}}$',
        "params": [
            {"id": "pos", "label": "O_latt 峰位 (eV):", "val": 530.80, "min": 529.5, "max": 531.5, "step": 0.05},
            {"id": "fwhm", "label": "O_latt FWHM (eV):", "val": 1.35, "min": 0.7, "max": 2.5, "step": 0.05},
        ]
    },
    "O_def": {
        "name": "缺陷氧/羟基氧 O_def/OOH (~531.5-532.5 eV)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "O_state",
        "color": ('#d97706', '#fde68a'),
        "label_tex": r'{pos:.2f} $\mathrm{{(O_{{def}})}}$',
        "params": [
            {"id": "pos", "label": "O_def 峰位 (eV):", "val": 531.80, "min": 531.2, "max": 532.8, "step": 0.05},
            {"id": "fwhm", "label": "O_def FWHM (eV):", "val": 1.50, "min": 0.7, "max": 2.5, "step": 0.05},
        ]
    },
    "O_ads": {
        "name": "吸附氧/吸附水 O_ads/H2O (~532.8-534.5 eV)",
        "grid_pos": (0, 2),
        "type": "singlet",
        "category": "O_state",
        "color": ('#854d0e', '#fef08a'),
        "label_tex": r'{pos:.2f} $\mathrm{{(O_{{ads}})}}$',
        "params": [
            {"id": "pos", "label": "O_ads 峰位 (eV):", "val": 533.20, "min": 532.5, "max": 534.5, "step": 0.05},
            {"id": "fwhm", "label": "O_ads FWHM (eV):", "val": 1.60, "min": 0.7, "max": 2.8, "step": 0.05},
        ]
    }
}