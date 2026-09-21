"""
xps_database/elements/c.py - C (碳) 专属物理规范与 1s 全功能原子级组件
包含: 碳化物、sp2石墨、sp3基准、sp炔碳、氰基/腈基(PBA专属)、含氧/含氮官能团、氟碳化合物及 π-π* 震激伴峰
"""
ELEMENT_SYMBOL = "C"
ELEMENT_NAME = "Carbon (碳·全官能团规范体系)"
DEFAULT_RANGE = (280.0, 295.0)

SPECIES_DEFINITIONS = {
    # ======================== 第 1 排: 杂化骨架碳与低价碳化物 ========================
    # 1. 金属碳化物 (MXene / TiC / Fe3C / Fe-C键)
    "C_carbide": {
        "name": "M-C (金属碳化物/MXene)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "C_state",
        "color": ('#475569', '#94a3b8'),  # 经典暗板岩灰
        "label_tex": r'{pos:.2f} (M-C)',
        "params": [
            {"id": "pos", "label": "M-C 初值 (eV):", "val": 282.50, "min": 281.2, "max": 283.4, "step": 0.05},
            {"id": "fwhm", "label": "M-C FWHM (eV):", "val": 1.25, "min": 0.6, "max": 2.2, "step": 0.05},
        ]
    },

    # 2. sp2 C=C 共轭碳 (石墨烯/导电碳包覆层)
    "C_sp2": {
        "name": "sp2 C=C (共轭碳)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "C_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (sp2 C)',
        "params": [
            {"id": "pos", "label": "sp2 C=C 初值 (eV):", "val": 284.50, "min": 284.1, "max": 284.65, "step": 0.05},
            {"id": "fwhm", "label": "sp2 C=C FWHM (eV):", "val": 1.05, "min": 0.6, "max": 2.0, "step": 0.05},
        ]
    },

    # 3. sp3 C-C / C-H 定标基准碳 (外来污染碳/脂肪烃)
    "C_sp3": {
        "name": "sp3 C-C/C-H (基准碳)",
        "grid_pos": (0, 2),
        "type": "singlet",
        "category": "C_state",
        "color": ('#2563eb', '#60a5fa'),  # 经典皇家蓝
        "label_tex": r'{pos:.2f} (sp3 C)',
        "params": [
            {"id": "pos", "label": "sp3 C-C 初值 (eV):", "val": 284.80, "min": 284.7, "max": 285.1, "step": 0.05},
            {"id": "fwhm", "label": "sp3 C-C FWHM (eV):", "val": 1.20, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # ======================== 第 2 排: 炔碳、配位氰基/氮碳、醚/羟基 ========================
    # 4. sp C≡C 碳碳三键 (石墨炔/炔烃/聚炔等体系)
    "C_sp": {
        "name": "sp C≡C (炔碳)",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "C_state",
        "color": ('#0d9488', '#5eead4'),  # 蓝青色
        "label_tex": r'{pos:.2f} (sp C≡C)',
        "params": [
            {"id": "pos", "label": "sp C≡C 初值 (eV):", "val": 285.60, "min": 285.2, "max": 286.0, "step": 0.05},
            {"id": "fwhm", "label": "sp C≡C FWHM (eV):", "val": 1.15, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # 5. C≡N 氰基/配位氰基 (普鲁士蓝 PBA / 腈类 / CTF 骨架)
    "C_cyano": {
        "name": "C≡N (氰基/普鲁士蓝)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "C_state",
        "color": ('#0891b2', '#67e8f9'),  # 孔雀青蓝
        "label_tex": r'{pos:.2f} (C≡N)',
        "params": [
            {"id": "pos", "label": "C≡N 初值 (eV):", "val": 286.00, "min": 285.6, "max": 286.4, "step": 0.05},
            {"id": "fwhm", "label": "C≡N FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # 6. C-O / C-OH 羟基/醚键 (或 C-N 杂化单键)
    "C_O": {
        "name": "C-O / C-OH (醚/羟基)",
        "grid_pos": (1, 2),
        "type": "singlet",
        "category": "C_state",
        "color": ('#059669', '#34d399'),  # 翡翠翠绿
        "label_tex": r'{pos:.2f} (C-O)',
        "params": [
            {"id": "pos", "label": "C-O 初值 (eV):", "val": 286.30, "min": 285.8, "max": 286.9, "step": 0.05},
            {"id": "fwhm", "label": "C-O FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    },

    # ======================== 第 3 排: 羰基、羧酸酯基、碳酸盐/PVDF ========================
    # 7. C=O 羰基/醌基
    "C_doub_O": {
        "name": "C=O (羰基)",
        "grid_pos": (2, 0),
        "type": "singlet",
        "category": "C_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (C=O)',
        "params": [
            {"id": "pos", "label": "C=O 初值 (eV):", "val": 287.80, "min": 287.2, "max": 288.4, "step": 0.05},
            {"id": "fwhm", "label": "C=O FWHM (eV):", "val": 1.35, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    },

    # 8. O-C=O / COOH 羧基/酯基
    "O_C_O": {
        "name": "O-C=O (羧酸/酯基)",
        "grid_pos": (2, 1),
        "type": "singlet",
        "category": "C_state",
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (O-C=O)',
        "params": [
            {"id": "pos", "label": "O-C=O 初值 (eV):", "val": 289.10, "min": 288.6, "max": 289.7, "step": 0.05},
            {"id": "fwhm", "label": "O-C=O FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    },

    # 9. CO3 2- 碳酸根 / -CF2- (SEI膜/PVDF粘结剂)
    "C_CO3": {
        "name": "CO3 2- / -CF2- (碳酸盐/粘结剂)",
        "grid_pos": (2, 2),
        "type": "singlet",
        "category": "C_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰
        "label_tex": r'{pos:.2f} (CO3/CF2)',
        "params": [
            {"id": "pos", "label": "CO3/CF2 初值 (eV):", "val": 290.40, "min": 289.8, "max": 291.2, "step": 0.05},
            {"id": "fwhm", "label": "CO3/CF2 FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    },

    # ======================== 第 4 排: 特殊高能端 (π-π* 与 -CF3) ========================
    # 10. π -> π* 芳香环震激跃迁伴峰 (Shake-up)
    "C_sat_pi": {
        "name": "π-π* 卫星峰 (Shake-up)",
        "grid_pos": (3, 0),
        "type": "singlet",
        "category": "C_sat",
        "color": ('#be185d', '#f472b6'),  # 玫瑰洋红
        "label_tex": r'{pos:.2f} (π-π*)',
        "params": [
            {"id": "pos", "label": "π-π* 卫星初值 (eV):", "val": 291.60, "min": 290.8, "max": 292.8, "step": 0.05},
            {"id": "fwhm", "label": "π-π* FWHM (eV):", "val": 2.00, "min": 1.2, "max": 3.8, "step": 0.05},
        ]
    },

    # 11. -CF3 三氟甲基 (FEC添加剂/TFSI盐分解产物)
    "C_CF3": {
        "name": "-CF3 (三氟甲基/氟盐)",
        "grid_pos": (3, 1),
        "type": "singlet",
        "category": "C_state",
        "color": ('#9333ea', '#d8b4fe'),  # 明艳浅紫
        "label_tex": r'{pos:.2f} (-CF3)',
        "params": [
            {"id": "pos", "label": "-CF3 初值 (eV):", "val": 293.00, "min": 292.2, "max": 293.8, "step": 0.05},
            {"id": "fwhm", "label": "-CF3 FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    }
}