"""
xps_database/elements/o.py - O (氧) 专属物理规范与 1s 全能级组件
参考文献依据:
D. J. Morgan et al., Surface and Interface Analysis, 2026, 58, 89-95 (Insight Notes on O 1s).

核心物理原则:
1. O 1s 属于无自旋裂分的单峰体系 (singlet)。
2. 金属晶格氧结合能受离子性/共价性强弱主导:
   - 钙钛矿/碱土/常规过渡金属晶格氧覆盖 528.0 ~ 530.8 eV，高离子性使结合能更低；
   - 聚阴离子磷酸盐 (PO4/P2O7) 强共价诱导效应使其跃升至 531.0 ~ 532.5 eV；
3. FWHM 物理差异: 晶格氧较窄 (1.2-1.6 eV)，羟基、碳酸盐及磷酸盐等因构型无序性稍宽 (1.6-2.0 eV)。
4. 彻底消除“氧空位”伪概念 (空位无电子出射)，还原为金属表面配位羟基 (M-OH)。
5. UHV 环境下室温物理吸附水高度解离脱附，吸附水仅作为按需可选组件。
"""
ELEMENT_SYMBOL = "O"
ELEMENT_NAME = "Oxygen (氧·Morgan标准细分体系)"
DEFAULT_RANGE = (525.0, 542.0)

SPECIES_DEFINITIONS = {
    # ======================== 第 1 排: 离子态晶格与聚阴离子主体骨架 ========================
    # 1. 金属氧化物晶格氧 (涵盖钙钛矿、碱土氧化物、过渡金属与稀土氧化物 M-O-M)
    "O_metal_latt": {
        "name": "金属晶格氧 M-O_latt (~529.5 eV)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "O_state",
        "color": ('#e11d48', '#fda4af'),  # 玫瑰绯红
        "label_tex": r'{pos:.2f} (M-O)',
        "params": [
            # 下界拓展至 528.0 eV 兼容钙钛矿/碱土氧化物，初值设在 529.5 eV，FWHM 初值 1.35 eV
            {"id": "pos", "label": "M-O_latt 初值 (eV):", "val": 529.50, "min": 528.0, "max": 530.6, "step": 0.05},
            {"id": "fwhm", "label": "M-O_latt FWHM (eV):", "val": 1.35, "min": 0.8, "max": 1.8, "step": 0.05},
        ]
    },

    # 2. 聚阴离子正磷酸/端基氧 (PO4 3- / P-O-M 共价骨架)
    "O_poly_terminal": {
        "name": "聚阴离子正磷酸/端基氧 P-O-M (~531.1 eV)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "O_state",
        "color": ('#0284c7', '#7dd3fc'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (P-O-M)',
        "params": [
            {"id": "pos", "label": "P-O-M 初值 (eV):", "val": 531.10, "min": 530.6, "max": 531.6, "step": 0.05},
            {"id": "fwhm", "label": "P-O-M FWHM (eV):", "val": 1.65, "min": 1.0, "max": 2.2, "step": 0.05},
        ]
    },

    # 3. 聚阴离子焦磷酸桥氧 (P2O7 4- / P-O-P 强共价桥联)
    "O_poly_bridge": {
        "name": "焦磷酸桥氧 P-O-P (~531.9 eV)",
        "grid_pos": (0, 2),
        "type": "singlet",
        "category": "O_state",
        "color": ('#2563eb', '#93c5fd'),  # 经典宝蓝
        "label_tex": r'{pos:.2f} (P-O-P)',
        "params": [
            {"id": "pos", "label": "P-O-P 初值 (eV):", "val": 531.90, "min": 531.5, "max": 532.5, "step": 0.05},
            {"id": "fwhm", "label": "P-O-P FWHM (eV):", "val": 1.65, "min": 1.0, "max": 2.2, "step": 0.05},
        ]
    },

    # ======================== 第 2 排: 表面羟基化、钝化盐与有机碳氧 ========================
    # 4. 表面金属羟基 (M-OH，由微量水解离形成，严格排除氧空位误导)
    "O_surface_moh": {
        "name": "表面金属羟基 M-OH (~531.2 eV)",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "O_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (M-OH)',
        "params": [
            # 文献明确过渡金属羟基位于 531.0 - 532.0 eV，FWHM 普遍在 1.6 - 2.0 eV 偏宽
            {"id": "pos", "label": "M-OH 初值 (eV):", "val": 531.20, "min": 530.8, "max": 532.0, "step": 0.05},
            {"id": "fwhm", "label": "M-OH FWHM (eV):", "val": 1.75, "min": 1.1, "max": 2.3, "step": 0.05},
        ]
    },

    # 5. 无机碳酸盐 (CO3 2-，表面钝化/残碱/空气暴露反应物)
    "O_CO3": {
        "name": "无机碳酸盐 CO3 2- (~531.8 eV)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "O_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 紫罗兰
        "label_tex": r'{pos:.2f} (CO3 2-)',
        "params": [
            {"id": "pos", "label": "CO3 2- 初值 (eV):", "val": 531.80, "min": 531.2, "max": 532.4, "step": 0.05},
            {"id": "fwhm", "label": "CO3 2- FWHM (eV):", "val": 1.65, "min": 1.0, "max": 2.2, "step": 0.05},
        ]
    },

    # 6. 表面碳层官能团 / 外来碳氧 (C-O / C-OH / C=O)
    "O_organic_C": {
        "name": "表面碳层 C-O / C=O (~532.8 eV)",
        "grid_pos": (1, 2),
        "type": "singlet",
        "category": "O_state",
        "color": ('#059669', '#6ee7b7'),  # 翡翠绿
        "label_tex": r'{pos:.2f} (C-O)',
        "params": [
            {"id": "pos", "label": "C-O 初值 (eV):", "val": 532.80, "min": 532.3, "max": 533.4, "step": 0.05},
            {"id": "fwhm", "label": "C-O FWHM (eV):", "val": 1.55, "min": 0.9, "max": 2.4, "step": 0.05},
        ]
    },

    # ======================== 第 3 排: 酯基、水分子与能量损失伴峰 ========================
    # 7. 羧基/酯基 (O-C=O / 聚合物粘结剂 PAA 等)
    "O_ester": {
        "name": "羧酸/酯基 O-C=O (~533.6 eV)",
        "grid_pos": (2, 0),
        "type": "singlet",
        "category": "O_state",
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (O-C=O)',
        "params": [
            {"id": "pos", "label": "O-C=O 初值 (eV):", "val": 533.60, "min": 533.1, "max": 534.3, "step": 0.05},
            {"id": "fwhm", "label": "O-C=O FWHM (eV):", "val": 1.50, "min": 0.8, "max": 2.3, "step": 0.05},
        ]
    },

    # 8. 分子态吸附水 (H2O_ads，按需可选，用于低温测试或严重水化样品)
    "O_H2O_ads": {
        "name": "吸附水/水化分子 H2O_ads (~534.5 eV)",
        "grid_pos": (2, 1),
        "type": "singlet",
        "category": "O_state",
        "color": ('#0891b2', '#a5f3fc'),  # 澄澈湖蓝
        "label_tex": r'{pos:.2f} (H2O_ads)',
        "params": [
            {"id": "pos", "label": "H2O_ads 初值 (eV):", "val": 534.50, "min": 533.8, "max": 535.5, "step": 0.05},
            {"id": "fwhm", "label": "H2O_ads FWHM (eV):", "val": 1.65, "min": 0.9, "max": 2.5, "step": 0.05},
        ]
    },

    # 9. 介电等离激元集体激发能量损失峰 (Plasmon Loss Feature，高出晶格氧约 4-12 eV)
    "O_loss": {
        "name": "能量损失峰 Plasmon (~536.5 eV)",
        "grid_pos": (2, 2),
        "type": "singlet",
        "category": "O_sat",
        "color": ('#64748b', '#cbd5e1'),  # 冷板岩灰
        "label_tex": r'{pos:.2f} (Plasmon)',
        "params": [
            {"id": "pos", "label": "Plasmon 初值 (eV):", "val": 536.50, "min": 535.0, "max": 539.0, "step": 0.05},
            {"id": "fwhm", "label": "Plasmon FWHM (eV):", "val": 2.20, "min": 1.0, "max": 4.5, "step": 0.05},
        ]
    }
}