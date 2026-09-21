"""
xps_database/elements/n.py - N (氮) 专属物理规范与 1s 全功能原子级组件
物理规律: N 1s 属于 s 轨道无自旋裂分的单峰体系 (singlet)。
覆盖体系: 金属氮化物(M-N)、普鲁士蓝配位氰基(M-N#C)、吡啶氮、三嗪/亚胺氮、吡咯/酰亚胺氮、
         石墨/季铵氮、氧化氮、亚硝酸盐(NO2-)、高价硝酸盐(NO3-)。
"""
ELEMENT_SYMBOL = "N"
ELEMENT_NAME = "Nitrogen (氮·全官能团规范体系)"
DEFAULT_RANGE = (392.0, 410.0)

SPECIES_DEFINITIONS = {
    # ======================== 第 1 排: 离子态与配位键能区 (396 - 398.5 eV) ========================
    # 1. 金属氮化物 (Metal-N / TiN / VN / FeN)
    "N_metal": {
        "name": "Metal-N (金属氮化物)",
        "grid_pos": (0, 0),
        "type": "singlet",
        "category": "N_state",
        "color": ('#475569', '#94a3b8'),  # 金属冷钢灰
        "label_tex": r'{pos:.2f} (Metal-N)',
        "params": [
            {"id": "pos", "label": "金属氮 初值 (eV):", "val": 396.80, "min": 396.0, "max": 397.5, "step": 0.05},
            {"id": "fwhm", "label": "金属氮 FWHM (eV):", "val": 1.20, "min": 0.6, "max": 2.2, "step": 0.05},
        ]
    },

    # 2. 普鲁士蓝配位氰基氮 (M-N#C / 普鲁士蓝 PBA 骨架专属)
    "N_cyano_coord": {
        "name": "M-N≡C (普鲁士蓝配位氰基)",
        "grid_pos": (0, 1),
        "type": "singlet",
        "category": "N_state",
        "color": ('#0891b2', '#67e8f9'),  # 孔雀湖青
        "label_tex": r'{pos:.2f} (M-N#C)',
        "params": [
            {"id": "pos", "label": "配位氰基 初值 (eV):", "val": 397.90, "min": 397.4, "max": 398.3, "step": 0.05},
            {"id": "fwhm", "label": "配位氰基 FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # 3. 吡啶氮 (Pyridinic N - 碳缺陷边缘配位活性位)
    "N_pyridinic": {
        "name": "Pyridinic N (吡啶氮)",
        "grid_pos": (0, 2),
        "type": "singlet",
        "category": "N_state",
        "color": ('#0284c7', '#38bdf8'),  # 科技天蓝
        "label_tex": r'{pos:.2f} (Pyridinic N)',
        "params": [
            {"id": "pos", "label": "吡啶氮 初值 (eV):", "val": 398.50, "min": 398.0, "max": 398.9, "step": 0.05},
            {"id": "fwhm", "label": "吡啶氮 FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # ======================== 第 2 排: 芳杂环骨架与有机电解液键 (398.8 - 402 eV) ========================
    # 4. 三嗪环 / 亚胺键 (Triazine N / C=N-C, CTF / COF / 聚合物)
    "N_triazine": {
        "name": "C=N-C (三嗪/亚胺氮)",
        "grid_pos": (1, 0),
        "type": "singlet",
        "category": "N_state",
        "color": ('#0d9488', '#5eead4'),  # 蓝青色
        "label_tex": r'{pos:.2f} (Triazine N)',
        "params": [
            {"id": "pos", "label": "三嗪/亚胺 初值 (eV):", "val": 399.00, "min": 398.6, "max": 399.5, "step": 0.05},
            {"id": "fwhm", "label": "三嗪/亚胺 FWHM (eV):", "val": 1.25, "min": 0.7, "max": 2.2, "step": 0.05},
        ]
    },

    # 5. 吡咯氮 / 胺基 / 磺酰亚胺 (Pyrrolic / Amine / TFSI- / FSI-)
    "N_pyrrolic": {
        "name": "Pyrrolic/Amine/TFSI- (吡咯/胺基)",
        "grid_pos": (1, 1),
        "type": "singlet",
        "category": "N_state",
        "color": ('#059669', '#34d399'),  # 翡翠绿
        "label_tex": r'{pos:.2f} (Pyrrolic N)',
        "params": [
            {"id": "pos", "label": "吡咯/胺基 初值 (eV):", "val": 400.10, "min": 399.6, "max": 400.7, "step": 0.05},
            {"id": "fwhm", "label": "吡咯/胺基 FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.4, "step": 0.05},
        ]
    },

    # 6. 石墨氮 / 季铵氮 (Graphitic / Quaternary N - 掺杂碳体相晶格)
    "N_graphitic": {
        "name": "Graphitic N (石墨氮/季铵)",
        "grid_pos": (1, 2),
        "type": "singlet",
        "category": "N_state",
        "color": ('#d97706', '#fcd34d'),  # 琥珀金黄
        "label_tex": r'{pos:.2f} (Graphitic N)',
        "params": [
            {"id": "pos", "label": "石墨氮 初值 (eV):", "val": 401.40, "min": 400.8, "max": 402.0, "step": 0.05},
            {"id": "fwhm", "label": "石墨氮 FWHM (eV):", "val": 1.30, "min": 0.7, "max": 2.4, "step": 0.05},
        ]
    },

    # ======================== 第 3 排: 高氧化态与界面含氧盐能区 (402.5 - 408 eV) ========================
    # 7. 氧化氮 (N-Oxide / Pyridinic N-O)
    "N_oxide": {
        "name": "N-Oxide (氧化氮/吡啶氮-O)",
        "grid_pos": (2, 0),
        "type": "singlet",
        "category": "N_state",
        "color": ('#ea580c', '#fb923c'),  # 暖橙色
        "label_tex": r'{pos:.2f} (N-Oxide)',
        "params": [
            {"id": "pos", "label": "氧化氮 初值 (eV):", "val": 402.90, "min": 402.2, "max": 403.8, "step": 0.05},
            {"id": "fwhm", "label": "氧化氮 FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    },

    # 8. 亚硝酸根 (NO2 - / 界面还原副产物)
    "N_nitrite": {
        "name": "NO2- 亚硝酸根 (~404.5 eV)",
        "grid_pos": (2, 1),
        "type": "singlet",
        "category": "N_state",
        "color": ('#9333ea', '#d8b4fe'),  # 亮紫罗兰
        "label_tex": r'{pos:.2f} (NO2-)',
        "params": [
            {"id": "pos", "label": "NO2- 初值 (eV):", "val": 404.50, "min": 403.9, "max": 405.3, "step": 0.05},
            {"id": "fwhm", "label": "NO2- FWHM (eV):", "val": 1.40, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    },

    # 9. 硝酸盐 / 高价硝基物种 (NO3 - / SEI 钝化膜层)
    "N_nitrate": {
        "name": "NO3- 硝酸根 (~407.0 eV)",
        "grid_pos": (2, 2),
        "type": "singlet",
        "category": "N_state",
        "color": ('#7c3aed', '#c4b5fd'),  # 纯正紫罗兰
        "label_tex": r'{pos:.2f} (NO3-)',
        "params": [
            {"id": "pos", "label": "NO3- 初值 (eV):", "val": 407.00, "min": 406.0, "max": 408.0, "step": 0.05},
            {"id": "fwhm", "label": "NO3- FWHM (eV):", "val": 1.45, "min": 0.8, "max": 2.5, "step": 0.05},
        ]
    }
}