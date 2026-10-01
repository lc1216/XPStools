# XPS_VB_Analyzer — XPS 光电子能谱自动分峰分析系统

单文件桌面向导式工具：载入 XPS 数据 → 选元素/化学态 → 扣背景 → 分峰拟合 → 定量报告与数据导出。

## 安装与运行

```powershell
conda create -n ml python=3.10
conda activate ml
pip install -r requirements.txt
python xps_app.py
```

打包：`pyinstaller XPS_VB_Analyzer.spec`。

## 目录结构

| 文件 | 职责 |
|---|---|
| `xps_app.py` | 主窗口与流程调度（窗口解析、区间、拟合、导出） |
| `xps_ui_panel.py` | 左侧控制面板 + 右侧谱图/残差画布 + 图上拖拽调峰 |
| `xps_fit_engine.py` | 拟合引擎：参数装配、参数锁定、原子级分峰算子、优度统计 |
| `xps_backgrounds.py` | 背景算法：迭代 Shirley / 双阶梯 Shirley / 多点锚定 Shirley / 线性 |
| `xps_line_shapes.py` | 线型库：对称与非对称伪 Voigt、真实卷积 Voigt、纯高斯/洛伦兹 |
| `xps_importer.py` | 数据导入：文本/剪贴板/Excel 的多通道与多能区分块解析、编码识别 |
| `xps_exporter.py` | 导出：曲线矩阵 CSV/TSV、物理参数报告 TXT/MD、打包导出 |
| `xps_database/` | 元素物理规范库（数据 + 契约 + 加载器，见下节）、定量、区间解析 |
| `ui_theme.py` | 统一主题：调色板 token、QSS、谱图色板（**所有颜色只在这里定义**） |
| `tools/` | 离屏截图、数据迁移、元素文档生成等可重跑脚本 |
| `tests/` | 回归测试套件（见下） |

## 元素数据库的格式与约定（重要）

**数据在 `xps_database/data/`，不在 `.py` 里**：

```
xps_database/
  data/elements/<Symbol>.json   # 78 个元素规范（唯一真源）
  data/rsf.json                 # 相对灵敏度因子（**按谱线**）
  data/manifest.json            # 物种清单归档快照（防无意增删改名）
  schema/element.schema.json    # JSON Schema（严格校验，字段名写错会被拒）
  registry.py                   # 物种类型契约：参数个数/必需参数/可耦合性/几何缺省
  loader.py                     # 读 + 结构校验 + 语义校验 + 归一化 + 冻结
  validate.py                   # 语义自检（未知 type、缺参数、父峰不存在、区间不匹配…）
  rsf.py                        # 按 (元素, 谱线) 查灵敏度因子 + 取值来源说明
```

### 定量是按谱线做的（重要）

RSF 是**每根谱线**的物理量：Cu 2p 与 Cu 3p 的灵敏度差好几倍。早期实现按元素给一个值，
用户选到非默认谱线时元素比例会系统性偏，而报告里看不出来。现在的规则：

- 每个物种都有 `line` 字段（如 `"2p"`/`"3d"`/`"4f"`），由 `tools/annotate_species_lines.py`
  按标准芯能级能量自动标注 + 供 `docs/elements.md` 人工复核；
- 元素原子量 = **Σ_谱线 (该谱线总面积 / 该谱线 RSF)**；
- 价态分布只在**同一谱线组内**计算，不跨谱线混合（Cu 2p 的面积不进 Cu 3p 的分母）；
- 谱线缺值时**回退元素级因子**并在报告里显式标 `⚠`；元素完全缺 RSF 时**不再用 1.0 兜底**
  （那会悄悄算错比例），而是不计入原子量并说明；
- `rsf.json` 里 `"*"` 是元素级回退值，谱线级键只在有可靠来源时填值（查不到写 `null`），
  来源与基准写在文件头部的 `reference` / `source`，详细出处见 `docs/rsf_sources.md`。

### 这批灵敏度数值的**真实性质**（务必知道）

- 它们**不是实验 RSF，而是 Scofield 1973/1976 Hartree-Slater 光离子化截面**
  （Al Kα 1487 eV，对 C 1s = 13600 barn 归一）——逐位吻合的证据与候选排除见
  [docs/rsf_sources.md](docs/rsf_sources.md)，完整逐壳层表见
  [docs/rsf_scofield_full_lines.md](docs/rsf_scofield_full_lines.md)。
- 它**不含分析器透射函数、IMFP、弹性散射与角度因子**，所以元素比例是"相对的"，
  且随动能系统性偏。要做**绝对定量**必须用自己的谱仪 + 标准样品标定（ISO 18118）。
- 谱线值取"该谱线各子壳层截面**之和**"，与程序"拟合整条双线后积分总面积"的口径一致
  （早期数据混用了"单分支"与"之和"两种口径，3d 金属的 2p 只算了 2p3/2，会偏约 1.5 倍）。
- `"*"`（元素级回退）已按决定**同步为主谱线的值**，口径统一；无谱线标注的元素
  （当前只有数据异常的 Th）不受影响，其 `*` 保持历史值。重新同步/查看政策：
  `python tools\update_rsf_json.py --sync-fallback`（不加该参数则只补齐谱线槽位）。
- 逐条数值都能由引用的表算术复现，并由 `tests/test_rsf_data.py` 每次跑测试时**重算校验**。

- **改数据请改 JSON**，然后运行 `python tools/render_element_docs.py` 重新生成
  [docs/elements.md](docs/elements.md)（给领域专家审阅，不必读代码）。
- 增删/改名物种后运行 `python tools/update_data_manifest.py` 更新归档快照并 review diff；
  否则 `tests/test_database_data_integrity.py` 会点名报出差异。
- 新增物种类型时：先在 `registry.SPECIES_TYPES` 登记，再在引擎里提供算子，否则加载期就报错
  （刻意的：过去删掉一个算子分支只会让物种**静默退化成单峰**）。
- 主程序启动时会自检整个库：有契约错误会弹窗并**禁用拟合**。
- 数据迁移前的 `xps_database/elements/*.py` 基线已删除（真源唯一）；需要追溯时用
  `git show <迁移提交>:XPS_VB_Analyzer/xps_database/elements/fe.py` 从历史里取。

## 测试

```powershell
python tests/test_operators.py            # 分峰算子物理契约（面积比/split 有效性/全库类型覆盖）
python tests/test_analysis_window.py      # 拟合区间解析（跨能区元素窗口）
python tests/test_app_window_and_run_fit.py  # GUI 接线（窗口、提示、拖拽命中）
python tests/test_importer_blocks.py      # 多数据块/多能区拆分
python tests/test_importer_excel.py       # Excel 路径与文件句柄释放
python tests/test_importer_encoding.py    # BOM / UTF-16 / GBK 编码识别
python tests/test_backgrounds.py          # 背景算法端点与插值
python tests/test_exporter.py             # 导出通道选择与报告生成
python tests/test_param_locking.py        # 参数锁定
python tests/test_quantification.py       # 化学态归并
python tests/test_satellite_binding.py    # 卫星峰父峰绑定
python tests/test_fit_quality.py          # 初值量纲与拟合目标
python tests/test_database_contract.py    # 元素库契约自检（含反向注入缺陷）
python tests/test_database_data_integrity.py  # 归档快照、谱线标注、schema 生效、唯一真源
python tests/test_quantification_rsf.py   # 按谱线 RSF：查表回退、逐线求和、价态不跨线
python tests/test_ui_theme.py             # 主题层：调色板/无硬编码色/对话框构建
```

装了 `pytest` 时可直接 `pytest tests/`（GUI 测试使用 offscreen 平台，无需显示器）。

## 关键约定（改动前请先读）

- **结合能单位 eV，谱图按降序绘制**（X 轴反向是常规）。
- **`branching_ratio` = 高结合能峰面积 : 低结合能峰面积**（d 轨道 2/3、f 轨道 3/4、p 轨道 1/2），
  引擎内统一换算为高度比 `h_hi = h_lo × r_area × fwhm_lo/fwhm_hi`。
- **`DEFAULT_RANGE` 是专家给定的分析区间（含背景余量）**；若所选物种不落在其中，
  由 `xps_database/ranges.py` 按物种峰位重新解析窗口，不要收窄默认区间。
- **卫星峰必须显式声明 `parent_key`**（不做关键字猜测），且只有参数布局含比例槽位的
  type（`satellite_single`/`singlet` 3 参数、`satellite_p`/`satellite_p_fe` 5 参数）才会耦合。
- **拟合用不加权最小二乘**，`Reduced χ²` 仅是"是否落在计数噪声内"的指示指标（实测 Poisson
  加权会把峰形参数拽去补偿基线失配，故不用于优化）。
- 参数锁定：UI 里每个参数都可锁定，引擎按 `_spec_param_slot` 统一定位后收口到 `[值 ± 1e-4]`。

## 已知限制

- 单一连续窗口拟合：同时选择跨能区的组分（如 Ce 3d + Ce 4d）只会给出提示，不做多窗口全局拟合。
- 定量使用按元素的 RSF 表，未区分同一元素的不同谱线（Cu 2p 与 Cu 3p 用的是同一个因子）。
- `fe3_mult`、`biesinger_multiplet` 等共享算子按库中声明工作，新增物种请同步
  `tests/test_operators.py` 的 `EXPECTED_SUBPEAK_COUNT` 表。
- `biesinger_multiplet` 目前无物种使用（有实现、有测试，属于预留）。
