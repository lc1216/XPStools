"""
xps_database/elements/cs.py - Cs (铯) 专属物理规范与 3d 原子级组件
物理规律:
1. 自旋-轨道裂分能: ΔBE ≈ 13.98 eV (化合物实测区间 13.80 ~ 14.20 eV)
2. 面积分支比: 3d3/2 : 3d5/2 严格锁定为 2 : 3 (0.6667)
3. Coster-Kronig 寿命展宽: 重元素 Cs 的 3d3/2 空穴寿命更短，展宽比约为 1.15 (即 FWHM_3d3/2 = 1.15 * FWHM_3d5/2)
"""
ELEMENT_SYMBOL = "Cs"
ELEMENT_NAME = "Caesium (铯·3d)"
DEFAULT_RANGE = (718.0, 745.0)

SPECIES_DEFINITIONS = {
    # Cs+ 3d 自旋双峰 (支持 Coster-Kronig 展宽)
    "Cs+_main": {
        "name": "Cs+ (3d双峰: 3d5/2 + 3d3/2)",
        "grid_pos": (0, 0),
        "type": "doublet_d_cs",
        "category": "Cs_state",
        "branching_ratio": 0.6667,      # 理论简并度面积比 (2:3)
        "ck_broadening": 1.15,          # 3d3/2 相比 3d5/2 的寿命展宽系数
        "color": ('#7c3aed', '#c4b5fd'), # 紫色系，与 Fe 2p 谱线形成鲜明对比
        "label_tex": r'{pos:.2f} (Cs+)',
        "params": [
            {"id": "pos", "label": "Cs+ 3d5/2 初值 (eV):", "val": 724.30, "min": 723.0, "max": 726.0, "step": 0.05},
            {"id": "fwhm", "label": "Cs+ 3d5/2 FWHM (eV):", "val": 1.65, "min": 0.8, "max": 3.0, "step": 0.05},
            {"id": "split", "label": "Cs 3d 裂分能 (Split):", "val": 13.98, "min": 13.80, "max": 14.20, "step": 0.01},
        ]
    }
}