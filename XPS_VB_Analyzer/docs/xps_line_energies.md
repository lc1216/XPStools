# XPS 芯能级结合能参考表（78 元素）

> 用途：把 `xps_database/data/elements/*.json` 里的物种（峰位初值已给定）映射到具体谱线（1s / 2p / 3d / 4d / 4f …）。
> 数据全部来自**一次来源**（NIST SRD 20 与其直接收录的 Handbook 文献），每条记录给出可直接回访的记录页 URL。
> 本文件为手工整理的参考表，与自动生成的 `docs/elements.md`（项目物种库）互相独立。

---

## 1. 说明与基准

### 1.1 唯一来源：NIST XPS Database (SRD 20) v5.0

本表**只**使用 NIST 标准参考数据库 20（X-ray Photoelectron Spectroscopy Database, Version 5.0）及其网页上直接给出的文献出处：

| 用途 | NIST 入口 | 说明 |
|---|---|---|
| 元素**主谱线**权威值（55 个元素） | <https://srdata.nist.gov/xps/Recommend> | "Recommended Elemental Reference Data"——经评估的推荐值，标注标准偏差 SD |
| 推荐值逐条明细（结合能、谱线、文献、DOI） | <https://srdata.nist.gov/xps/ElmRefPopup/R-{n}> | 例如 Fe 2p3/2 → `R-13` |
| 单元素全部收录记录（谱线 + 能量 + NIST 文献代码） | <https://srdata.nist.gov/xps/SpectralByElm/{El}> | 用于没有推荐值的元素 |
| NIST 引文展开 | <https://srdata.nist.gov/xps/SpectralByRef/{code}> | 例如 `Powe12`、`WRDM79` |
| 数据库整体引用 | Naumkin A.V., Kraut-Vass A., Gaarenstroom S.W., Powell C.J., *NIST XPS Database SRD 20 v5.0* (2023) | DOI: [10.18434/T4T88K](https://dx.doi.org/10.18434/T4T88K) |

推荐值的评估方法（NIST 原文）：*"Recommended binding energy based on an analysis of at least two independent measurements in four Handbooks. Where necessary, the binding-energy scale was recalibrated using reference values from the U.K. National Physical Laboratory."* 原始文献为 **Powell C.J., J. Electron Spectrosc. Relat. Phenom. 185, 1 (2012)**，DOI: [10.1016/j.elspec.2011.12.001](https://doi.org/10.1016/j.elspec.2011.12.001)。

NIST 数据库同时收录四本 Handbook 的测量值，因此 SRD 20 是 **Wagner et al. 1979 / PHI Handbook / Moulder & Chastain** 这些来源的权威汇总入口；本表中所有未走 `/Recommend` 的数值都直接来自 SRD 20 的收录记录，并给出该记录的 NIST 文献代码。

**未使用的来源**：本环境无法读取 PDF（`application/pdf` 被拒），因此 PHI Handbook 原书 PDF、CasaXPS 官方 PDF 手册均未直接用作文献来源；表中的 Handbook 数值是通过 NIST SRD 20 的收录与评估转引的。这一点在 §5 再次声明。

### 1.2 取分支约定

- 自旋轨道双峰统一取**低结合能分支**：2p → **2p3/2**、3d → **3d5/2**、4d → **4d5/2**、4f → **4f7/2**、4p → **4p3/2**、5p → **5p3/2**、5d → **5d5/2**、3p → **3p3/2**，并在 `branch` 字段注明。
- 单峰（1s、2s、3s、4s、5s）`branch` 直接写该谱线名。
- 若某元素的 s 轨道谱线未单列分支，则 `branch` = `1s` / `2s` / `3s` / `4s` / `5s` / `6s`。
- 双峰的高结合能分支（2p1/2、3d3/2、4f5/2 …）本表不作为主条目；需要时可在 §3 多谱线专节找到对应数值。

### 1.3 误差范围与数值精度

- `/Recommend` 的推荐值带 SD：本表中 55 个元素的推荐值 SD 为 **0.00 eV**（Ag、Au、Cu 三个校准线）或 **0.06 eV**（其余），另有少数为 0.4–1.1 eV（主要是 Auger 线，未采用）。
- 来自 `SpectralByElm` 的测量值：本表取**中位数**，并在 `n=` 标注参与统计的独立记录条数；同一谱线不同文献的离散度在 §3 与 §5 中列出（例如 Ar 2p3/2 为 240.30–242.20 eV，n=11）。
- 数值一律给到 **0.01 eV**（NIST 推荐值原样给出），实际可信度远低于此，Q1 量级 0.1–1 eV。
- 能量基准：NIST 统一归算到 Fermi 能级，并以 Au 4f7/2 = 84.00 eV、Ag 3d5/2 = 368.27 eV、Cu 2p3/2 = 932.67 eV、C 1s(烃) = 284.8 eV 为参考点（Seah, Gilmore & Beamson 1998 的修订值为 83.96 / 368.21 / 932.62 eV，NIST 未对旧数据重算）。

### 1.4 覆盖统计

| 项目 | 数量 |
|---|---|
| 目标元素 | 78 |
| 在 NIST `/Recommend` 中有**推荐主谱线** | 55 |
| 无推荐值、用 `SpectralByElm` 测量值补齐 | 19 |
| **完全未查到可用谱线**（本表记 `null`） | **4**（Br 3d、F 1s、Eu 3d、Gd 3d） |
| 与项目中"同名谱线的最小峰位"偏差 > 1.0 eV 的元素 | 见 §5.2 |

---

## 2. 主表（每元素 ≥1 条谱线）

`BE(eV)` 列即下游做"峰位 → 谱线"归属时应使用的参考值。`来源`列方括号内为 NIST 记录标识，均可在 <https://srdata.nist.gov/xps/> 前缀下直接打开。

| 元素 | line | BE (eV) | branch | 来源 | notes |
|---|---|---|---|---|---|
| Ag | 3d | 368.22 | 3d5/2 | NIST rec R-27（Powell 2012, DOI 10.1016/j.elspec.2011.12.001） | 校准线，SD 0.00 |
| Al | 2p | 72.84 | 2p3/2 | NIST rec R-4 | SD 0.06 |
| Ar | 2p | 241.50 | 2p3/2 | NIST SRD 20 实测（n=11，refs CiHa74/JJH80/KiWi75z/Tayl78），记录 27060、27061 | 无推荐值；240.30–242.20 eV |
| As | 3d | 41.62 | 3d5/2 | NIST rec R-19 | SD 0.06 |
| Au | 4f | 83.95 | 4f7/2 | NIST rec R-51 | 校准线，SD 0.00 |
| B | 1s | 187.30 | 1s | NIST SRD 20 实测（n=5，186.40–188.40），记录 5374、5376 | 无推荐值；单质 B 取区间高端 |
| Ba | 3d | 780.20 | 3d5/2 | NIST SRD 20 实测（n=4，779.30–780.72），记录 28297、28311 | 无推荐值 |
| Be | 1s | 111.82 | 1s | NIST rec R-1 | SD 0.06 |
| Bi | 4f | 156.93 | 4f7/2 | NIST rec R-55 | SD 0.06 |
| Br | 3d | **null** | 3d5/2 | 未查到（见 §5.1） | NIST 无 Br 3d 可用值 |
| C | 1s | 284.40 | 1s | NIST rec R-2 | SD 0.06；NIST 用 284.8 eV 作荷电参考 |
| Ca | 2p | 346.57 | 2p3/2 | NIST rec R-7 | SD 0.06；SRD 20 中位数 345.90（n=3），见 §5.2 |
| Cd | 3d | 405.11 | 3d5/2 | NIST rec R-28 | SD 0.06 |
| Ce | 4d | 111.20 | 4d5/2 | NIST SRD 20 实测（n=1，ref NIS72），记录 30519 | 无推荐值；4d 为强多重态，BE 意义有限，另见 §3 |
| Cl | 2p | 198.30 | 2p3/2 | NIST SRD 20 实测（n=1，ref TPPF90），记录 27254 | 无推荐值；仅 1 条记录 |
| Co | 2p | 778.30 | 2p3/2 | NIST rec R-14 | SD 0.06 |
| Cr | 2p | 574.31 | 2p3/2 | NIST rec R-11 | SD 0.06 |
| Cs | 3d | 726.15 | 3d5/2 | NIST SRD 20 实测（n=2，726.00–726.30），记录 28380、28385 | 无推荐值 |
| Cu | 2p | 932.62 | 2p3/2 | NIST rec R-16 | 校准线，SD 0.00 |
| Dy | 4d | 152.32 | 4d | NIST rec R-38 | SD 0.06；4d 多重态 |
| Er | 4d | 167.25 | 4d | NIST rec R-40 | SD 0.06；4d 多重态 |
| Eu | 3d | **null** | 3d5/2 | 未查到（见 §5.1） | NIST 仅 4d/4p，无 3d |
| F | 1s | **null** | 1s | 未查到（见 §5.1） | NIST 对元素 F 只有化合物 KLL |
| Fe | 2p | 706.81 | 2p3/2 | NIST rec R-13 | SD 0.06 |
| Ga | 2p | 1117.00 | 2p3/2 | NIST SRD 20 实测（n=5，1116.50–1118.10），记录 68490、25931 | 无推荐值；另有 3d 见 §3 |
| Gd | 3d | **null** | 3d5/2 | 未查到（见 §5.1） | NIST 仅 4d，无 3d |
| Ge | 3d | 29.36 | 3d5/2 | NIST rec R-18 | SD 0.06 |
| Hf | 4f | 14.28 | 4f7/2 | NIST rec R-44 | SD 0.06 |
| Hg | 4f | 99.82 | 4f7/2 | NIST rec R-52 | SD 0.06 |
| Ho | 4d | 159.56 | 4d | NIST rec R-39 | SD 0.06；4d 多重态 |
| I | 3d | 619.90 | 3d5/2 | NIST SRD 20 实测（n=3，619.90–620.80），记录 28729、28782 | 无推荐值 |
| In | 3d | 443.84 | 3d5/2 | NIST rec R-29 | SD 0.06 |
| Ir | 4f | 60.81 | 4f7/2 | NIST rec R-49 | SD 0.06 |
| K | 2p | 294.70 | 2p3/2 | NIST SRD 20 实测（n=1，ref PeKa77），记录 26413 | 无推荐值；仅 1 条记录 |
| La | 3d | 835.90 | 3d5/2 | NIST SRD 20 实测（n=2，835.90），记录 28756、28773 | 无推荐值；4d 见 §3 |
| Li | 1s | 54.90 | 1s | NIST SRD 20 实测（n=5，54.60–55.35），记录 1781、21797 | 无推荐值 |
| Lu | 4f | 7.16 | 4f7/2 | NIST rec R-43 | SD 0.06；另有 4d（§3） |
| Mg | 2p | 49.76 | 2p3/2 | NIST rec R-3 | SD 0.06 |
| Mn | 2p | 638.85 | 2p3/2 | NIST rec R-12 | SD 0.06 |
| Mo | 3d | 227.92 | 3d5/2 | NIST rec R-23 | SD 0.06 |
| N | 1s | 399.10 | 1s | NIST SRD 20 实测（n=6，398.00–399.90，ref ZBLP88），记录 5534、5535 | 无推荐值；该样本全为氮化物/硝酸盐，见 §5.2 |
| Na | 1s | 1071.58 | 1s | NIST SRD 20 实测（n=4，1070.80–1071.80），记录 21910、21931 | 无推荐值；Na 2s 见 §3 |
| Nb | 3d | 202.31 | 3d5/2 | NIST rec R-22 | SD 0.06 |
| Nd | 3d | 980.85 | 3d5/2 | NIST rec R-34 | SD 0.06 |
| Ni | 2p | 852.68 | 2p3/2 | NIST rec R-15 | SD 0.06 |
| O | 1s | 531.40 | 1s | NIST SRD 20 实测（n=13，531.20–533.00），记录 2168、20732 | 无推荐值；O 2s 见 §3 |
| Os | 4f | 50.66 | 4f7/2 | NIST rec R-48 | SD 0.06 |
| P | 2p | 129.98 | 2p3/2 | NIST rec R-6 | SD 0.06 |
| Pb | 4f | 136.82 | 4f7/2 | NIST rec R-54 | SD 0.06 |
| Pd | 3d | 335.08 | 3d5/2 | NIST rec R-26 | SD 0.06 |
| Pr | 3d | 931.84 | 3d5/2 | NIST rec R-33 | SD 0.06 |
| Pt | 4f | 71.09 | 4f7/2 | NIST rec R-50 | SD 0.06 |
| Rb | 3d | 112.00 | 3d5/2 | NIST SRD 20 实测（n=1，ref EbSi79），记录 29220 | 无推荐值；仅 1 条记录 |
| Re | 4f | 40.31 | 4f7/2 | NIST rec R-47 | SD 0.06 |
| Rh | 3d | 307.16 | 3d5/2 | NIST rec R-25 | SD 0.06 |
| Ru | 3d | 280.04 | 3d5/2 | NIST rec R-24 | SD 0.06 |
| S | 2p | 164.05 | 2p3/2 | NIST SRD 20 实测（n=12，162.90–164.80，refs Brio80 等），记录 25086、25087 | 无推荐值；S 2p 合计线中位数 163.80（n=2），见 §3 |
| Sb | 3d | 528.21 | 3d5/2 | NIST rec R-31 | SD 0.06；另有 4d（§3） |
| Sc | 2p | 398.49 | 2p3/2 | NIST rec R-8 | SD 0.06 |
| Se | 3d | 55.50 | 3d5/2 | NIST SRD 20 实测（n=9，54.70–56.70），记录 27873、27875 | 无推荐值 |
| Si | 2p | 99.31 | 2p3/2 | NIST rec R-5 | SD 0.06；Si 2s 未独立核实（§5.1） |
| Sm | 3d | 1081.20 | 3d5/2 | NIST SRD 20 实测（n=1，ref DKMB76），记录 29237 | 无推荐值；仅 1 条记录 |
| Sn | 3d | 484.94 | 3d5/2 | NIST rec R-30 | SD 0.06；Sn 4d 见 §3 |
| Sr | 3d | 134.20 | 3d5/2 | NIST SRD 20 实测（n=3，132.10–134.40），记录 67653、29311 | 无推荐值；离散度 2.3 eV，见 §5.2 |
| Ta | 4f | 21.80 | 4f7/2 | NIST rec R-45 | SD 0.06 |
| Tb | 4d | 145.98 | 4d | NIST rec R-37 | SD 0.06；4d 多重态 |
| Te | 3d | 572.99 | 3d5/2 | NIST rec R-32 | SD 0.06 |
| Th | 4f | 333.10 | 4f7/2 | NIST SRD 20 实测（n=5，333.10–333.80），记录 1813、31545 | 无推荐值；Th 4f 与项目用的 5d/6s 不同壳层 |
| Ti | 2p | 453.94 | 2p3/2 | NIST rec R-9 | SD 0.06 |
| Tl | 4f | 117.70 | 4f7/2 | NIST rec R-53 | SD 0.06 |
| Tm | 4d | 175.36 | 4d | NIST rec R-41 | SD 0.06；4d 多重态 |
| U | 4f | 377.40 | 4f7/2 | NIST SRD 20 实测（n=7，376.50–380.20），记录 48821、41348 | 无推荐值；离散度 3.7 eV，见 §5.2 |
| V | 2p | 512.16 | 2p3/2 | NIST rec R-10 | SD 0.06 |
| W | 4f | 31.34 | 4f7/2 | NIST rec R-46 | SD 0.06 |
| Y | 3d | 155.87 | 3d5/2 | NIST rec R-20 | SD 0.06 |
| Yb | 4d | 182.37 | 4d | NIST rec R-42 | SD 0.06；4d 多重态 |
| Zn | 2p | 1021.76 | 2p3/2 | NIST rec R-17 | SD 0.06 |
| Zr | 3d | 178.75 | 3d5/2 | NIST rec R-21 | SD 0.06 |

> `NIST rec R-n` = `/Recommend` 推荐值，明细页 <https://srdata.nist.gov/xps/ElmRefPopup/R-n>，原始文献一律为 Powell (2012)。
> `NIST SRD 20 实测` = `/SpectralByElm/{El}` 收录的独立测量记录，方括号外的 n 为参与取中位数的记录条数，"记录 xxx"为该条记录的 `/XPSSummaryPage/xxx` 编号。

---

## 3. 多谱线元素专节

同一元素在常规分析中另可测的谱线。数值取自 `SpectralByElm` 的元素记录（中位数，n = 独立记录条数）；`基准(项目)`列为 `xps_database` 中同名谱线物种的最小峰位初值，仅用于交叉核对。

| 元素 | 额外谱线 | BE (eV) | branch | n | 来源 | 基准(项目) | 说明 |
|---|---|---|---|---|---|---|---|
| Ag | M4N45N45 | 357.88 | M4N45N45（Auger 动能） | – | NIST rec R-94（SD 0.00） | – | Auger 线；Auger 参数 AP-3d5/2,M4N45N45 = 726.10 eV（R-155） |
| Ag | 3d3/2 | – | 3d3/2 | – | 未取到绝对结合能；NIST 双峰裂分 DS-3d = 6.00–6.10 eV（`/SpectralByElm/Ag`，refs Asam76/Scho73/NyMa80/FKWF77） | – | 可由 368.22 + 6.0 ≈ 374.2 估算，但本表不给推算值 |
| Ar | LMM | 211.00 / 212.80 | L3M23M23(1D) / (3P)（Auger 动能） | 1 | NIST SRD 20 实测（ref ZeMa79），`/SpectralByElm/Ar` | – | Ar 的 LMM 常与 Ar 2p 同谱出现；另有 DS-2p = 2.20 eV（WRDM79） |
| As | 3p | 140.50 | 3p3/2 | 7 | NIST SRD 20 实测 | – | 与 As 3d 同时可测 |
| Ba | 4d | 90.15 / 92.80 | 4d5/2 / 4d3/2 | 5 / 3 | NIST SRD 20 实测 | – | Ba 4d 在 88–93 eV |
| Ca | 2p1/2 | 348.60 | 2p1/2 | 1 | NIST SRD 20 实测 | 350.1（同 split 3.55） | 与 2p3/2 配对 |
| Ce | 3d | 883.90 | 3d5/2 | 3 | NIST SRD 20 实测（PKHL80/SOS82/ScOs82） | 880.6–898.2（v/u 多重态） | Ce 3d 为 v/u 多峰组，单一 BE 不足以描述 |
| Ce | 4d | 111.20 | 4d5/2 | 1 | NIST SRD 20 实测（NIS72） | 108.5–122.2 | 4d 亦为多重态 |
| Co | 3p | 59.00 | 3p3/2 | 4 | NIST SRD 20 实测 | – | Co 3p 可作 2p 的补充 |
| Cr | 3p | 42.40 | 3p | 7 | NIST SRD 20 实测 | – | 另有 3s = 74.40（n=3）、2s = 696.20（n=2） |
| Cs | 4d | 77.40 | 4d5/2 | 2 | NIST SRD 20 实测 | – | Cs 4d 在 77 eV |
| Cu | 3p | 75.10 | 3p3/2 | 2 | NIST SRD 20 实测 | – | Cu 3p/3s 与 LMM 常用于区分 Cu(0)/Cu(I)/Cu(II) |
| Cu | LMM | 918.69 | L3M45M45(1G) | – | NIST rec R-74 | – | 动力学能；Auger 参数 AP-2p3/2,LMM = 1851.3（R-138） |
| Fe | 3p | 52.90 | 3p | 10 | NIST SRD 20 实测 | – | 另有 3s = 90.80（n=1） |
| Ga | 3d | 18.80 | 3d5/2 | 2 | NIST SRD 20 实测 | – | 另有 3p3/2 = 104.30（n=3） |
| Gd | 4d | 140.34 | 4d | 1 | NIST rec R-36 | 142.5 | 4d 多重态；n=1 的 141.55（4d5/2）见 §5.2 |
| Ge | 3s / 3p | – | – | – | 未独立核实 | – | 化合物面板被配体线污染，已丢弃（§5.3） |
| In | 4d | – | 4d5/2 | – | 未独立核实（化合物面板污染） | 项目未给 4d | In 4d 常规在 ~17 eV，本表未取到可信 NIST 值 |
| K | 2s | 379.20 | 2s | 1 | NIST SRD 20 实测 | – | 另有 3p = 18.70、3s = 34.70 |
| La | 4d | 103.85 | 4d5/2 | 2 | NIST SRD 20 实测 | – | La 4d 与 3d 均可测 |
| Lu | 4d | 196.30 | 4d5/2 | 3 | NIST SRD 20 实测 | 195.0（项目 4d5/2 基准） | 与 4f = 7.16 配合 |
| Mg | 2s | – | 2s | – | 未独立核实（仅化合物面板） | – | Mg 2s 常规 ~88.6 eV |
| Mn | 3p | 47.40 | 3p | 2 | NIST SRD 20 实测 | – | Mn 3s 裂分常用于价态判定，本表未取到 n≥2 值 |
| Mo | 4p | 35.50 | 4p3/2 | 1 | NIST SRD 20 实测 | – | 另有 4s = 63.20（n=1） |
| N | 1s,sat | – | – | – | 未独立核实 | – | N 的卫星线未在抓取页出现 |
| Na | 2s | 63.64 | 2s | 4 | NIST SRD 20 实测 | – | 另有 2p = 30.51（n=4） |
| Nb | 3p | 360.60 | 3p3/2 | 4 | NIST SRD 20 实测 | – | 另有 3s = 466.95（n=2） |
| Ni | 3p | 65.69 | 3p3/2 | 2 | NIST SRD 20 实测 | – | 另有 3p,sat = 74.70（n=4） |
| O | 2s | 28.30 | 2s | 1 | NIST SRD 20 实测（RaDe91） | – | O 2s 常与金属 3d/4f 区重叠 |
| P | 2s | 187.90 | 2s | 4 | NIST SRD 20 实测 | 190.0 | 偏差 2.1 eV，见 §5.2 |
| Pb | 4f5/2 | 141.80 | 4f5/2 | 1 | NIST SRD 20 实测 | – | 与 4f7/2 配对 |
| Pd | 4p | 51.40 | 4p3/2 | 1 | NIST SRD 20 实测 | – | 另有 4s = 87.55（n=2） |
| Rb | 3p | 239.10 | 3p3/2 | 1 | NIST SRD 20 实测 | – | 另有 3s = 326.70 |
| Re | 4p | 445.90 | 4p3/2 | 2 | NIST SRD 20 实测 | – | 另有 4d5/2 = 260.30（n=2）、5p3/2 = 32.50 |
| Ru | 3p | 461.60 | 3p3/2 | 1 | NIST SRD 20 实测 | – | 另有 4p3/2 = 43.30、4s = 75.10 |
| S | 2s | 229.20 | 2s | 1 | NIST SRD 20 实测（TIWB72） | – | S 2s 是 2p 的常用补充 |
| S | 2p（合计线） | 163.80 | 2p（未分辨） | 2 | NIST SRD 20 实测 | 161.4–169.8 | 与 2p3/2 中位数 164.05 差异 0.25 eV |
| Sb | 4d | 32.57 | 4d | 1 | NIST SRD 20 实测 | 33.8 | 偏差 1.2 eV；Sb 4d 常与 O 2s 重叠 |
| Sc | 3p | 29.20 | 3p | 1 | NIST SRD 20 实测 | – | 另有 3s = 52.40、2s = 498.50 |
| Se | 3p | – | – | – | 未独立核实 | – | 只取到 2p3/2 = 1434.60（n=1）与 4s = 14.65（n=2） |
| Si | 2s | – | 2s | – | 未独立核实（§5.1） | 153.2 | NIST 元素面板未含 Si 2s |
| Sn | 4d | – | 4d5/2 | – | 未独立核实（化合物面板污染） | 项目未给 4d | Sn 4d 常规 ~24 eV |
| Sr | 3p | 267.90 | 3p3/2 | 3 | NIST SRD 20 实测 | – | 另有 4s = 38.05（n=2）、4p = 19.90（n=2） |
| Ta | 4d | 226.30 | 4d5/2 | 1 | NIST SRD 20 实测 | – | 另有 4p3/2 = 400.90 |
| Ti | 3p | – | 3p | – | 未独立核实（仅 1 条） | – | 抓到的 3p = 32.50 仅 n=1，且与 Ti 3p 常规 ~32.5 eV 一致 |
| Tl | 5d | 12.39 | 5d5/2 | 4 | NIST SRD 20 实测 | – | Tl 5d 在 12 eV 附近 |
| U | 4d | 736.55 | 4d5/2 | 4 | NIST SRD 20 实测 | – | 另有 6p3/2 = 16.90（n=1） |
| U | 4f5/2 | 388.40 | 4f5/2 | 1 | NIST SRD 20 实测（WCSW87） | – | 与 4f7/2 配对 |
| V | 3p | 37.20 | 3p | 1 | NIST SRD 20 实测 | – | 另有 3s = 66.20、2s = 626.80 |
| W | 4p | 423.70 | 4p3/2 | 1 | NIST SRD 20 实测 | – | 另有 4s = 594.30 |
| Y | 3p | 299.30 | 3p3/2 | 1 | NIST SRD 20 实测 | – | Y 3d 为项目主用谱线 |
| Zr | 3p | 329.80 | 3p3/2 | 2 | NIST SRD 20 实测 | – | 另有 3s = 430.25（n=2）、4p = 27.50 |

---

## 4. 来源清单

| 编号 | 完整引用 | URL / DOI |
|---|---|---|
| S1 | Naumkin A.V., Kraut-Vass A., Gaarenstroom S.W., Powell C.J., *NIST X-ray Photoelectron Spectroscopy Database*, NIST Standard Reference Database 20, Version 5.0 (2023) | <https://srdata.nist.gov/xps/> · DOI [10.18434/T4T88K](https://dx.doi.org/10.18434/T4T88K) |
| S2 | Powell C.J., *J. Electron Spectrosc. Relat. Phenom.* **185**, 1 (2012) —— NIST "Recommended Elemental Reference Data"的评估来源 | DOI [10.1016/j.elspec.2011.12.001](https://doi.org/10.1016/j.elspec.2011.12.001) · 表：<https://srdata.nist.gov/xps/Recommend> |
| S3 | Seah M.P., Gilmore I.S., Beamson G., *Surf. Interface Anal.* **26**, 642 (1998) —— Au 4f7/2 = 83.96、Ag 3d5/2 = 368.21、Cu 2p3/2 = 932.62 eV 校准值 | DOI [10.1002/(SICI)1096-9918(199808)26:9<642::AID-SIA408>3.0.CO;2-3](https://doi.org/10.1002/(SICI)1096-9918(199808)26:9%3C642::AID-SIA408%3E3.0.CO;2-3) |
| S4 | Wagner C.D., Riggs W.M., Davis L.E., Moulder J.F., Muilenberg G.E., *Handbook of X-Ray Photoelectron Spectroscopy*, Perkin-Elmer Corp., Physical Electronics Division (1979) —— 经 NIST SRD 20 收录（数据库引文代码 `WRDM79`） | <https://srdata.nist.gov/xps/SpectralByRef/WRDM79> |
| S5 | Moulder J.F., Stickle W.F., Sobol P.E., Bomben K.D., *Handbook of X-ray Photoelectron Spectroscopy*（PHI Handbook）—— 经 NIST SRD 20 收录（作为 S2 评估所依据的四本 Handbook 之一） | <https://srdata.nist.gov/xps/Recommend> |
| S6 | Powell C.J., *J. Electron Spectrosc. Relat. Phenom.* **182**, 11 (2010) —— NIST SRD 20 引文代码 `Powe10` | DOI [10.1016/j.elspec.2010.05.002](https://doi.org/10.1016/j.elspec.2010.05.002) · <https://srdata.nist.gov/xps/SpectralByRef/Powe10> |
| S7 | 单条测量的原始文献（仅在 §2/§3 中作为次要佐证出现，逐条已给 NIST 引文代码与记录页）：`CiHa74` Citrin & Hamann, *Phys. Rev. B* **10**, 4948 (1974)；`KiWi75z` Kim & Winograd, *Chem. Phys. Lett.* **30**, 91 (1975)；`JJH80` Joyner, Johnson & Hercules, *J. Am. Chem. Soc.* **102**, 1910 (1980)；`Tayl78` Taylor, *Appl. Surf. Sci.* **1**, 506 (1978)；`Brio80` Brion, *Appl. Surf. Sci.* **5**, 133 (1980)；`TPPF90` Terreros et al., *Surf. Interface Anal.* **15**, 279 (1990)；`ZeMa79` Zehner & Madden, *J. Vac. Sci. Technol.* **16**, 562 (1979)；`FBWF74` Fuggle et al., *J. Phys. F* **4**, 335 (1974)；`ACCT74` Allen et al., *J. Chem. Soc. Dalton Trans.* 1296 (1974)；`ChGr72` Chadwick & Graham, *Nature* **237**, 127 (1972)；`HoTh79` Howng & Thorn, *Chem. Phys. Lett.* **62**, 57 (1979)；`MCSS82` McLean et al., *Phys. Rev. B* **25**, 8 (1982)；`WCSW87` Winer et al., *Surf. Sci.* **183**, 67 (1987)；`ScLa81` Schneider & Laubschat, *Phys. Rev. B* **23**, 997 (1981) | 各条 `/SpectralByRef/{code}` 与 `/XPSSummaryPage/{id}` |

---

## 5. 未能查到 / 存在冲突

### 5.1 完全未查到可用谱线（`null`）

| 元素 | 需要的谱线 | 结论 | 依据 |
|---|---|---|---|
| Br | 3d5/2 | **未查到**。NIST `/Recommend` 无 Br 记录；`SpectralByElm/Br` 首页 30 行里出现的都是 LiBr/NaBr/KBr/KBrO3 等**化合物记录**，其能量列被化合物名占据（数值 2.00–4.00 eV 量级，属列错位，见 §5.3），未出现 Br 3d 的绝对结合能（共 305 条记录分 11 页，分页限制见 §5.3） | <https://srdata.nist.gov/xps/SpectralByElm/Br> |
| F | 1s | **未查到**。NIST 对元素 F 只收录化合物中的 **KLL Auger 线**（如 NaBF4 652.80 eV、LaF3 658.00 eV），**没有 F 1s 光电子线**；`SpectralByElm/F` 的元素面板为空（368 条全在化合物面板） | <https://srdata.nist.gov/xps/SpectralByElm/F> |
| Eu | 3d5/2 | **未查到**。NIST 对 Eu 只收录 4d（推荐值 128.16 eV，R-35）与 4p3/2、5p3/2，**没有 3d** | <https://srdata.nist.gov/xps/SpectralByElm/Eu> |
| Gd | 3d5/2 | **未查到**。NIST 对 Gd 只收录 4d（推荐值 140.34 eV，R-36）与 4f、4p3/2、5p3/2，**没有 3d** | <https://srdata.nist.gov/xps/SpectralByElm/Gd> |

> 这 4 项**不用推算值顶替**，在交付 JSON 中标为 `null` 并给出原因。

### 5.2 数值冲突与疑点（未解决，如实列出）

1. **Ca 2p3/2**：NIST 推荐值 **346.57 eV**（R-7，SD 0.06）；同一数据库 `SpectralByElm/Ca` 元素面板的中位数为 **345.90 eV**（n=3）。两者差 **0.67 eV**，本表采用推荐值并保留此差异。
2. **Sr 3d5/2**：NIST 元素面板 n=3，范围 **132.10–134.40 eV**（离散 2.3 eV），中位数 134.20。离散过大说明文献间荷电校正不一致；项目基准为 131.5（Sr0）/133.6（Sr2+），本表数值仅供量级参照。
3. **U 4f7/2**：元素面板 n=7，范围 **376.50–380.20 eV**（离散 3.7 eV）；中位数 377.40，与项目 377–382（U4+/U6+）区间一致，但单一参考值的可靠性有限。
4. **P 2s**：NIST 元素面板中位数 **187.90 eV**（n=4），项目物种 `P_2s` 初值 **190.0 eV**，差 2.1 eV；本表保留 NIST 值并标注该差异。
5. **Sb 4d**：NIST 仅 1 条 **32.57 eV**，项目 `Sb_4d` 初值 33.8 eV，差 1.2 eV（Sb 4d 常与 O 2s 重叠，峰位归属本身有争议）。
6. **N 1s**：NIST 抓取页（≤30 行）中 6 条 1s 记录全部来自 `ZBLP88`，数值 398.00–399.90 eV，样本偏向氮化物/硝酸盐，不代表 N2/有机物；项目 `N_*` 物种跨 396.8–407.0 eV，本表数值仅供参考框架。
7. **S 2p 分支**：合计线 2p 中位数 **163.80 eV**（n=2）与 2p3/2 中位数 **164.05 eV**（n=12）相差 0.25 eV；元素硫单质在 SRD 20 中另有 163.6–164.2 eV 的多条记录，均落在该区间内。
8. **C 1s**：推荐值 284.40 eV（R-2）以烃类 284.8 eV 为荷电参考；两者差 0.4 eV 属荷电校正约定差异，不是数据冲突。
9. **Gd 4d**：推荐值 140.34 eV（R-36，n=1）与元素面板另一条 4d5/2 = 141.55 eV（n=2，PLA91/TeLe79）差 1.2 eV；4d 为多重态，"单一 BE"本身意义有限。
10. **Ce 4d / Dy–Yb 4d**：NIST 明确说明稀土 4d 存在多重态终态，"无法确定有意义的结合能"（库内标注 *ambiguous multiplet*）；表中 4d 数值应按多重态质心理解，不宜作为单一峰位拟合初值。

### 5.3 数据卫生与已知限制（必读）

1. **分页限制**：NIST 的 Radzen 数据表对每个面板只服务**首页 30 行**，翻页由 Blazor circuit 驱动，`?page=`、`?$skip=`、`?PageNumber=` 等 GET 参数与 POST 目标均无效。因此 Br（305 条）、F（368 条）、O（3569 条化合物）、S（2072 条）等大元素只能看到首页记录。这直接导致 §5.1 中 Br 3d、F 1s 缺失。
2. **化合物面板的配体谱线污染**：`/SpectralByElm/{El}` 的 "Compound Containing Element" 面板列出的是"含该元素的化合物中**任意元素**的谱线"，配体线会被归到主元素名下。例如 Si 的行里出现 **23.0 eV**（配体 O 2s 量级，Si 2s 实为 ~153 eV）、Ge 的行里出现 **2362.4 eV**（该行实为 Auger 参数 `AP-2p3/2,L3M45M45(1G)`，不是 Ge 2p3/2 结合能，Ge 2p3/2 实为 ~1217 eV）。
   **处理方式**：本表对 `SpectralByElm` 的行做了两道过滤——(a) 只接受形如 `1s/2p/2p3/2/3d/3d5/2/4f7/2` 的合法谱线标记（丢弃 AP-/DS-/CS-/SS-/Auger 等非光电子线行）；(b) 只使用**元素面板**（Element Only）的行，化合物面板行仅用于 §2/§3 中明确注明"元素面板"者。
   **丢弃计数（可复核）**：78 个元素的抓取页共 **3880 行**。其中含合法光电子谱线标记（`1s`/`2p`/`2p3/2`/`3d5/2`/`4f7/2` 等）的仅 **726 行**；其余 3154 行被丢弃（含 598 行 AP-/DS-/CS-/SA- 参数行、285 行 Auger 线，以及大批谱线列被化学式或化合物名占据的行）。在这 3154 行中，**谱线列是化学式且 |E| < 100 eV** 的有 **2585 行**——这是配体线或列错位的可靠标记；其中 Si 的 `23.0 eV` 类 30 行、Ge 的 `3.0 eV` 类 23 行是最典型的两类（Na、Pb、Bi、U、Au 各 40 余行）。**凡被丢弃的行均未进入 §2/§3 的任何数值。**
3. **推荐值 vs 测量值的取舍**：有推荐值时一律用推荐值（`/Recommend`），因为它是 NIST 对多本 Handbook 评估后的结果；没有推荐值时才退回测量中位数，并在表中以"无推荐值"标注。
4. **PDF 不可读**：本执行环境拒绝 `application/pdf`，故 **PHI Handbook（Moulder & Chastain）原书、CasaXPS 官方 PDF 手册、Wagner 1979 原书**均未能作为直接文献来源使用；相关数值均通过 NIST SRD 20 的收录转引，并给出 NIST 引文代码供回查。

---

## 6. 机器可读数据（与上表一致）

本节给出与 §2/§3 一致的结构化数据，便于 `xps_database` 直接读取；JSON 版本同时出现在交付说明中。

```json
{
  "lines": {
    "Ag": [{"line": "3d", "be": 368.22, "branch": "3d5/2", "source": "NIST_SRD20_R-27"}],
    "Al": [{"line": "2p", "be": 72.84, "branch": "2p3/2", "source": "NIST_SRD20_R-4"}],
    "Ar": [{"line": "2p", "be": 241.5, "branch": "2p3/2", "source": "NIST_SRD20_SpectralByElm_Ar"}],
    "As": [{"line": "3d", "be": 41.62, "branch": "3d5/2", "source": "NIST_SRD20_R-19"}],
    "Au": [{"line": "4f", "be": 83.95, "branch": "4f7/2", "source": "NIST_SRD20_R-51"}],
    "B":  [{"line": "1s", "be": 187.3, "branch": "1s", "source": "NIST_SRD20_SpectralByElm_B"}],
    "Ba": [{"line": "3d", "be": 780.2, "branch": "3d5/2", "source": "NIST_SRD20_SpectralByElm_Ba"}],
    "Be": [{"line": "1s", "be": 111.82, "branch": "1s", "source": "NIST_SRD20_R-1"}],
    "Bi": [{"line": "4f", "be": 156.93, "branch": "4f7/2", "source": "NIST_SRD20_R-55"}],
    "Br": [{"line": "3d", "be": null, "branch": "3d5/2", "source": null, "unresolved": "NIST 无 Br 3d 可用值（分页/收录限制）"}],
    "C":  [{"line": "1s", "be": 284.4, "branch": "1s", "source": "NIST_SRD20_R-2"}],
    "Ca": [{"line": "2p", "be": 346.57, "branch": "2p3/2", "source": "NIST_SRD20_R-7", "note": "SpectralByElm 中位数 345.90 (n=3)"}],
    "Cd": [{"line": "3d", "be": 405.11, "branch": "3d5/2", "source": "NIST_SRD20_R-28"}],
    "Ce": [{"line": "4d", "be": 111.2, "branch": "4d5/2", "source": "NIST_SRD20_SpectralByElm_Ce", "note": "4d 多重态"}],
    "Cl": [{"line": "2p", "be": 198.3, "branch": "2p3/2", "source": "NIST_SRD20_SpectralByElm_Cl"}],
    "Co": [{"line": "2p", "be": 778.3, "branch": "2p3/2", "source": "NIST_SRD20_R-14"}],
    "Cr": [{"line": "2p", "be": 574.31, "branch": "2p3/2", "source": "NIST_SRD20_R-11"}],
    "Cs": [{"line": "3d", "be": 726.15, "branch": "3d5/2", "source": "NIST_SRD20_SpectralByElm_Cs"}],
    "Cu": [{"line": "2p", "be": 932.62, "branch": "2p3/2", "source": "NIST_SRD20_R-16"}],
    "Dy": [{"line": "4d", "be": 152.32, "branch": "4d", "source": "NIST_SRD20_R-38"}],
    "Er": [{"line": "4d", "be": 167.25, "branch": "4d", "source": "NIST_SRD20_R-40"}],
    "Eu": [{"line": "3d", "be": null, "branch": "3d5/2", "source": null, "unresolved": "NIST 仅收录 Eu 4d，无 3d"}],
    "F":  [{"line": "1s", "be": null, "branch": "1s", "source": null, "unresolved": "NIST 对元素 F 只有化合物 KLL，无 F 1s"}],
    "Fe": [{"line": "2p", "be": 706.81, "branch": "2p3/2", "source": "NIST_SRD20_R-13"}],
    "Ga": [{"line": "2p", "be": 1117.0, "branch": "2p3/2", "source": "NIST_SRD20_SpectralByElm_Ga"}],
    "Gd": [{"line": "3d", "be": null, "branch": "3d5/2", "source": null, "unresolved": "NIST 仅收录 Gd 4d，无 3d"}],
    "Ge": [{"line": "3d", "be": 29.36, "branch": "3d5/2", "source": "NIST_SRD20_R-18"}],
    "Hf": [{"line": "4f", "be": 14.28, "branch": "4f7/2", "source": "NIST_SRD20_R-44"}],
    "Hg": [{"line": "4f", "be": 99.82, "branch": "4f7/2", "source": "NIST_SRD20_R-52"}],
    "Ho": [{"line": "4d", "be": 159.56, "branch": "4d", "source": "NIST_SRD20_R-39"}],
    "I":  [{"line": "3d", "be": 619.9, "branch": "3d5/2", "source": "NIST_SRD20_SpectralByElm_I"}],
    "In": [{"line": "3d", "be": 443.84, "branch": "3d5/2", "source": "NIST_SRD20_R-29"}],
    "Ir": [{"line": "4f", "be": 60.81, "branch": "4f7/2", "source": "NIST_SRD20_R-49"}],
    "K":  [{"line": "2p", "be": 294.7, "branch": "2p3/2", "source": "NIST_SRD20_SpectralByElm_K"}],
    "La": [{"line": "3d", "be": 835.9, "branch": "3d5/2", "source": "NIST_SRD20_SpectralByElm_La"}],
    "Li": [{"line": "1s", "be": 54.9, "branch": "1s", "source": "NIST_SRD20_SpectralByElm_Li"}],
    "Lu": [{"line": "4f", "be": 7.16, "branch": "4f7/2", "source": "NIST_SRD20_R-43"}],
    "Mg": [{"line": "2p", "be": 49.76, "branch": "2p3/2", "source": "NIST_SRD20_R-3"}],
    "Mn": [{"line": "2p", "be": 638.85, "branch": "2p3/2", "source": "NIST_SRD20_R-12"}],
    "Mo": [{"line": "3d", "be": 227.92, "branch": "3d5/2", "source": "NIST_SRD20_R-23"}],
    "N":  [{"line": "1s", "be": 399.1, "branch": "1s", "source": "NIST_SRD20_SpectralByElm_N"}],
    "Na": [{"line": "1s", "be": 1071.58, "branch": "1s", "source": "NIST_SRD20_SpectralByElm_Na"}],
    "Nb": [{"line": "3d", "be": 202.31, "branch": "3d5/2", "source": "NIST_SRD20_R-22"}],
    "Nd": [{"line": "3d", "be": 980.85, "branch": "3d5/2", "source": "NIST_SRD20_R-34"}],
    "Ni": [{"line": "2p", "be": 852.68, "branch": "2p3/2", "source": "NIST_SRD20_R-15"}],
    "O":  [{"line": "1s", "be": 531.4, "branch": "1s", "source": "NIST_SRD20_SpectralByElm_O"}],
    "Os": [{"line": "4f", "be": 50.66, "branch": "4f7/2", "source": "NIST_SRD20_R-48"}],
    "P":  [{"line": "2p", "be": 129.98, "branch": "2p3/2", "source": "NIST_SRD20_R-6"}],
    "Pb": [{"line": "4f", "be": 136.82, "branch": "4f7/2", "source": "NIST_SRD20_R-54"}],
    "Pd": [{"line": "3d", "be": 335.08, "branch": "3d5/2", "source": "NIST_SRD20_R-26"}],
    "Pr": [{"line": "3d", "be": 931.84, "branch": "3d5/2", "source": "NIST_SRD20_R-33"}],
    "Pt": [{"line": "4f", "be": 71.09, "branch": "4f7/2", "source": "NIST_SRD20_R-50"}],
    "Rb": [{"line": "3d", "be": 112.0, "branch": "3d5/2", "source": "NIST_SRD20_SpectralByElm_Rb"}],
    "Re": [{"line": "4f", "be": 40.31, "branch": "4f7/2", "source": "NIST_SRD20_R-47"}],
    "Rh": [{"line": "3d", "be": 307.16, "branch": "3d5/2", "source": "NIST_SRD20_R-25"}],
    "Ru": [{"line": "3d", "be": 280.04, "branch": "3d5/2", "source": "NIST_SRD20_R-24"}],
    "S":  [{"line": "2p", "be": 164.05, "branch": "2p3/2", "source": "NIST_SRD20_SpectralByElm_S"}],
    "Sb": [{"line": "3d", "be": 528.21, "branch": "3d5/2", "source": "NIST_SRD20_R-31"}],
    "Sc": [{"line": "2p", "be": 398.49, "branch": "2p3/2", "source": "NIST_SRD20_R-8"}],
    "Se": [{"line": "3d", "be": 55.5, "branch": "3d5/2", "source": "NIST_SRD20_SpectralByElm_Se"}],
    "Si": [{"line": "2p", "be": 99.31, "branch": "2p3/2", "source": "NIST_SRD20_R-5"}],
    "Sm": [{"line": "3d", "be": 1081.2, "branch": "3d5/2", "source": "NIST_SRD20_SpectralByElm_Sm"}],
    "Sn": [{"line": "3d", "be": 484.94, "branch": "3d5/2", "source": "NIST_SRD20_R-30"}],
    "Sr": [{"line": "3d", "be": 134.2, "branch": "3d5/2", "source": "NIST_SRD20_SpectralByElm_Sr"}],
    "Ta": [{"line": "4f", "be": 21.8, "branch": "4f7/2", "source": "NIST_SRD20_R-45"}],
    "Tb": [{"line": "4d", "be": 145.98, "branch": "4d", "source": "NIST_SRD20_R-37"}],
    "Te": [{"line": "3d", "be": 572.99, "branch": "3d5/2", "source": "NIST_SRD20_R-32"}],
    "Th": [{"line": "4f", "be": 333.1, "branch": "4f7/2", "source": "NIST_SRD20_SpectralByElm_Th"}],
    "Ti": [{"line": "2p", "be": 453.94, "branch": "2p3/2", "source": "NIST_SRD20_R-9"}],
    "Tl": [{"line": "4f", "be": 117.7, "branch": "4f7/2", "source": "NIST_SRD20_R-53"}],
    "Tm": [{"line": "4d", "be": 175.36, "branch": "4d", "source": "NIST_SRD20_R-41"}],
    "U":  [{"line": "4f", "be": 377.4, "branch": "4f7/2", "source": "NIST_SRD20_SpectralByElm_U"}],
    "V":  [{"line": "2p", "be": 512.16, "branch": "2p3/2", "source": "NIST_SRD20_R-10"}],
    "W":  [{"line": "4f", "be": 31.34, "branch": "4f7/2", "source": "NIST_SRD20_R-46"}],
    "Y":  [{"line": "3d", "be": 155.87, "branch": "3d5/2", "source": "NIST_SRD20_R-20"}],
    "Yb": [{"line": "4d", "be": 182.37, "branch": "4d", "source": "NIST_SRD20_R-42"}],
    "Zn": [{"line": "2p", "be": 1021.76, "branch": "2p3/2", "source": "NIST_SRD20_R-17"}],
    "Zr": [{"line": "3d", "be": 178.75, "branch": "3d5/2", "source": "NIST_SRD20_R-21"}]
  },
  "unresolved": ["Br", "Eu", "F", "Gd"]
}
```

*生成方式：`tmp_ref/scrape_nist.py` 抓取 NIST SRD 20（`/Recommend`、`/ElmRefPopup`、`/SpectralByElm`、`/SpectralByRef`）→ `tmp_ref/nist_raw.json`；`tmp_ref/build_table.py` 做过滤与统计。*
