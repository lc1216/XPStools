# XPS 元素物理规范库（由数据自动生成）

> 本文件由 `tools/render_element_docs.py` 从 `xps_database/data/elements/*.json` 生成，请勿手工编辑；要改数据请改 JSON，然后重跑生成脚本。
> 共 **78** 个元素，**246** 个物种定义。

## 1. 分峰算子类型（数据契约，定义于 `xps_database/registry.py`）

| type | 参数个数 | 必需参数 | 高度是否按父峰比例耦合 | 面积比缺省 | 说明 |
|---|---|---|---|---|---|
| `singlet` | 3 | pos, fwhm | 是 |  | 单峰 (高斯/洛伦兹混合线型) |
| `satellite_single` | 3 | pos, fwhm | 是 |  | 单峰卫星 (高度为主峰高度的比例) |
| `doublet_p_fe` | 4 | pos, fwhm, split | 否 | 0.55 | Fe/Mn 类 2p 双峰 (2p3/2 + 2p1/2) |
| `doublet_p_p` | 5 | pos, fwhm, split | 否 | 0.5 | 金属/Co 2p 双峰，分支比作为拟合量 |
| `doublet_p` | 5 | pos, fwhm, split, fwhm_fac | 否 | 0.5 | 通用 2p 双峰，伴峰展宽由 fwhm_fac 参数给出 |
| `satellite_p` | 5 | pos, fwhm, split | 是 |  | 左右解耦的 2p 双峰卫星 (两翼高度独立) |
| `satellite_p_fe` | 5 | pos, fwhm, split | 是 |  | Fe/Mn 类 2p 双峰卫星 |
| `doublet_d` | 4 | pos, fwhm, split | 否 | 0.6667 | 通用 d 轨道双峰 (3d/4d/5d: j=5/2 + j=3/2) |
| `doublet_d_ce` | 4 | pos, fwhm, split | 否 | 0.75 | Ce 3d 的 v/u 双峰对 (强关联体系) |
| `doublet_d_cs` | 4 | pos, fwhm, split | 否 | 0.6667 | (预留) Cs 类 d 双峰，当前无物种使用 |
| `doublet_d_cs_rev` | 4 | pos, fwhm, split | 否 | 0.6667 | 逆向导出的 d 双峰: pos 是高结合能基准峰，伴峰向低结合能侧反推 |
| `doublet_f` | 4 | pos, fwhm, split | 否 | 0.75 | 通用 f 轨道双峰 (4f: j=7/2 + j=5/2) |
| `fe3_mult` | 6 | pos, fwhm, mult_shift, mult_ratio, split | 否 | 0.55 | Fe/Mn 2p 多重态伴峰 (主峰 + 伴峰，各带自旋伙伴共 4 峰) |
| `biesinger_multiplet` | 3 | pos, fwhm | 否 |  | Biesinger 多重态线组 (峰位/强度/参考宽度由 multiplet_peaks 给出) |

## 2. 元素总览

| 元素 | 名称 | 默认分析区间 (eV) | 物种数 | 谱线 | 用到的 type |
|---|---|---|---|---|---|
| **Ag** | Silver (银·3d) | 364 ~ 378 | 2 | 3d | doublet_d |
| **Al** | Aluminum (铝·2p) | 68 ~ 80 | 2 | 2p | doublet_p_p |
| **Ar** | Argon (氩·2p) | 236 ~ 248 | 2 | 2p | doublet_p_p |
| **As** | Arsenic (砷·3d) | 38 ~ 49 | 2 | 3d | doublet_d |
| **Au** | Gold (金·4f) | 80 ~ 95 | 3 | 4f | doublet_f |
| **B** | Boron (硼) | 185 ~ 196 | 5 | 1s | singlet |
| **Ba** | Barium (钡·3d) | 772 ~ 802 | 2 | 3d | doublet_d |
| **Be** | Beryllium (铍·1s) | 108 ~ 120 | 2 | 1s | singlet |
| **Bi** | Bismuth (铋·4f) | 153 ~ 170 | 3 | 4f | doublet_f |
| **Br** | Bromine (溴·3d) | 64 ~ 75 | 2 | 3d | doublet_d |
| **C** | Carbon (碳·全官能团规范体系) | 280 ~ 295 | 11 | 1s | satellite_single, singlet |
| **Ca** | Calcium (钙·2p) | 340 ~ 358 | 4 | 2p | doublet_p_p |
| **Cd** | Cadmium (镉·3d) | 400 ~ 418 | 2 | 3d | doublet_d |
| **Ce** | Cerium (铈·含4d与3d) | 102 ~ 128 | 8 | 3d, 4d | doublet_d, doublet_d_ce, singlet |
| **Cl** | Chlorine (氯·2p双峰全功能组) | 194 ~ 212 | 5 | 2p | doublet_p_p |
| **Co** | Cobalt (钴·CoFe-PBA解耦双价态标准组) | 770 ~ 812 | 4 | 2p | doublet_p_p, satellite_p |
| **Cr** | Chromium (铬·2p) | 570 ~ 592 | 3 | 2p | doublet_p_fe |
| **Cs** | Caesium (铯·3d) | 718 ~ 745 | 1 | 3d | doublet_d_cs_rev |
| **Cu** | Copper (铜·2p) | 928 ~ 968 | 4 | 2p | doublet_p_fe, satellite_p_fe, singlet |
| **Dy** | Dysprosium (镝·4d) | 145 ~ 170 | 1 | 4d | doublet_d |
| **Er** | Erbium (铒·4d) | 158 ~ 182 | 1 | 4d | doublet_d |
| **Eu** | Europium (铕·3d) | 1115 ~ 1175 | 2 | 3d | doublet_d |
| **F** | Fluorine (氟·1s全功能体系) | 680 ~ 696 | 5 | 1s | singlet |
| **Fe** | Iron (铁·2p) | 706 ~ 736 | 7 | 2p | doublet_p_fe, fe3_mult, satellite_p_fe, satellite_single |
| **Ga** | Gallium (镓·2p) | 1110 ~ 1150 | 2 | 2p | doublet_p_fe |
| **Gd** | Gadolinium (钆) | 1180 ~ 1232 | 3 | 3d, 4d | doublet_d |
| **Ge** | Germanium (锗·2p) | 1210 ~ 1255 | 2 | 2p | doublet_p_fe |
| **Hf** | Hafnium (铪·4f) | 12 ~ 24 | 2 | 4f | doublet_f |
| **Hg** | Mercury (汞·4f) | 96 ~ 112 | 2 | 4f | doublet_f |
| **Ho** | Holmium (钬·4d) | 150 ~ 175 | 1 | 4d | doublet_d |
| **I** | Iodine (碘·3d) | 614 ~ 636 | 2 | 3d | doublet_d |
| **In** | Indium (铟) | 440 ~ 456 | 3 | 3d | doublet_d |
| **Ir** | Iridium (铱·4f) | 58 ~ 72 | 2 | 4f | doublet_f |
| **K** | Potassium (钾·2p) | 290 ~ 302 | 1 | 2p | doublet_p_p |
| **La** | Lanthanum (镧·3d) | 830 ~ 865 | 2 | 3d | doublet_d |
| **Li** | Lithium (锂·1s) | 50 ~ 62 | 3 | 1s | singlet |
| **Lu** | Lutetium (镥) | 190 ~ 215 | 3 | 4d | doublet_d |
| **Mg** | Magnesium (镁·2p) | 45 ~ 56 | 2 | 2p | doublet_p_p |
| **Mn** | Manganese (锰) | 636 ~ 660 | 10 | 2p | doublet_p_fe, fe3_mult, satellite_p_fe, singlet |
| **Mo** | Molybdenum (钼) | 225 ~ 240 | 3 | 3d | doublet_d |
| **N** | Nitrogen (氮·全官能团规范体系) | 392 ~ 410 | 9 | 1s | singlet |
| **Na** | Sodium (钠·1s) | 1066 ~ 1076 | 2 | 1s | singlet |
| **Nb** | Niobium (铌) | 198 ~ 214 | 4 | 3d | doublet_d |
| **Nd** | Neodymium (钕·3d) | 970 ~ 1012 | 2 | 3d | doublet_d |
| **Ni** | Nickel (镍) | 848 ~ 886 | 6 | 2p | doublet_p_fe, satellite_p_fe, singlet |
| **O** | Oxygen (氧·Morgan标准细分体系) | 525 ~ 542 | 9 | 1s | singlet |
| **Os** | Osmium (锇·4f) | 48 ~ 62 | 2 | 4f | doublet_f |
| **P** | Phosphorus (磷·2p全功能双峰组) | 127 ~ 140 | 7 | 2p, 2s | doublet_p_p, singlet |
| **Pb** | Lead (铅·4f) | 134 ~ 148 | 2 | 4f | doublet_f |
| **Pd** | Palladium (钯·3d) | 330 ~ 346 | 2 | 3d | doublet_d |
| **Pr** | Praseodymium (镨·3d) | 924 ~ 962 | 2 | 3d | doublet_d |
| **Pt** | Platinum (铂·4f) | 68 ~ 82 | 3 | 4f | doublet_f |
| **Rb** | Rubidium (铷·3d) | 104 ~ 116 | 1 | 3d | doublet_d |
| **Re** | Rhenium (铼·4f) | 38 ~ 52 | 3 | 4f | doublet_f |
| **Rh** | Rhodium (铑·3d) | 302 ~ 318 | 2 | 3d | doublet_d |
| **Ru** | Ruthenium (钌·3d) | 278 ~ 290 | 2 | 3d | doublet_d |
| **S** | Sulfur (硫·2p全功能双峰组) | 158 ~ 174 | 7 | 2p | doublet_p_p |
| **Sb** | Antimony (锑) | 525 ~ 545 | 4 | 3d, 4d | doublet_d |
| **Sc** | Scandium (钪) | 395 ~ 412 | 3 | 2p | doublet_p_p |
| **Se** | Selenium (硒·3d) | 50 ~ 62 | 3 | 3d | doublet_d |
| **Si** | Silicon (硅) | 97 ~ 107 | 5 | 2p, 2s | doublet_p_p, singlet |
| **Sm** | Samarium (钐·3d) | 1070 ~ 1120 | 2 | 3d | doublet_d |
| **Sn** | Tin (锡·3d) | 480 ~ 502 | 3 | 3d | doublet_d |
| **Sr** | Strontium (锶·3d) | 128 ~ 142 | 2 | 3d | doublet_d |
| **Ta** | Tantalum (钽·4f) | 20 ~ 34 | 2 | 4f | doublet_f |
| **Tb** | Terbium (铽·4d) | 140 ~ 165 | 1 | 4d | doublet_d |
| **Te** | Tellurium (碲·3d) | 568 ~ 592 | 2 | 3d | doublet_d |
| **Th** | Thorium (钍·4f) | 82 ~ 98 | 2 | — | doublet_f |
| **Ti** | Titanium (钛·2p) | 450 ~ 468 | 3 | 2p | doublet_p_fe |
| **Tl** | Thallium (铊·4f) | 114 ~ 130 | 2 | 4f | doublet_f |
| **Tm** | Thulium (铥·4d) | 165 ~ 190 | 1 | 4d | doublet_d |
| **U** | Uranium (铀·4f) | 370 ~ 405 | 2 | 4f | doublet_f |
| **V** | Vanadium (钒) | 511 ~ 528 | 6 | 2p | doublet_p, satellite_p, singlet |
| **W** | Tungsten (钨·4f) | 30 ~ 42 | 3 | 4f | doublet_f |
| **Y** | Yttrium (钇) | 153 ~ 164 | 3 | 3d | doublet_d |
| **Yb** | Ytterbium (镱·4d) | 175 ~ 205 | 2 | 4d | doublet_d |
| **Zn** | Zinc (锌·2p) | 1016 ~ 1048 | 2 | 2p | doublet_p_fe |
| **Zr** | Zirconium (锆·3d) | 176 ~ 188 | 2 | 3d | doublet_d |

## 3. 元素明细

### Ag — Silver (银·3d)

默认分析区间 **364 ~ 378 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ag.py - Ag (银) 专属物理规范 (Ag 3d 裂分距 6.00 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ag0_metal` | Ag0 金属态 (~368.2 eV) | `doublet_d` | 3d | 368.25 (367.8~368.8) | 0.85 (0.5~1.6) | split=6 (5.95~6.05) |
| `Ag1_oxide` | Ag+ (Ag2O 氧化态) | `doublet_d` | 3d | 367.6 (367~368) | 1.25 (0.7~2) | split=6 (5.95~6.05) |

### Al — Aluminum (铝·2p)

默认分析区间 **68 ~ 80 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/al.py - Al (铝) 专属物理规范
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Al3+_oxide` | Al3+ (Al2O3 / 氧化态) | `doublet_p_p` | 2p | 74.4 (73.8~75.3) | 1.4 (0.9~2.2) | split=0.41 (0.38~0.44); branching_ratio=0.5 |
| `Al0_metal` | Al0 金属箔材 | `doublet_p_p` | 2p | 72.8 (72.2~73.3) | 0.85 (0.5~1.6) | split=0.41 (0.38~0.44); branching_ratio=0.5 |

### Ar — Argon (氩·2p)

默认分析区间 **236 ~ 248 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ar.py - Ar (氩) 专属物理规范 (Ar 2p 离子刻蚀注入态模型)
能区窗口: 236.0 ~ 248.0 eV
物理特性:
- 轨道类型: p 轨道自旋-轨道双峰 (Ar 2p3/2 与 Ar 2p1/2)
- 简并度面积比 (Branching Ratio): 2p1/2 : 2p3/2 恒等于 1 : 2 (Area_ratio = 0.5000)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 2.14 eV (±0.04 eV)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ar_implanted` | Ar 注入态 (刻蚀残留/嵌入) | `doublet_p_p` | 2p | 242 (241.2~242.8) | 1.35 (0.8~2.2) | split=2.14 (2.1~2.2); branching_ratio=0.5 |
| `Ar_trapped` | Ar 捕集/吸附态 | `doublet_p_p` | 2p | 243 (242.4~243.8) | 1.45 (0.8~2.4) | split=2.14 (2.1~2.2); branching_ratio=0.5 |

### As — Arsenic (砷·3d)

默认分析区间 **38 ~ 49 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/as_elem.py - As (砷) 专属物理规范 (As 3d 双峰模型, 裂分距 0.70 eV)
能区窗口: 38.0 ~ 49.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `As3_arsenide` | As3- (GaAs / 砷化物) | `doublet_d` | 3d | 41.2 (40.5~42) | 1.15 (0.6~2) | split=0.7 (0.66~0.74) |
| `As3+_oxide` | As3+ (As2O3 氧化态) | `doublet_d` | 3d | 44.3 (43.5~45.2) | 1.35 (0.8~2.2) | split=0.7 (0.66~0.74) |

### Au — Gold (金·4f)

默认分析区间 **80 ~ 95 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/au.py - Au (金) 专属物理规范 (Au 4f 高精度 f 轨道模型)
能区窗口: 80.0 ~ 95.0 eV
物理特性:
- 轨道类型: f 轨道自旋-轨道双峰 (Au 4f7/2 与 Au 4f5/2)
- 简并度面积比 (Branching Ratio): 4f5/2 : 4f7/2 恒等于 3 : 4 (Area_ratio = 0.7500)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 3.67 eV (±0.03 eV)
- 物理标样参考: Au0 4f7/2 恒定对齐于 84.00 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Au0_metal` | Au0 金属单质 (84.00 eV 基准) | `doublet_f` | 4f | 84 (83.6~84.4) | 0.85 (0.5~1.5) | split=3.67 (3.64~3.7); branching_ratio=0.75 |
| `Au1_state` | Au+ (一价氧化/络合态) | `doublet_f` | 4f | 85.3 (84.8~86) | 1.2 (0.8~2) | split=3.67 (3.64~3.7); branching_ratio=0.75 |
| `Au3_state` | Au3+ (Au2O3 / 高氧化态) | `doublet_f` | 4f | 86.6 (86~87.5) | 1.35 (0.8~2.2) | split=3.67 (3.64~3.7); branching_ratio=0.75 |

### B — Boron (硼)

默认分析区间 **185 ~ 196 eV**；物种 5 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/b.py - B (硼) 专属物理规范与 1s 单峰原子级组件
物理规律: B 1s 属于 s 轨道无自旋裂分的单峰体系 (singlet)，涵盖金属硼化物、B-C、B-N、B-O-C 及高价氧化硼/硼酸盐
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `B_oxide` | B2O3 / 硼酸盐 (1s单峰) | `singlet` | 1s | 193 (192.2~194.2) | 1.35 (0.7~2.2) | — |
| `B_BOC` | B-O-C / 亚氧化态 (1s单峰) | `singlet` | 1s | 191.8 (191~192.6) | 1.3 (0.7~2.2) | — |
| `B_BN` | B-N 氮化硼 (1s单峰) | `singlet` | 1s | 190.6 (190~191.2) | 1.2 (0.6~2) | — |
| `B_BC` | B-C 碳化/掺杂 (1s单峰) | `singlet` | 1s | 189.4 (188.8~190.2) | 1.25 (0.6~2) | — |
| `B0_metal` | B0/M-B 金属硼化物 (1s单峰) | `singlet` | 1s | 187.8 (186.8~188.6) | 1.1 (0.5~1.8) | — |

### Ba — Barium (钡·3d)

默认分析区间 **772 ~ 802 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ba.py - Ba (钡) 专属物理规范 (Ba 3d 裂分距 15.30 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ba2+_main` | Ba2+ (BaTiO3 / 晶格态) | `doublet_d` | 3d | 779.8 (778.8~780.8) | 1.5 (0.9~2.5) | split=15.3 (15.15~15.45) |
| `Ba0_metal` | Ba0 金属态 | `doublet_d` | 3d | 777.6 (776.8~778.5) | 1.2 (0.7~1.9) | split=15.3 (15.15~15.45) |

### Be — Beryllium (铍·1s)

默认分析区间 **108 ~ 120 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/be.py - Be (铍) 专属物理规范 (Be 1s 单峰模型)
能区窗口: 108.0 ~ 120.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Be2+_oxide` | Be2+ (BeO 氧化态) | `singlet` | 1s | 114.2 (113.2~115.2) | 1.45 (0.8~2.4) | — |
| `Be0_metal` | Be0 金属态 | `singlet` | 1s | 111.8 (111~112.6) | 1.1 (0.6~1.8) | — |

### Bi — Bismuth (铋·4f)

默认分析区间 **153 ~ 170 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/bi.py - Bi (铋) 专属物理规范 (Bi 4f 高精度 f 轨道模型)
能区窗口: 153.0 ~ 170.0 eV
物理特性:
- 轨道类型: f 轨道自旋-轨道双峰 (Bi 4f7/2 与 Bi 4f5/2)
- 简并度面积比 (Branching Ratio): 4f5/2 : 4f7/2 恒等于 3 : 4 (Area_ratio = 0.7500)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 5.31 eV (±0.05 eV)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Bi3+_main` | Bi3+ (Bi2O3 / 晶格三价) | `doublet_f` | 4f | 159.2 (158.5~160.2) | 1.4 (0.8~2.2) | split=5.31 (5.25~5.38); branching_ratio=0.75 |
| `Bi_suboxide` | Bi(3-x)+ (亚氧化物/表面态) | `doublet_f` | 4f | 158.1 (157.5~158.7) | 1.45 (0.8~2.2) | split=5.31 (5.25~5.38); branching_ratio=0.75 |
| `Bi0_metal` | Bi0 金属态 (4f双峰) | `doublet_f` | 4f | 157 (156.4~157.6) | 1.15 (0.7~1.8) | split=5.31 (5.25~5.38); branching_ratio=0.75 |

### Br — Bromine (溴·3d)

默认分析区间 **64 ~ 75 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/br.py - Br (溴) 专属物理规范 (Br 3d 双峰模型)
能区窗口: 64.0 ~ 75.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Br_inorganic` | Br- (无机溴化物/骨架) | `doublet_d` | 3d | 68.6 (68~69.4) | 1.25 (0.7~2.2) | split=1.05 (1~1.1) |
| `Br_organic` | C-Br (有机溴) | `doublet_d` | 3d | 70.4 (69.8~71.2) | 1.3 (0.8~2.2) | split=1.05 (1~1.1) |

### C — Carbon (碳·全官能团规范体系)

默认分析区间 **280 ~ 295 eV**；物种 11 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/c.py - C (碳) 专属物理规范与 1s 全功能原子级组件 (兼容版)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `C_carbide` | M-C | `singlet` | 1s | 282.5 (281.2~283.4) | 1.25 (0.6~2.2) | — |
| `C_sp2` | sp2 C=C | `singlet` | 1s | 284.5 (284.1~284.65) | 1.05 (0.6~2) | — |
| `C_sp3` | sp3 C-C | `singlet` | 1s | 284.8 (284.7~285.1) | 1.2 (0.7~2.2) | — |
| `C_sp` | sp C≡C | `singlet` | 1s | 285.6 (285.2~286) | 1.15 (0.7~2.2) | — |
| `C_cyano` | C≡N | `singlet` | 1s | 286 (285.6~286.4) | 1.25 (0.7~2.2) | — |
| `C_O` | C-O | `singlet` | 1s | 286.3 (285.8~286.9) | 1.35 (0.8~2.5) | — |
| `C_doub_O` | C=O | `singlet` | 1s | 287.8 (287.2~288.4) | 1.35 (0.8~2.5) | — |
| `O_C_O` | O-C=O | `singlet` | 1s | 289.1 (288.6~289.7) | 1.4 (0.8~2.5) | — |
| `C_CO3` | CO3 2- / -CF2- | `singlet` | 1s | 290.4 (289.8~291.2) | 1.45 (0.8~2.5) | — |
| `C_sat_pi` | pi-pi* Sat. | `satellite_single` | 1s | 291.6 (290.8~292.8) | 2.2 (1.2~3.8) | sat_ratio_max=0.12; parent_key=C_sp2 |
| `C_CF3` | -CF3 | `singlet` | 1s | 293 (292.2~293.8) | 1.45 (0.8~2.5) | — |

### Ca — Calcium (钙·2p)

默认分析区间 **340 ~ 358 eV**；物种 4 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ca.py - Ca (钙) 专属物理规范 (Ca 2p 经典自旋-轨道双峰模型)
能区窗口: 340.0 ~ 358.0 eV
物理特性:
- 轨道类型: p 轨道自旋-轨道双峰 (Ca 2p3/2 与 Ca 2p1/2)
- 简并度面积比 (Branching Ratio): 2p1/2 : 2p3/2 恒等于 1 : 2 (Area_ratio = 0.5000)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 3.55 eV (±0.05 eV)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ca_CO3` | CaCO3 / 晶格钙 (~347.1 eV) | `doublet_p_p` | 2p | 347.1 (346.5~347.7) | 1.35 (0.8~2.4) | split=3.55 (3.5~3.6); branching_ratio=0.5 |
| `Ca_oxide` | CaO / Ca(OH)2 (~346.3 eV) | `doublet_p_p` | 2p | 346.3 (345.5~346.8) | 1.4 (0.8~2.4) | split=3.55 (3.5~3.6); branching_ratio=0.5 |
| `Ca_halide` | CaF2 / 硫酸钙 (~348.2 eV) | `doublet_p_p` | 2p | 348.2 (347.6~349.2) | 1.45 (0.9~2.5) | split=3.55 (3.5~3.6); branching_ratio=0.5 |
| `Ca0_metal` | Ca0 金属态 (~343.8 eV) | `doublet_p_p` | 2p | 343.8 (343~344.8) | 1.1 (0.7~1.8) | split=3.55 (3.5~3.6); branching_ratio=0.5 |

### Cd — Cadmium (镉·3d)

默认分析区间 **400 ~ 418 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/cd.py - Cd (镉) 专属物理规范 (Cd 3d 双峰模型, 裂分距 6.74 eV)
能区窗口: 400.0 ~ 418.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Cd2+_main` | Cd2+ (CdS / CdO 晶格态) | `doublet_d` | 3d | 405.2 (404.2~406.2) | 1.25 (0.7~2.2) | split=6.74 (6.65~6.85) |
| `Cd0_metal` | Cd0 金属态 | `doublet_d` | 3d | 404.4 (403.5~405) | 1.05 (0.6~1.8) | split=6.74 (6.65~6.85) |

### Ce — Cerium (铈·含4d与3d)

默认分析区间 **102 ~ 128 eV**；物种 8 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ce.py - Ce (铈) 专属物理规范 (包含 Ce 4d 纯净抗干扰体系与 Ce 3d 经典体系)

规范说明:
1. Ce 4d 能区 (102.0 ~ 128.0 eV):
   - 极其适用于含 Co (如 CoFe 普鲁士蓝 PBA)、Ni 等严重覆盖 Ce 3d 俄歇区间的复杂体系；
   - 4d 自旋-轨道裂分能: ~3.15 eV (面积比 4d3/2 : 4d5/2 锁定为 2:3)；
   - Ce3+ 4d 双峰: 4d5/2 位于 ~108.5 eV；
   - Ce4+ 4d 双峰: 4d5/2 位于 ~110.8 eV；
   - Ce4+ 特征指纹伴峰: 位于 ~122.2 eV (单电子电荷转移关联态，Ce4+ 判据)。

2. Ce 3d 能区 (875.0 ~ 928.0 eV):
   - 经典的 5 对自旋双峰 Burroughs 关联模型。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ce3+_4d` | Ce3+ 4d 双峰 (~108.5 eV) | `doublet_d` | 4d | 108.5 (107.5~109.5) | 2.2 (1.2~3.5) | split=3.15 (3~3.35); branching_ratio=0.6667; ck_broadening=1.1 |
| `Ce4+_4d` | Ce4+ 4d 双峰 (~110.8 eV) | `doublet_d` | 4d | 110.8 (109.8~111.8) | 2.3 (1.2~3.5) | split=3.15 (3~3.35); branching_ratio=0.6667; ck_broadening=1.1 |
| `Ce4+_4d_sat` | Ce4+ 4d 指纹伴峰 (~122.2 eV) | `singlet` | 4d | 122.2 (120.8~123.5) | 2.8 (1.5~4.5) | parent_key=Ce4+_4d |
| `Ce3+_3d_v0_u0` | Ce3+ 3d v0/u0 双峰 (~880.6 eV) | `doublet_d_ce` | 3d | 880.6 (879.6~881.5) | 2.1 (1.2~3.2) | split=18.5 (18.2~18.8); branching_ratio=0.7; ck_broadening=1.05; suffix_v= (v0, 3d5/2); suffix_u= (u0, 3d3/2) |
| `Ce4+_3d_v_u` | Ce4+ 3d v/u 主态双峰 (~882.5 eV) | `doublet_d_ce` | 3d | 882.5 (881.5~883.5) | 2.1 (1.2~3) | split=18.5 (18.2~18.8); branching_ratio=0.75; ck_broadening=1.05; suffix_v= (v, 3d5/2); suffix_u= (u, 3d3/2) |
| `Ce3+_3d_vprime_uprime` | Ce3+ 3d v'/u' 激发态 (~885.5 eV) | `doublet_d_ce` | 3d | 885.5 (884.5~886.5) | 2.3 (1.2~3.2) | split=18.5 (18.2~18.8); branching_ratio=0.7; ck_broadening=1.05; suffix_v= (v', 3d5/2); suffix_u= (u', 3d3/2) |
| `Ce4+_3d_vmult_umult` | Ce4+ 3d v''/u'' 杂化态 (~888.8 eV) | `doublet_d_ce` | 3d | 888.8 (887.8~889.8) | 2.3 (1.2~3.2) | split=18.6 (18.3~18.9); branching_ratio=0.75; ck_broadening=1.05; suffix_v= (v'', 3d5/2); suffix_u= (u'', 3d3/2) |
| `Ce4+_3d_vfp_ufp` | Ce4+ 3d v'''/u''' 指纹态 (~916.6 eV) | `doublet_d_ce` | 3d | 898.2 (897.2~899.2) | 2.2 (1.2~3.2) | split=18.4 (18.1~18.7); branching_ratio=0.8; ck_broadening=1.05; suffix_v= (v''', 3d5/2); suffix_u= (u''', 3d3/2) |

### Cl — Chlorine (氯·2p双峰全功能组)

默认分析区间 **194 ~ 212 eV**；物种 5 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/cl.py - Cl (氯) 专属物理规范与 2p 自旋双峰全套组件
物理规律:
1. Cl 2p 自旋-轨道裂分能 (Spin-Orbit Splitting) 严格锁定为 1.60 eV (±0.02 eV)；
2. 2p1/2 与 2p3/2 简并度面积比理论锁定为 1 : 2 (branching_ratio = 0.50)；
3. 覆盖体系: 金属离子氯化物(Cl-)、配位氯/硫卤固态电解质(M-Cl/Li6PS5Cl)、有机共价氯(C-Cl)、
   亚氯酸/氯酸盐中间氧化态(ClO2-/ClO3-) 以及高氯酸根(ClO4-)。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Cl_inorganic` | Cl- 典型无机氯化物 (2p双峰) | `doublet_p_p` | 2p | 198.3 (197.5~199) | 1.25 (0.7~2.2) | split=1.6 (1.55~1.65); branching_ratio=0.5 |
| `Cl_coord` | M-Cl 配位氯/固态电解质 (2p双峰) | `doublet_p_p` | 2p | 199.3 (198.8~200) | 1.25 (0.7~2.2) | split=1.6 (1.55~1.65); branching_ratio=0.5 |
| `Cl_organic` | C-Cl 有机共价氯 (2p双峰) | `doublet_p_p` | 2p | 200.6 (200~201.8) | 1.3 (0.7~2.4) | split=1.6 (1.55~1.65); branching_ratio=0.5 |
| `Cl_chlorate` | ClO2- / ClO3- 氯酸盐 (2p双峰) | `doublet_p_p` | 2p | 205.8 (204.8~206.8) | 1.35 (0.7~2.5) | split=1.6 (1.55~1.65); branching_ratio=0.5 |
| `Cl_perchlorate` | ClO4- 高氯酸盐 (2p双峰) | `doublet_p_p` | 2p | 208.2 (207.2~209.5) | 1.4 (0.8~2.5) | split=1.6 (1.55~1.65); branching_ratio=0.5 |

### Co — Cobalt (钴·CoFe-PBA解耦双价态标准组)

默认分析区间 **770 ~ 812 eV**；物种 4 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/co.py - Co (钴·2p) PBA普鲁士蓝类似物规范 (左右解耦与主峰动态分支版)
物理设计规则:
1. 主峰 (Co 3+, Co 2+) 采用 doublet_p_p 5参数算子:
   - 允许自旋面积分支比在 [0.45, 0.58] 动态区间内微调，彻底包容 Coster-Kronig 寿命展宽与仪器透射差异；
   - 裂分能覆盖 15.40-15.95 eV，对准 797.6 eV 实验尖顶。
2. 卫星峰 (Co 2+ Sat. 1, Co 2+ Sat. 2) 采用 satellite_p 5参数算子:
   - 左右两翼高度完全独立解耦优化，不设固定比例，左翼可平缓贴底、右翼可自由吸收；
   - 唯一硬性物理红线: 无论左侧还是右侧，卫星峰高度均严格受限于对应主峰 (sat_ratio_max <= 0.45 / 0.35)。
3. 纯净 ASCII 命名，杜绝字符集方块缺字与 GUI 控件代码溢出。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Co3+_main` | Co 3+ | `doublet_p_p` | 2p | 781.3 (780.6~781.8) | 2 (1.4~2.5) | split=15.35 (15~15.6); branching_ratio=0.5; branching_ratio_bounds=0.45/0.58; ck_broadening=1.15 |
| `Co2+_main` | Co 2+ | `doublet_p_p` | 2p | 782.1 (781.5~782.9) | 2 (1.4~2.6) | split=15.7 (15.4~15.95); branching_ratio=0.54; branching_ratio_bounds=0.45/0.58; ck_broadening=1.18 |
| `Co2+_sat1` | Co 2+ Sat. 1 | `satellite_p` | 2p | 785.1 (784~786.5) | 2.6 (1.2~4.5) | split=15.65 (15.2~16); ck_broadening=1.15; sat_ratio_max=0.45; parent_key=Co2+_main |
| `Co2+_sat2` | Co 2+ Sat. 2 | `satellite_p` | 2p | 788.2 (787~789.8) | 2.8 (1.4~4.5) | split=15.65 (15.2~16); ck_broadening=1.15; sat_ratio_max=0.35; parent_key=Co2+_main |

### Cr — Chromium (铬·2p)

默认分析区间 **570 ~ 592 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/cr.py - Cr (铬) 专属物理规范 (Cr 2p 裂分距 9.30 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Cr3+_main` | Cr3+ (Cr2O3 晶格态) | `doublet_p_fe` | 2p | 576.8 (576~577.8) | 2.1 (1.2~3) | split=9.3 (9.15~9.45); branching_ratio=0.5; ck_broadening=1.25 |
| `Cr6+_main` | Cr6+ (高氧化态) | `doublet_p_fe` | 2p | 579.5 (578.8~580.5) | 1.7 (1~2.5) | split=9.3 (9.15~9.45); branching_ratio=0.5; ck_broadening=1.2 |
| `Cr0_metal` | Cr0 金属态 | `doublet_p_fe` | 2p | 574.2 (573.5~575) | 1.2 (0.8~2) | split=9.3 (9.15~9.45); branching_ratio=0.5; ck_broadening=1.2 |

### Cs — Caesium (铯·3d)

默认分析区间 **718 ~ 745 eV**；物种 1 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/cs.py - Cs (铯) 专属物理规范 (以 738.4 eV 孤立纯净 3d3/2 峰为基准逆向锁定)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Cs+_main` | Cs+ (3d双峰: 3d5/2 + 3d3/2) | `doublet_d_cs_rev` | 3d | 738.4 (737.5~739.5) | 1.9 (1~2.8) | split=13.98 (13.8~14.2); branching_ratio=0.6667; ck_broadening=1.15 |

### Cu — Copper (铜·2p)

默认分析区间 **928 ~ 968 eV**；物种 4 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/cu.py - Cu (铜) 专属物理规范 (Cu 2p 经典主峰与强烈卫星峰模型)
能区窗口: 928.0 ~ 968.0 eV
物理特性:
- 轨道类型: p 轨道自旋-轨道双峰 (Cu 2p3/2 与 Cu 2p1/2)
- 简并度面积比 (Branching Ratio): 2p1/2 : 2p3/2 恒等于 1 : 2 (Area_ratio = 0.5000)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 19.85 eV (±0.10 eV)
- 标志特征: Cu2+ 伴随 940~945 eV 强烈特征震激卫星峰 (Shake-up Satellite)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Cu2+_main` | Cu2+ 主峰 (2p双峰, ~933.8 eV) | `doublet_p_fe` | 2p | 933.8 (933~934.8) | 2.2 (1.4~3.4) | split=19.85 (19.75~19.95); branching_ratio=0.5; ck_broadening=1.25 |
| `Cu1_0_main` | Cu+ / Cu0 (2p双峰, ~932.6 eV) | `doublet_p_fe` | 2p | 932.6 (932~933.2) | 1.4 (0.9~2.4) | split=19.85 (19.75~19.95); branching_ratio=0.5; ck_broadening=1.2 |
| `Cu2+_sat_doublet` | Cu2+ 特征强卫星峰 (双峰推荐) | `satellite_p_fe` | 2p | 942.5 (940.5~944.5) | 3.8 (2.5~6) | split=19.85 (19.75~19.95); branching_ratio=0.5; ck_broadening=1.25; parent_key=Cu2+_main |
| `Cu2+_sat_single` | Cu2+ 特征卫星峰 (单峰) | `singlet` | 2p | 942.5 (940.5~944.5) | 3.8 (2.5~6) | parent_key=Cu2+_main |

### Dy — Dysprosium (镝·4d)

默认分析区间 **145 ~ 170 eV**；物种 1 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/dy.py - Dy (镝) 专属物理规范 (Dy 4d 模型)
能区窗口: 145.0 ~ 170.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Dy3+_main` | Dy3+ (Dy2O3 / 晶格态) | `doublet_d` | 4d | 153.5 (152~155) | 3.4 (1.8~5.2) | split=4.8 (4.4~5.2) |

### Er — Erbium (铒·4d)

默认分析区间 **158 ~ 182 eV**；物种 1 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/er.py - Er (铒) 专属物理规范 (Er 4d 模型)
能区窗口: 158.0 ~ 182.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Er3+_main` | Er3+ (Er2O3 / 上转换态) | `doublet_d` | 4d | 168.5 (167.2~169.8) | 3.2 (1.6~5) | split=5.2 (4.8~5.6) |

### Eu — Europium (铕·3d)

默认分析区间 **1115 ~ 1175 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/eu.py - Eu (铕) 专属物理规范 (Eu 3d 双峰模型, 裂分距 30.00 eV)
能区窗口: 1115.0 ~ 1175.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Eu3+_main` | Eu3+ (Eu2O3 / 晶格三价) | `doublet_d` | 3d | 1135 (1133.8~1136.2) | 2.6 (1.4~4) | split=30 (29.8~30.2) |
| `Eu2+_main` | Eu2+ (发光/二价态) | `doublet_d` | 3d | 1125.5 (1124~1127) | 2.5 (1.4~3.8) | split=30 (29.8~30.2) |

### F — Fluorine (氟·1s全功能体系)

默认分析区间 **680 ~ 696 eV**；物种 5 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/f.py - F (氟) 专属物理规范与 1s 全能级原子级组件
物理规律:
1. F 1s 属于 s 轨道无自旋裂分的纯单峰 (singlet) 体系；
2. 结合能受氟原子局部电荷转移主导: 离子性越强结核能越低 (LiF ~684.8 eV)，共价及高氟代聚合物结合能逐渐向高能移动；
3. 覆盖体系: 无机金属氟化物(LiF/MF)、半离子性氟(Semi-ionic C-F)、氟磷酸盐(LixPOyFz)、聚偏氟乙烯(PVDF/PTFE) 以及 TFSI-/PF6- 阴离子盐。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `F_metal` | LiF / M-F (金属离子氟化物) | `singlet` | 1s | 684.8 (684~685.6) | 1.35 (0.8~2.2) | — |
| `F_semi_ionic` | Semi-ionic C-F (半离子态氟) | `singlet` | 1s | 686.4 (685.8~687) | 1.4 (0.8~2.4) | — |
| `F_phosphate` | LixPOyFz / P-F (氟磷酸化合物) | `singlet` | 1s | 687.2 (686.7~687.8) | 1.4 (0.8~2.4) | — |
| `F_organic` | C-F / PVDF (有机共价氟) | `singlet` | 1s | 688.2 (687.6~688.9) | 1.45 (0.8~2.5) | — |
| `F_salt` | TFSI- / PF6- / -CF3 (强吸电子盐) | `singlet` | 1s | 689.4 (688.8~690.5) | 1.5 (0.8~2.5) | — |

### Fe — Iron (铁·2p)

默认分析区间 **706 ~ 736 eV**；物种 7 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/fe.py - Fe (铁·2p) 专属物理规范 (带母子峰耦合映射与多重态完整版)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Fe2+_main` | Fe2+ 主峰 (2p双峰) | `doublet_p_fe` | 2p | 709.3 (708.5~710.2) | 1.85 (1~2.8) | split=13.2 (13.1~13.3); branching_ratio=0.55; ck_broadening=1.25 |
| `Fe3+_main` | Fe3+ 主峰 (2p双峰) | `doublet_p_fe` | 2p | 711 (710.3~711.8) | 2.3 (1~3.2) | split=13.55 (13.48~13.65); branching_ratio=0.55; ck_broadening=1.25 |
| `Fe2+_sat_single` | Fe2+ 卫星峰 (单峰) | `satellite_single` | 2p | 715.5 (714.5~716.8) | 3.2 (1.8~4.5) | sat_ratio_max=0.4; parent_key=Fe2+_main |
| `Fe3+_sat_single` | Fe3+ 卫星峰 (单峰) | `satellite_single` | 2p | 719 (717.8~720.5) | 3.2 (1.8~4.2) | sat_ratio_max=0.45; parent_key=Fe3+_main |
| `Fe2+_sat_doublet` | Fe2+ 卫星峰 (双峰) | `satellite_p_fe` | 2p | 715.5 (714.5~716.8) | 3.2 (1.8~4.5) | split=13.2 (13.1~13.3); branching_ratio=0.5; ck_broadening=1.25; sat_ratio_max=0.4; parent_key=Fe2+_main |
| `Fe3+_sat_doublet` | Fe3+ 卫星峰 (双峰) | `satellite_p_fe` | 2p | 719 (717.8~720.5) | 3.2 (1.8~4.2) | split=13.55 (13.48~13.65); branching_ratio=0.5; ck_broadening=1.25; sat_ratio_max=0.45; parent_key=Fe3+_main |
| `Fe3+_mult` | Fe3+ 713eV多重态伴峰 (8峰推荐) | `fe3_mult` | 2p | 711 (710.3~711.8) | 2.3 (1~3.2) | mult_shift=1.8 (1.4~2.2); mult_ratio=0.35 (0.1~0.5); split=13.55 (13.48~13.65); branching_ratio=0.55; ck_broadening=1.25; suffix_mult_v= (713eV mult); suffix_mult_u= (727eV mult) |

### Ga — Gallium (镓·2p)

默认分析区间 **1110 ~ 1150 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ga.py - Ga (镓) 专属物理规范 (Ga 2p 高截面双峰模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ga3+_oxide` | Ga3+ (Ga2O3 / 氧化态) | `doublet_p_fe` | 2p | 1117.8 (1117~1118.8) | 1.55 (0.9~2.5) | split=26.84 (26.7~27); branching_ratio=0.5; ck_broadening=1.25 |
| `Ga0_metal` | Ga0 金属态 | `doublet_p_fe` | 2p | 1116.5 (1115.8~1117.2) | 1.2 (0.7~2) | split=26.84 (26.7~27); branching_ratio=0.5; ck_broadening=1.2 |

### Gd — Gadolinium (钆)

默认分析区间 **1180 ~ 1232 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/gd.py - Gd (钆) 专属物理规范与 3d/4d 原子级组件
物理规律:
1. Gd 3d 强自旋裂分能 ΔBE ≈ 32.30 eV，3d5/2 (~1187.5 eV) 与 3d3/2 (~1219.8 eV) 严格遵守 3:2 (0.6667) 简并度面积比。
2. 包含 ~+4.8 eV 的电荷转移 (Shake-up) 卫星双峰。
3. 包含 Gd 4d (~142.5 eV 与 ~147.8 eV, ΔBE ≈ 5.3 eV) 多重态能量轨道。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Gd3+_3d_main` | Gd3+ 3d主峰 (3d5/2 + 3d3/2) | `doublet_d` | 3d | 1187.5 (1185~1190) | 2.5 (1.2~4.5) | split=32.3 (32~32.6) |
| `Gd3+_3d_sat` | Gd3+ 3d卫星峰 (Shake-up双峰) | `doublet_d` | 3d | 1192.3 (1190~1195) | 3.2 (1.5~6) | split=32.3 (32~32.6) |
| `Gd3+_4d_main` | Gd 4d (4d5/2 + 4d3/2 / 多重态) | `doublet_d` | 4d | 142.5 (140~145) | 3 (1.5~6) | split=5.3 (4.8~5.8) |

### Ge — Germanium (锗·2p)

默认分析区间 **1210 ~ 1255 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ge.py - Ge (锗) 专属物理规范 (Ge 2p 双峰高灵敏度模型)
能区窗口: 1210.0 ~ 1255.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ge4+_main` | Ge4+ (LGPS骨架/GeO2) | `doublet_p_fe` | 2p | 1220.4 (1219.5~1221.5) | 1.6 (0.9~2.6) | split=31.1 (30.9~31.3); branching_ratio=0.5; ck_broadening=1.25 |
| `Ge0_metal` | Ge0 金属态 (~1217.2 eV) | `doublet_p_fe` | 2p | 1217.2 (1216.5~1218) | 1.3 (0.8~2.2) | split=31.1 (30.9~31.3); branching_ratio=0.5; ck_broadening=1.2 |

### Hf — Hafnium (铪·4f)

默认分析区间 **12 ~ 24 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/hf.py - Hf (铪) 专属物理规范 (Hf 4f 裂分距 1.66 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Hf4+_oxide` | Hf4+ (HfO2 氧化态) | `doublet_f` | 4f | 16.8 (16.2~17.6) | 1.3 (0.8~2.2) | split=1.66 (1.6~1.72); branching_ratio=0.75 |
| `Hf0_metal` | Hf0 金属态 | `doublet_f` | 4f | 14.3 (13.8~14.8) | 0.95 (0.6~1.8) | split=1.66 (1.6~1.72); branching_ratio=0.75 |

### Hg — Mercury (汞·4f)

默认分析区间 **96 ~ 112 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/hg.py - Hg (汞) 专属物理规范 (Hg 4f 裂分距 4.05 eV 模型)
能区窗口: 96.0 ~ 112.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Hg0_metal` | Hg0 金属态/吸附态 (~99.9 eV) | `doublet_f` | 4f | 99.9 (99.2~100.6) | 1.15 (0.6~1.8) | split=4.05 (4~4.1); branching_ratio=0.75 |
| `Hg2+_compound` | Hg2+ (HgCl2 / HgS 化合物) | `doublet_f` | 4f | 101.2 (100.5~102.2) | 1.35 (0.8~2.2) | split=4.05 (4~4.1); branching_ratio=0.75 |

### Ho — Holmium (钬·4d)

默认分析区间 **150 ~ 175 eV**；物种 1 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ho.py - Ho (钬) 专属物理规范 (Ho 4d 模型)
能区窗口: 150.0 ~ 175.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ho3+_main` | Ho3+ (Ho2O3 / 晶格态) | `doublet_d` | 4d | 160.8 (159.5~162.2) | 3.3 (1.6~5) | split=5 (4.6~5.4) |

### I — Iodine (碘·3d)

默认分析区间 **614 ~ 636 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/iodine.py - I (碘) 专属物理规范 (I 3d 双峰模型)
能区窗口: 614.0 ~ 636.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `I_inorganic` | I- (无机碘化物/骨架) | `doublet_d` | 3d | 619.4 (618.6~620.4) | 1.35 (0.8~2.4) | split=11.5 (11.4~11.6) |
| `I_iodate` | IO3- (高氧化态) | `doublet_d` | 3d | 624 (623.2~625) | 1.5 (0.9~2.5) | split=11.5 (11.4~11.6) |

### In — Indium (铟)

默认分析区间 **440 ~ 456 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/indium.py - In (铟) 专属物理规范与 3d 原子级组件
物理规律: In 3d 自旋裂分能 ΔBE 严格等于 7.55 eV，3d5/2 与 3d3/2 面积比严格满足 3:2 (0.6667)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `In3+_main` | In3+ 主晶格态 (3d双峰) | `doublet_d` | 3d | 444.8 (444.2~445.4) | 1.45 (0.8~2.5) | split=7.55 (7.5~7.6) |
| `In_OH` | In-OH 表面态 (3d双峰) | `doublet_d` | 3d | 445.6 (445.2~446.4) | 1.55 (0.8~2.5) | split=7.55 (7.5~7.6) |
| `In0_metal` | In0 金属态 (3d双峰) | `doublet_d` | 3d | 443.85 (443.2~444.2) | 1.25 (0.6~2) | split=7.55 (7.5~7.6) |

### Ir — Iridium (铱·4f)

默认分析区间 **58 ~ 72 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ir.py - Ir (铱) 专属物理规范 (Ir 4f 裂分距 2.95 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ir0_metal` | Ir0 金属态 (~60.9 eV) | `doublet_f` | 4f | 60.9 (60.4~61.5) | 1.1 (0.6~1.9) | split=2.95 (2.9~3); branching_ratio=0.75 |
| `Ir4+_oxide` | Ir4+ (IrO2 氧化态/OER活性态) | `doublet_f` | 4f | 62.5 (61.8~63.2) | 1.45 (0.8~2.4) | split=2.95 (2.9~3); branching_ratio=0.75 |

### K — Potassium (钾·2p)

默认分析区间 **290 ~ 302 eV**；物种 1 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/k.py - K (钾) 专属物理规范 (K 2p 紧邻 C 1s 高能端双峰模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `K_ion` | K+ (晶格钾/盐类) | `doublet_p_p` | 2p | 292.8 (292~293.8) | 1.3 (0.8~2.2) | split=2.8 (2.7~2.9); branching_ratio=0.5 |

### La — Lanthanum (镧·3d)

默认分析区间 **830 ~ 865 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/la.py - La (镧) 专属物理规范 (La 3d 主峰与强电荷转移卫星伴峰模型)
能区窗口: 830.0 ~ 865.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `La3+_main` | La3+ 晶格态 (~834.8 eV) | `doublet_d` | 3d | 834.8 (834~836) | 2.1 (1.2~3.2) | split=16.8 (16.65~16.95) |
| `La3+_sat` | La3+ 转移卫星态 (~838.5 eV) | `doublet_d` | 3d | 838.6 (837.5~839.8) | 2.4 (1.4~3.6) | split=16.8 (16.65~16.95) |

### Li — Lithium (锂·1s)

默认分析区间 **50 ~ 62 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/li.py - Li (锂) 专属物理规范
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Li_SEI` | Li2CO3 / Li2O (含氧盐) | `singlet` | 1s | 55 (54.4~55.6) | 1.4 (0.8~2.4) | — |
| `Li_fluoride` | LiF (氟化锂) | `singlet` | 1s | 55.8 (55.2~56.6) | 1.45 (0.8~2.4) | — |
| `Li0_metal` | Li0 金属单质 | `singlet` | 1s | 54.8 (54~55.2) | 1.2 (0.7~2) | — |

### Lu — Lutetium (镥)

默认分析区间 **190 ~ 215 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/lu.py - Lu (镥) 专属物理规范与 4d 原子级组件
物理规律: Lu 4d 自旋裂分能 ΔBE 严格等于 9.80 eV，4d5/2 与 4d3/2 面积比严格满足 3:2 (0.6667)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Lu3+_oxide` | Lu3+ 晶格态 (4d双峰) | `doublet_d` | 4d | 197.2 (196.2~198.4) | 1.6 (0.8~2.6) | split=9.8 (9.7~9.9) |
| `Lu_surface` | Lu-OH / 表面态 (4d双峰) | `doublet_d` | 4d | 198.5 (197.6~199.5) | 1.7 (0.8~2.8) | split=9.8 (9.7~9.9) |
| `Lu0_metal` | Lu0 金属态 (4d双峰) | `doublet_d` | 4d | 195 (194.2~196) | 1.2 (0.6~2) | split=9.8 (9.7~9.9) |

### Mg — Magnesium (镁·2p)

默认分析区间 **45 ~ 56 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/mg.py - Mg (镁) 专属物理规范 (Mg 2p 双峰模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Mg2+_oxide` | Mg2+ (MgO / 晶格态) | `doublet_p_p` | 2p | 50.4 (49.5~51.5) | 1.35 (0.8~2.4) | split=0.28 (0.25~0.32); branching_ratio=0.5 |
| `Mg0_metal` | Mg0 金属态 | `doublet_p_p` | 2p | 49.5 (48.8~50.2) | 0.95 (0.6~1.8) | split=0.28 (0.25~0.32); branching_ratio=0.5 |

### Mn — Manganese (锰)

默认分析区间 **636 ~ 660 eV**；物种 10 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/mn.py - Mn (锰) 专属物理规范 (完全对齐 Fe 架构·模块化独立选配版)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Mn2+_main` | Mn2+ 主峰 (2p双峰) | `doublet_p_fe` | 2p | 641.1 (640.2~641.8) | 1.65 (0.8~3) | split=11.7 (11.55~11.85); branching_ratio=0.5; ck_broadening=1.25 |
| `Mn2+_sat_single` | Mn2+ 卫星峰 (单峰) | `singlet` | 2p | 646.6 (645.5~647.8) | 2.6 (1.2~4.5) | parent_key=Mn2+_main |
| `Mn2+_sat_doublet` | Mn2+ 卫星峰 (双峰) | `satellite_p_fe` | 2p | 646.6 (645.5~647.8) | 2.6 (1.2~4.5) | split=11.7 (11.55~11.85); branching_ratio=0.5; ck_broadening=1.25; parent_key=Mn2+_main |
| `Mn2+_mult` | Mn2+ 642eV多重态伴峰 (选配) | `fe3_mult` | 2p | 641.1 (640.2~641.8) | 1.5 (0.8~2.8) | mult_shift=1.1 (0.8~1.5); mult_ratio=0.45 (0.1~0.8); split=11.7 (11.55~11.85); branching_ratio=0.5; ck_broadening=1.25 |
| `Mn3+_main` | Mn3+ 主峰 (2p双峰) | `doublet_p_fe` | 2p | 642 (641.4~642.7) | 1.85 (0.8~3.2) | split=11.7 (11.55~11.85); branching_ratio=0.5; ck_broadening=1.25 |
| `Mn3+_sat_single` | Mn3+ 卫星峰 (单峰) | `singlet` | 2p | 647.5 (646.5~648.8) | 2.8 (1.2~4.8) | parent_key=Mn3+_main |
| `Mn3+_sat_doublet` | Mn3+ 卫星峰 (双峰) | `satellite_p_fe` | 2p | 647.5 (646.5~648.8) | 2.8 (1.2~4.8) | split=11.7 (11.55~11.85); branching_ratio=0.5; ck_broadening=1.25; parent_key=Mn3+_main |
| `Mn3+_mult` | Mn3+ 643eV多重态伴峰 (选配) | `fe3_mult` | 2p | 642 (641.4~642.7) | 1.6 (0.8~3) | mult_shift=1.2 (0.8~1.6); mult_ratio=0.5 (0.1~0.8); split=11.7 (11.55~11.85); branching_ratio=0.5; ck_broadening=1.25 |
| `Mn4+_main` | Mn4+ 主峰 (2p双峰) | `doublet_p_fe` | 2p | 643 (642.4~643.8) | 1.65 (0.8~2.8) | split=11.7 (11.55~11.85); branching_ratio=0.5; ck_broadening=1.25 |
| `Mn0_metal` | Mn0 金属态 (2p双峰) | `doublet_p_fe` | 2p | 638.8 (638~639.6) | 1.25 (0.6~2.2) | split=11.7 (11.55~11.85); branching_ratio=0.5; ck_broadening=1.2 |

### Mo — Molybdenum (钼)

默认分析区间 **225 ~ 240 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/mo.py - Mo (钼) 专属物理规范与原子级组件 (标准 ASCII 命名)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Mo4+` | Mo4+ (3d双峰: 3d5/2 + 3d3/2) | `doublet_d` | 3d | 229.3 (228.5~230.5) | 1.25 (0.7~2.5) | split=3.14 (3.1~3.2) |
| `Mo5+` | Mo5+ (3d双峰: 3d5/2 + 3d3/2) | `doublet_d` | 3d | 231.5 (230.2~232.4) | 1.3 (0.7~2.5) | split=3.14 (3.1~3.2) |
| `Mo6+` | Mo6+ (3d双峰: 3d5/2 + 3d3/2) | `doublet_d` | 3d | 232.85 (232.2~234) | 1.35 (0.7~2.5) | split=3.14 (3.1~3.2) |

### N — Nitrogen (氮·全官能团规范体系)

默认分析区间 **392 ~ 410 eV**；物种 9 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/n.py - N (氮) 专属物理规范与 1s 全功能原子级组件
物理规律: N 1s 属于 s 轨道无自旋裂分的单峰体系 (singlet)。
覆盖体系: 金属氮化物(M-N)、普鲁士蓝配位氰基(M-N#C)、吡啶氮、三嗪/亚胺氮、吡咯/酰亚胺氮、
         石墨/季铵氮、氧化氮、亚硝酸盐(NO2-)、高价硝酸盐(NO3-)。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `N_metal` | Metal-N (金属氮化物) | `singlet` | 1s | 396.8 (396~397.5) | 1.2 (0.6~2.2) | — |
| `N_cyano_coord` | M-N≡C (普鲁士蓝配位氰基) | `singlet` | 1s | 397.9 (397.4~398.3) | 1.25 (0.7~2.2) | — |
| `N_pyridinic` | Pyridinic N (吡啶氮) | `singlet` | 1s | 398.5 (398~398.9) | 1.25 (0.7~2.2) | — |
| `N_triazine` | C=N-C (三嗪/亚胺氮) | `singlet` | 1s | 399 (398.6~399.5) | 1.25 (0.7~2.2) | — |
| `N_pyrrolic` | Pyrrolic/Amine/TFSI- (吡咯/胺基) | `singlet` | 1s | 400.1 (399.6~400.7) | 1.3 (0.7~2.4) | — |
| `N_graphitic` | Graphitic N (石墨氮/季铵) | `singlet` | 1s | 401.4 (400.8~402) | 1.3 (0.7~2.4) | — |
| `N_oxide` | N-Oxide (氧化氮/吡啶氮-O) | `singlet` | 1s | 402.9 (402.2~403.8) | 1.4 (0.8~2.5) | — |
| `N_nitrite` | NO2- 亚硝酸根 (~404.5 eV) | `singlet` | 1s | 404.5 (403.9~405.3) | 1.4 (0.8~2.5) | — |
| `N_nitrate` | NO3- 硝酸根 (~407.0 eV) | `singlet` | 1s | 407 (406~408) | 1.45 (0.8~2.5) | — |

### Na — Sodium (钠·1s)

默认分析区间 **1066 ~ 1076 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/na.py - Na (钠) 专属物理规范 (Na 1s 单峰模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Na_salt` | Na+ (晶格钠/盐类) | `singlet` | 1s | 1071.6 (1070.5~1072.8) | 1.45 (0.8~2.4) | — |
| `Na0_metal` | Na0 金属态 | `singlet` | 1s | 1071 (1070~1072) | 1.2 (0.7~2) | — |

### Nb — Niobium (铌)

默认分析区间 **198 ~ 214 eV**；物种 4 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/nb.py - Nb (铌) 专属物理规范与 3d 原子级组件
物理规律: Nb 3d 自旋裂分能 ΔBE 严格等于 2.72 eV，3d5/2 与 3d3/2 面积比严格满足 3:2 (0.6667)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Nb5+_oxide` | Nb5+ 晶格态 (3d双峰) | `doublet_d` | 3d | 207.2 (206.6~208) | 1.3 (0.7~2.2) | split=2.72 (2.68~2.76) |
| `Nb4+_oxide` | Nb4+ 中间态 (3d双峰) | `doublet_d` | 3d | 206 (205.2~206.6) | 1.35 (0.7~2.4) | split=2.72 (2.68~2.76) |
| `Nb2+_oxide` | Nb2+ 亚氧化物 (3d双峰) | `doublet_d` | 3d | 204.3 (203.6~205) | 1.4 (0.8~2.5) | split=2.72 (2.68~2.76) |
| `Nb0_metal` | Nb0 金属态 (3d双峰) | `doublet_d` | 3d | 202.2 (201.5~202.8) | 1.05 (0.5~1.8) | split=2.72 (2.68~2.76) |

### Nd — Neodymium (钕·3d)

默认分析区间 **970 ~ 1012 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/nd.py - Nd (钕) 专属物理规范 (Nd 3d 双峰模型, 裂分距 22.50 eV)
能区窗口: 970.0 ~ 1012.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Nd3+_main` | Nd3+ (Nd2O3 / 晶格三价) | `doublet_d` | 3d | 982.5 (981.5~983.8) | 2.5 (1.4~4) | split=22.5 (22.3~22.7) |
| `Nd0_metal` | Nd0 金属态 | `doublet_d` | 3d | 980.2 (979.2~981.2) | 1.8 (1~3) | split=22.5 (22.3~22.7) |

### Ni — Nickel (镍)

默认分析区间 **848 ~ 886 eV**；物种 6 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ni.py - Ni (镍) 专属物理规范 (高对比度多态独立着色版)
严格遵循 Ni 2p 自旋-轨道分裂距 (17.30 eV) 及强烈卫星峰 (Shake-up) 物理约束
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ni2+_main` | Ni2+ 主峰 (2p双峰) | `doublet_p_fe` | 2p | 855.8 (854.8~856.8) | 2.2 (1.2~3.5) | split=17.3 (17.15~17.45); branching_ratio=0.5; ck_broadening=1.28 |
| `Ni3+_main` | Ni3+ 主峰 (2p双峰) | `doublet_p_fe` | 2p | 857.3 (856.6~858.5) | 2.3 (1.2~3.5) | split=17.3 (17.15~17.45); branching_ratio=0.5; ck_broadening=1.28 |
| `Ni0_metal` | Ni0 金属态 (2p双峰) | `doublet_p_fe` | 2p | 852.65 (852~853.3) | 1.3 (0.8~2.2) | split=17.27 (17.18~17.35); branching_ratio=0.5; ck_broadening=1.25 |
| `Ni2+_sat_doublet` | Ni2+ 卫星峰 (双峰推荐) | `satellite_p_fe` | 2p | 861.6 (860.5~863) | 4.2 (2.5~6.5) | split=17.3 (17.15~17.45); branching_ratio=0.5; ck_broadening=1.3; parent_key=Ni2+_main |
| `Ni3+_sat_doublet` | Ni3+ 卫星峰 (双峰) | `satellite_p_fe` | 2p | 864.5 (863.5~866) | 4 (2.5~6.5) | split=17.3 (17.15~17.45); branching_ratio=0.5; ck_broadening=1.3; parent_key=Ni3+_main |
| `Ni2+_sat_single` | Ni2+ 卫星峰 (单峰) | `singlet` | 2p | 861.6 (860.5~863) | 4.2 (2.5~6.5) | parent_key=Ni2+_main |

### O — Oxygen (氧·Morgan标准细分体系)

默认分析区间 **525 ~ 542 eV**；物种 9 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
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
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `O_metal_latt` | 金属晶格氧 M-O_latt (~529.5 eV) | `singlet` | 1s | 529.5 (528~530.6) | 1.35 (0.8~1.8) | — |
| `O_poly_terminal` | 聚阴离子正磷酸/端基氧 P-O-M (~531.1 eV) | `singlet` | 1s | 531.1 (530.6~531.6) | 1.65 (1~2.2) | — |
| `O_poly_bridge` | 焦磷酸桥氧 P-O-P (~531.9 eV) | `singlet` | 1s | 531.9 (531.5~532.5) | 1.65 (1~2.2) | — |
| `O_surface_moh` | 表面金属羟基 M-OH (~531.2 eV) | `singlet` | 1s | 531.2 (530.8~532) | 1.75 (1.1~2.3) | — |
| `O_CO3` | 无机碳酸盐 CO3 2- (~531.8 eV) | `singlet` | 1s | 531.8 (531.2~532.4) | 1.65 (1~2.2) | — |
| `O_organic_C` | 表面碳层 C-O / C=O (~532.8 eV) | `singlet` | 1s | 532.8 (532.3~533.4) | 1.55 (0.9~2.4) | — |
| `O_ester` | 羧酸/酯基 O-C=O (~533.6 eV) | `singlet` | 1s | 533.6 (533.1~534.3) | 1.5 (0.8~2.3) | — |
| `O_H2O_ads` | 吸附水/水化分子 H2O_ads (~534.5 eV) | `singlet` | 1s | 534.5 (533.8~535.5) | 1.65 (0.9~2.5) | — |
| `O_loss` | 能量损失峰 Plasmon (~536.5 eV) | `singlet` | 1s | 536.5 (535~539) | 2.2 (1~4.5) | — |

### Os — Osmium (锇·4f)

默认分析区间 **48 ~ 62 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/os.py - Os (锇) 专属物理规范 (Os 4f 裂分距 2.72 eV 模型)
能区窗口: 48.0 ~ 62.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Os0_metal` | Os0 金属态 (~50.8 eV) | `doublet_f` | 4f | 50.8 (50.2~51.4) | 1.1 (0.6~1.8) | split=2.72 (2.68~2.76); branching_ratio=0.75 |
| `Os4+_oxide` | Os4+ (OsO2 氧化态) | `doublet_f` | 4f | 53.4 (52.6~54.2) | 1.4 (0.8~2.4) | split=2.72 (2.68~2.76); branching_ratio=0.75 |

### P — Phosphorus (磷·2p全功能双峰组)

默认分析区间 **127 ~ 140 eV**；物种 7 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/p.py - P (磷) 专属物理规范与原子级组件 (全功能矩阵版)
物理规律:
1. P 2p 属于 p 轨道强自旋裂分体系，裂分能锁定为 0.84 eV (±0.02 eV)；
2. 2p1/2 与 2p3/2 面积比理论严格锁定为 1 : 2 (branching_ratio = 0.50)；
3. 覆盖体系: 金属磷化物(M-P)、单质磷(P0/黑磷)、碳磷共价键(C-P)、正磷酸根(PO4)、焦磷酸根(P2O7)、
   含氟磷酸盐/电解质(LixPOyFz / PF6-) 以及深能级 P 2s 单峰交叉验证通道。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `P_phosphide` | M-P 金属磷化物 (2p双峰) | `doublet_p_p` | 2p | 129.2 (128.2~130) | 1.15 (0.6~2.2) | split=0.84 (0.8~0.88); branching_ratio=0.5 |
| `P_elemental` | P0 单质/黑磷 (2p双峰) | `doublet_p_p` | 2p | 130.2 (129.7~131) | 1.1 (0.6~2) | split=0.84 (0.8~0.88); branching_ratio=0.5 |
| `P_covalent_C` | C-P 杂化共价键 (2p双峰) | `doublet_p_p` | 2p | 131.8 (131.2~132.6) | 1.25 (0.6~2.2) | split=0.84 (0.8~0.88); branching_ratio=0.5 |
| `PO4` | PO4 3- 正磷酸根 (2p双峰) | `doublet_p_p` | 2p | 133.3 (132.7~133.9) | 1.2 (0.6~2.2) | split=0.84 (0.8~0.88); branching_ratio=0.5 |
| `P2O7` | P2O7 4- 焦磷酸根 (2p双峰) | `doublet_p_p` | 2p | 134.1 (133.8~134.8) | 1.25 (0.6~2.2) | split=0.84 (0.8~0.88); branching_ratio=0.5 |
| `P_fluorophosphate` | P-F / PF6- 氟磷酸盐 (2p双峰) | `doublet_p_p` | 2p | 135.8 (135~137.2) | 1.35 (0.7~2.4) | split=0.84 (0.8~0.88); branching_ratio=0.5 |
| `P_2s` | P 2s 独立能级 (单峰) | `singlet` | 2s | 190 (188~193) | 1.8 (0.9~3.2) | — |

### Pb — Lead (铅·4f)

默认分析区间 **134 ~ 148 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/pb.py - Pb (铅) 专属物理规范 (Pb 4f 裂分距 4.86 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Pb2+_halide` | Pb2+ (钙钛矿/氧化态) | `doublet_f` | 4f | 138.4 (137.6~139.2) | 1.25 (0.8~2.2) | split=4.86 (4.8~4.92); branching_ratio=0.75 |
| `Pb0_metal` | Pb0 金属态 | `doublet_f` | 4f | 136.6 (135.8~137.4) | 1.1 (0.7~1.8) | split=4.86 (4.8~4.92); branching_ratio=0.75 |

### Pd — Palladium (钯·3d)

默认分析区间 **330 ~ 346 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/pd.py - Pd (钯) 专属物理规范 (Pd 3d 裂分距 5.26 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Pd0_metal` | Pd0 金属态 (~335.2 eV) | `doublet_d` | 3d | 335.2 (334.6~335.8) | 1.15 (0.7~1.9) | split=5.26 (5.2~5.32) |
| `Pd2+_oxide` | Pd2+ (PdO 氧化态) | `doublet_d` | 3d | 336.8 (336.2~337.6) | 1.35 (0.8~2.2) | split=5.26 (5.2~5.32) |

### Pr — Praseodymium (镨·3d)

默认分析区间 **924 ~ 962 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/pr.py - Pr (镨) 专属物理规范 (Pr 3d 双峰模型, 裂分距 20.40 eV)
能区窗口: 924.0 ~ 962.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Pr3+_main` | Pr3+ (Pr2O3 / 晶格态) | `doublet_d` | 3d | 933.2 (932~934.5) | 2.4 (1.2~3.8) | split=20.4 (20.2~20.6) |
| `Pr4+_main` | Pr4+ (PrO2 / 高氧化态) | `doublet_d` | 3d | 935 (934~936.5) | 2.6 (1.4~4) | split=20.4 (20.2~20.6) |

### Pt — Platinum (铂·4f)

默认分析区间 **68 ~ 82 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/pt.py - Pt (铂) 专属物理规范 (Pt 4f 裂分距 3.33 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Pt0_metal` | Pt0 金属态 (~71.2 eV) | `doublet_f` | 4f | 71.2 (70.6~71.8) | 1.15 (0.7~2) | split=3.33 (3.28~3.38); branching_ratio=0.75 |
| `Pt2+_oxide` | Pt2+ (PtO 氧化态) | `doublet_f` | 4f | 72.4 (71.8~73.2) | 1.4 (0.8~2.4) | split=3.33 (3.28~3.38); branching_ratio=0.75 |
| `Pt4+_oxide` | Pt4+ (PtO2 氧化态) | `doublet_f` | 4f | 74.8 (74~75.8) | 1.45 (0.8~2.5) | split=3.33 (3.28~3.38); branching_ratio=0.75 |

### Rb — Rubidium (铷·3d)

默认分析区间 **104 ~ 116 eV**；物种 1 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/rb.py - Rb (铷) 专属物理规范 (Rb 3d 双峰模型, 裂分距 1.45 eV)
能区窗口: 104.0 ~ 116.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Rb_ion` | Rb+ (铷离子/盐类) | `doublet_d` | 3d | 110.4 (109.5~111.5) | 1.3 (0.7~2.2) | split=1.45 (1.4~1.5) |

### Re — Rhenium (铼·4f)

默认分析区间 **38 ~ 52 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/re.py - Re (铼) 专属物理规范 (Re 4f f轨道模型, 裂分距 2.43 eV)
能区窗口: 38.0 ~ 52.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Re0_metal` | Re0 金属态 (~40.5 eV) | `doublet_f` | 4f | 40.5 (39.8~41.2) | 1.05 (0.6~1.8) | split=2.43 (2.38~2.48); branching_ratio=0.75 |
| `Re4+_oxide` | Re4+ (ReO2 氧化态) | `doublet_f` | 4f | 42.8 (42~43.6) | 1.35 (0.8~2.2) | split=2.43 (2.38~2.48); branching_ratio=0.75 |
| `Re7+_oxide` | Re7+ (Re2O7 高氧化态) | `doublet_f` | 4f | 46.8 (46~47.6) | 1.4 (0.8~2.4) | split=2.43 (2.38~2.48); branching_ratio=0.75 |

### Rh — Rhodium (铑·3d)

默认分析区间 **302 ~ 318 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/rh.py - Rh (铑) 专属物理规范 (Rh 3d 裂分距 4.74 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Rh0_metal` | Rh0 金属态 (~307.2 eV) | `doublet_d` | 3d | 307.2 (306.6~307.8) | 1.15 (0.7~1.9) | split=4.74 (4.68~4.8) |
| `Rh3+_oxide` | Rh3+ (Rh2O3 氧化态) | `doublet_d` | 3d | 309.6 (308.8~310.4) | 1.4 (0.8~2.2) | split=4.74 (4.68~4.8) |

### Ru — Ruthenium (钌·3d)

默认分析区间 **278 ~ 290 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ru.py - Ru (钌) 专属物理规范 (Ru 3d 裂分距 4.17 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ru0_metal` | Ru0 金属态 (~280.0 eV) | `doublet_d` | 3d | 280 (279.4~280.6) | 1.15 (0.7~1.9) | split=4.17 (4.1~4.25) |
| `Ru4+_oxide` | Ru4+ (RuO2 氧化态) | `doublet_d` | 3d | 280.8 (280.4~281.6) | 1.45 (0.9~2.4) | split=4.17 (4.1~4.25) |

### S — Sulfur (硫·2p全功能双峰组)

默认分析区间 **158 ~ 174 eV**；物种 7 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/s.py - S (硫) 专属物理规范与 2p 自旋双峰全套组件
物理规律:
1. S 2p 自旋-轨道裂分能 (Spin-Orbit Splitting) 严格锁定为 1.18 eV (±0.02 eV)；
2. 2p1/2 与 2p3/2 简并度面积比理论锁定为 1 : 2 (branching_ratio = 0.50)；
3. 覆盖范围: 金属硫化物、二硫键/多硫化物末端硫、桥接硫/单质硫、碳硫共价键、亚硫酸/砜基、硫酸盐及 TFSI-/FSI- 磺酰亚胺盐。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `S_sulfide` | S2- 金属硫化物 (2p双峰) | `doublet_p_p` | 2p | 161.4 (160.5~162.2) | 1.15 (0.6~2.2) | split=1.18 (1.14~1.22); branching_ratio=0.5 |
| `S_disulfide` | S2 2- 二硫键/末端硫 (2p双峰) | `doublet_p_p` | 2p | 162.4 (162~162.9) | 1.15 (0.6~2.2) | split=1.18 (1.14~1.22); branching_ratio=0.5 |
| `S_elemental` | S8 / 桥接硫 S_bridge (2p双峰) | `doublet_p_p` | 2p | 163.6 (163.1~164.2) | 1.2 (0.6~2.2) | split=1.18 (1.14~1.22); branching_ratio=0.5 |
| `S_CS_covalent` | C-S 杂化碳硫 (2p双峰) | `doublet_p_p` | 2p | 164.2 (163.8~164.9) | 1.2 (0.6~2.2) | split=1.18 (1.14~1.22); branching_ratio=0.5 |
| `S_sulfoxide` | SO3 2- / 亚砜砜基 (2p双峰) | `doublet_p_p` | 2p | 166.4 (165.5~167.3) | 1.3 (0.7~2.4) | split=1.18 (1.14~1.22); branching_ratio=0.5 |
| `S_sulfate` | SO4 2- 硫酸盐 (2p双峰) | `doublet_p_p` | 2p | 168.6 (167.9~169.5) | 1.35 (0.7~2.5) | split=1.18 (1.14~1.22); branching_ratio=0.5 |
| `S_tfsi` | TFSI- / FSI- 酰亚胺 (2p双峰) | `doublet_p_p` | 2p | 169.8 (169.2~170.8) | 1.35 (0.7~2.5) | split=1.18 (1.14~1.22); branching_ratio=0.5 |

### Sb — Antimony (锑)

默认分析区间 **525 ~ 545 eV**；物种 4 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/sb.py - Sb (锑) 专属物理规范与 3d/4d 原子级组件
物理规律:
1. Sb 3d 自旋裂分能 ΔBE 严格等于 9.34 eV，3d5/2 与 3d3/2 严格遵守 3:2 (0.6667) 面积比。
2. 3d3/2 (~537.5-541.0 eV) 独立无干扰，用于精准锚定解耦 3d5/2 与 O 1s (~530-533 eV) 的强重叠能区。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Sb3+_main` | Sb3+ 晶格态 (3d双峰) | `doublet_d` | 3d | 530.3 (529.5~531) | 1.45 (0.8~2.5) | split=9.34 (9.28~9.4) |
| `Sb5+_main` | Sb5+ 高价态 (3d双峰) | `doublet_d` | 3d | 531.4 (530.8~532.2) | 1.5 (0.8~2.5) | split=9.34 (9.28~9.4) |
| `Sb0_metal` | Sb0 金属态 (3d双峰) | `doublet_d` | 3d | 528.3 (527.5~529) | 1.15 (0.6~2) | split=9.34 (9.28~9.4) |
| `Sb_4d` | Sb 4d (4d5/2 + 4d3/2) | `doublet_d` | 4d | 33.8 (32.5~35.5) | 1.3 (0.7~2.5) | split=1.25 (1.2~1.3) |

### Sc — Scandium (钪)

默认分析区间 **395 ~ 412 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/sc.py - Sc (钪) 专属物理规范与 2p 原子级组件
物理规律: Sc 2p 自旋裂分能 ΔBE 严格等于 4.55 eV，2p1/2 与 2p3/2 面积比严格遵守 1:2 (0.50)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Sc3+_oxide` | Sc3+ 晶格态 (2p双峰) | `doublet_p_p` | 2p | 402.2 (401.2~403.2) | 1.3 (0.7~2.2) | split=4.55 (4.5~4.6) |
| `Sc_surface` | Sc-OH / 表面态 (2p双峰) | `doublet_p_p` | 2p | 403.4 (402.8~404.5) | 1.4 (0.8~2.5) | split=4.55 (4.5~4.6) |
| `Sc0_metal` | Sc0 金属态 (2p双峰) | `doublet_p_p` | 2p | 398.8 (398~399.8) | 1 (0.5~1.8) | split=4.55 (4.5~4.6) |

### Se — Selenium (硒·3d)

默认分析区间 **50 ~ 62 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/se.py - Se (硒) 专属物理规范 (Se 3d 裂分距 0.86 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Se2_selenide` | Se2- (金属硒化物) | `doublet_d` | 3d | 54.4 (53.6~54.9) | 1.2 (0.6~2) | split=0.86 (0.82~0.9) |
| `Se0_metal` | Se0 单质硒 | `doublet_d` | 3d | 55.2 (54.8~55.8) | 1.15 (0.6~1.8) | split=0.86 (0.82~0.9) |
| `Se4+_oxide` | Se4+ (SeO2 氧化态) | `doublet_d` | 3d | 59 (58.2~59.8) | 1.35 (0.8~2.2) | split=0.86 (0.82~0.9) |

### Si — Silicon (硅)

默认分析区间 **97 ~ 107 eV**；物种 5 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/si.py - Si (硅) 专属物理规范与 2p/2s 原子级组件
物理规律:
1. Si 2p 自旋裂分能 ΔBE 严格等于 0.61 eV，2p1/2 与 2p3/2 面积比严格遵守 1:2 (0.50)。
2. Si 2s 为单能级轨道 (singlet)，位于 150-155 eV 浅能区。
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Si4+_oxide` | Si4+ 二氧化硅 (2p双峰) | `doublet_p_p` | 2p | 103.4 (102.5~104.5) | 1.35 (0.7~2.2) | split=0.61 (0.58~0.64) |
| `Si0_metal` | Si0 单质/衬底 (2p双峰) | `doublet_p_p` | 2p | 99.4 (98.8~100.2) | 0.75 (0.4~1.5) | split=0.61 (0.58~0.64) |
| `Si_C_bond` | Si-C 共价键 (2p双峰) | `doublet_p_p` | 2p | 100.6 (100~101.4) | 1.1 (0.6~2) | split=0.61 (0.58~0.64) |
| `Si_suboxide` | Six+ 亚氧化物 (2p双峰) | `doublet_p_p` | 2p | 101.8 (101~102.5) | 1.25 (0.6~2.2) | split=0.61 (0.58~0.64) |
| `Si_2s` | Si 2s (单峰) | `singlet` | 2s | 153.2 (151~155) | 1.5 (0.8~3) | — |

### Sm — Samarium (钐·3d)

默认分析区间 **1070 ~ 1120 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/sm.py - Sm (钐) 专属物理规范 (Sm 3d 双峰模型, 裂分距 27.00 eV)
能区窗口: 1070.0 ~ 1120.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Sm3+_main` | Sm3+ (Sm2O3 / 晶格态) | `doublet_d` | 3d | 1083.5 (1082.5~1084.8) | 2.6 (1.5~4.2) | split=27 (26.8~27.2) |
| `Sm2+_main` | Sm2+ (还原态/混合价) | `doublet_d` | 3d | 1079.2 (1078~1080.5) | 2.4 (1.4~3.8) | split=27 (26.8~27.2) |

### Sn — Tin (锡·3d)

默认分析区间 **480 ~ 502 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/sn.py - Sn (锡) 专属物理规范 (Sn 3d 核心经典模型)
能区窗口: 480.0 ~ 502.0 eV
物理特性:
- 轨道类型: d 轨道自旋-轨道双峰 (Sn 3d5/2 与 Sn 3d3/2)
- 简并度面积比 (Branching Ratio): 3d3/2 : 3d5/2 恒等于 2 : 3 (Area_ratio = 0.6667)
- 自旋-轨道分裂能 (Spin-Orbit Splitting): 8.41 eV (±0.05 eV)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Sn4+_main` | Sn4+ (SnO2 / 晶格四价) | `doublet_d` | 3d | 486.8 (486.3~487.5) | 1.45 (0.9~2.2) | split=8.41 (8.35~8.48) |
| `Sn2+_main` | Sn2+ (SnO / 亚氧化态) | `doublet_d` | 3d | 485.9 (485.4~486.4) | 1.5 (0.9~2.2) | split=8.41 (8.35~8.48) |
| `Sn0_metal` | Sn0 金属态 (3d双峰) | `doublet_d` | 3d | 484.9 (484.2~485.4) | 1.25 (0.8~2) | split=8.41 (8.35~8.48) |

### Sr — Strontium (锶·3d)

默认分析区间 **128 ~ 142 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/sr.py - Sr (锶) 专属物理规范 (Sr 3d 裂分距 1.78 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Sr2+_main` | Sr2+ (SrTiO3 / 碳酸盐) | `doublet_d` | 3d | 133.6 (132.8~134.5) | 1.35 (0.8~2.2) | split=1.78 (1.72~1.84) |
| `Sr0_metal` | Sr0 金属态 | `doublet_d` | 3d | 131.5 (130.5~132.2) | 1.1 (0.7~1.8) | split=1.78 (1.72~1.84) |

### Ta — Tantalum (钽·4f)

默认分析区间 **20 ~ 34 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ta.py - Ta (钽) 专属物理规范 (Ta 4f 高精度 f 轨道模型)
能区窗口: 20.0 ~ 34.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ta5+_main` | Ta5+ 氧化态 (~26.5 eV) | `doublet_f` | 4f | 26.5 (25.8~27.2) | 1.35 (0.8~2.2) | split=1.91 (1.86~1.96); branching_ratio=0.75 |
| `Ta0_metal` | Ta0 金属态 (~21.8 eV) | `doublet_f` | 4f | 21.8 (21.2~22.4) | 0.95 (0.6~1.8) | split=1.91 (1.86~1.96); branching_ratio=0.75 |

### Tb — Terbium (铽·4d)

默认分析区间 **140 ~ 165 eV**；物种 1 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/tb.py - Tb (铽) 专属物理规范 (Tb 4d 模型)
能区窗口: 140.0 ~ 165.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Tb3+_main` | Tb3+ (Tb2O3 / 晶格态) | `doublet_d` | 4d | 150.5 (149.2~151.8) | 3.2 (1.6~5) | split=4.5 (4.2~4.8) |

### Te — Tellurium (碲·3d)

默认分析区间 **568 ~ 592 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/te.py - Te (碲) 专属物理规范 (Te 3d 裂分距 10.40 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Te0_metal` | Te0 单质碲 | `doublet_d` | 3d | 573 (572.2~573.8) | 1.25 (0.7~2) | split=10.4 (10.3~10.5) |
| `Te4+_oxide` | Te4+ (TeO2 氧化态) | `doublet_d` | 3d | 576.2 (575.4~577.2) | 1.4 (0.8~2.2) | split=10.4 (10.3~10.5) |

### Th — Thorium (钍·4f)

默认分析区间 **82 ~ 98 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/th.py - Th (钍) 专属物理规范 (Th 4f 裂分距 9.30 eV 模型)
能区窗口: 82.0 ~ 98.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Th4+_oxide` | Th4+ (ThO2 晶格态) | `doublet_f` | **—（未标注）** | 85.6 (84.8~86.4) | 1.45 (0.8~2.4) | split=9.3 (9.2~9.4); branching_ratio=0.75 |
| `Th0_metal` | Th0 金属态 | `doublet_f` | **—（未标注）** | 84.2 (83.5~85) | 1.2 (0.7~2) | split=9.3 (9.2~9.4); branching_ratio=0.75 |

### Ti — Titanium (钛·2p)

默认分析区间 **450 ~ 468 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/ti.py - Ti (钛) 专属物理规范
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Ti4+_main` | Ti4+ (TiO2 晶格四价) | `doublet_p_fe` | 2p | 458.6 (458~459.5) | 1.3 (0.8~2.2) | split=5.7 (5.6~5.8); branching_ratio=0.5; ck_broadening=1.25 |
| `Ti3+_main` | Ti3+ (亚氧化物/缺陷态) | `doublet_p_fe` | 2p | 457 (456.2~457.8) | 1.5 (0.8~2.5) | split=5.7 (5.6~5.8); branching_ratio=0.5; ck_broadening=1.25 |
| `Ti0_metal` | Ti0 金属态 | `doublet_p_fe` | 2p | 453.8 (453~454.6) | 1.1 (0.7~1.8) | split=6.1 (6~6.25); branching_ratio=0.5; ck_broadening=1.2 |

### Tl — Thallium (铊·4f)

默认分析区间 **114 ~ 130 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/tl.py - Tl (铊) 专属物理规范 (Tl 4f f轨道模型, 裂分距 4.40 eV)
能区窗口: 114.0 ~ 130.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Tl1+_oxide` | Tl+ (Tl2O / 氧化态) | `doublet_f` | 4f | 118.6 (117.8~119.5) | 1.3 (0.8~2.2) | split=4.4 (4.32~4.48); branching_ratio=0.75 |
| `Tl0_metal` | Tl0 金属态 | `doublet_f` | 4f | 117.8 (117~118.5) | 1.1 (0.6~1.8) | split=4.4 (4.32~4.48); branching_ratio=0.75 |

### Tm — Thulium (铥·4d)

默认分析区间 **165 ~ 190 eV**；物种 1 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/tm.py - Tm (铥) 专属物理规范 (Tm 4d 模型)
能区窗口: 165.0 ~ 190.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Tm3+_main` | Tm3+ (Tm2O3 / 晶格态) | `doublet_d` | 4d | 176.2 (175~177.5) | 3 (1.5~4.8) | split=5.4 (5~5.8) |

### U — Uranium (铀·4f)

默认分析区间 **370 ~ 405 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/u.py - U (铀) 专属物理规范 (U 4f 裂分距 10.80 eV 模型)
能区窗口: 370.0 ~ 405.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `U4+_main` | U4+ (UO2 / 晶格态) | `doublet_f` | 4f | 380 (379.2~380.8) | 1.65 (1~2.8) | split=10.8 (10.65~10.95); branching_ratio=0.75 |
| `U6+_main` | U6+ (UO3 / 铀酰态) | `doublet_f` | 4f | 381.8 (381~382.6) | 1.7 (1~2.8) | split=10.8 (10.65~10.95); branching_ratio=0.75 |

### V — Vanadium (钒)

默认分析区间 **511 ~ 528 eV**；物种 6 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/v.py - V (钒) 专属物理规范与原子级组件 (标准 ASCII 命名)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `V3+_main` | V3+ 主峰 (2p双峰) | `doublet_p` | 2p | 516.2 (514.8~517.5) | 1.45 (0.8~2.5) | split=7.4 (7.3~7.5); fwhm_fac=1.15 (1~1.4) |
| `V4+_main` | V4+ 主峰 (2p双峰) | `doublet_p` | 2p | 517.15 (516.4~518.2) | 1.5 (0.8~2.5) | split=7.4 (7.3~7.5); fwhm_fac=1.15 (1~1.4) |
| `V3+_sat_single` | V3+ 卫星峰 (单峰) | `singlet` | 2p | 521.2 (519.8~522.8) | 2.5 (1.5~5) | parent_key=V3+_main |
| `V4+_sat_single` | V4+ 卫星峰 (单峰) | `singlet` | 2p | 522.4 (521~524) | 2.6 (1.5~5) | parent_key=V4+_main |
| `V3+_sat_doublet` | V3+ 卫星峰 (双峰) | `satellite_p` | 2p | 521.2 (519.8~522.8) | 2.6 (1.5~5) | split=7.4 (7.3~7.5); parent_key=V3+_main |
| `V4+_sat_doublet` | V4+ 卫星峰 (双峰) | `satellite_p` | 2p | 522.4 (521~524) | 2.6 (1.5~5) | split=7.4 (7.3~7.5); parent_key=V4+_main |

### W — Tungsten (钨·4f)

默认分析区间 **30 ~ 42 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/w.py - W (钨) 专属物理规范 (W 4f 裂分距 2.18 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `W6+_oxide` | W6+ (WO3 氧化态) | `doublet_f` | 4f | 35.6 (35~36.4) | 1.25 (0.8~2.2) | split=2.18 (2.12~2.24); branching_ratio=0.75 |
| `W4+_oxide` | W4+ (WO2 亚氧化态) | `doublet_f` | 4f | 32.8 (32.2~33.6) | 1.3 (0.8~2.2) | split=2.18 (2.12~2.24); branching_ratio=0.75 |
| `W0_metal` | W0 金属态 | `doublet_f` | 4f | 31.4 (30.8~32) | 0.9 (0.6~1.8) | split=2.18 (2.12~2.24); branching_ratio=0.75 |

### Y — Yttrium (钇)

默认分析区间 **153 ~ 164 eV**；物种 3 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/y.py - Y (钇) 专属物理规范与 3d 原子级组件
物理规律: Y 3d 自旋裂分能 ΔBE 严格等于 2.05 eV，3d5/2 与 3d3/2 严格遵守 3:2 (0.6667) 简并度面积比
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Y3+_main` | Y3+ 晶格态 (3d双峰) | `doublet_d` | 3d | 156.8 (156~157.5) | 1.35 (0.8~2.5) | split=2.05 (2~2.1) |
| `Y_OH` | Y-OH / 表面态 (3d双峰) | `doublet_d` | 3d | 157.9 (157.4~158.6) | 1.45 (0.8~2.5) | split=2.05 (2~2.1) |
| `Y0_metal` | Y0 金属态 (3d双峰) | `doublet_d` | 3d | 155.9 (155.2~156.4) | 1.15 (0.6~2) | split=2.05 (2~2.1) |

### Yb — Ytterbium (镱·4d)

默认分析区间 **175 ~ 205 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/yb.py - Yb (镱) 专属物理规范 (Yb 4d 模型, 裂分距 8.80 eV)
能区窗口: 175.0 ~ 205.0 eV
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Yb3+_main` | Yb3+ (Yb2O3 / 晶格态) | `doublet_d` | 4d | 185 (183.8~186.2) | 3.2 (1.6~5) | split=8.8 (8.5~9.1) |
| `Yb2+_main` | Yb2+ (二价还原态) | `doublet_d` | 4d | 181.5 (180.2~182.8) | 2.6 (1.4~4.2) | split=8.8 (8.5~9.1) |

### Zn — Zinc (锌·2p)

默认分析区间 **1016 ~ 1048 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/zn.py - Zn (锌) 专属物理规范
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Zn2+_main` | Zn2+ (ZnO / 晶格态) | `doublet_p_fe` | 2p | 1021.8 (1021~1022.6) | 1.65 (1~2.5) | split=23.1 (22.95~23.25); branching_ratio=0.5; ck_broadening=1.25 |
| `Zn0_metal` | Zn0 金属态 | `doublet_p_fe` | 2p | 1021.5 (1020.8~1022.2) | 1.4 (0.8~2.2) | split=23.1 (22.95~23.25); branching_ratio=0.5; ck_broadening=1.2 |

### Zr — Zirconium (锆·3d)

默认分析区间 **176 ~ 188 eV**；物种 2 个。

<details><summary>物理规范说明（迁移前 .py 模块文档串，原文保留）</summary>

```
xps_database/elements/zr.py - Zr (锆) 专属物理规范 (Zr 3d 裂分距 2.43 eV 模型)
```
</details>

| 物种 key | 显示名 | type | 谱线 | 峰位初值 (min~max) | FWHM 初值 (min~max) | 其他字段 |
|---|---|---|---|---|---|---|
| `Zr4+_main` | Zr4+ (ZrO2 晶格态) | `doublet_d` | 3d | 182.5 (181.8~183.2) | 1.4 (0.9~2.2) | split=2.43 (2.38~2.48) |
| `Zr0_metal` | Zr0 金属态 | `doublet_d` | 3d | 178.8 (178~179.6) | 1.1 (0.7~1.8) | split=2.43 (2.38~2.48) |

