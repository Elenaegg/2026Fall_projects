# ERP Process Mining & Operational Controls Research
采购流程分析与内部控制风险研究

**A purchase item can reach clearance while its receipt records still disagree. This project uses event logs to understand how procurement runs and identify where a business should recheck the records.**

**一笔采购走到清账时，收货和发票记录是否已经对上？** 本项目先还原两份采购日志中的业务流程，再用 BPI 2019 检验两个可能的风险线索：订单改价或改量、收货冲销。最后结合真实案例，提出可以提前执行的检查。

**The data**

| Dataset  | Events  | Cases  | Activities  | Role  |
|---|---:|---:|------------:|---|
| BPI Challenge 2019 | 1,595,923 | 251,734 purchase-order items / 采购行项目 |          42 | 核对源文件、四类流程图、H1/H2 / Validation, category maps and both hypotheses |
| Fluxicon Purchasing Example | 9,119 | 608 cases |          21 | 展示其采购路径，并计算对应环节的记录覆盖 / Purchasing flow and recorded activity coverage |

BPI 的一个 Case 是订单中的一个行项目，同一项目可以多次收货、收票和清账。Fluxicon 是采购教学日志，包含申请、询价比价、供应商选择、发票授权和付款等记录，也有供应商争议处理活动。

A BPI case is one PO line item with potentially repeated receipts and clearances. Fluxicon is an educational purchasing log with requisition, quotation, supplier selection, invoice authorization and payment activities. It also records supplier-dispute handling without the reasons for those disputes.

[BPI dataset and citation](https://research.tue.nl/p/en/datasets/bpi-challenge-2019) · [Fluxicon event log](https://fluxicon.com/academic/material/)

**From events to business processes / 从事件到流程图**

1. 核对 XES 转成 CSV 后有没有缺行或改值。Check whether CSV conversion preserved the supplied XES.
2. 按 Case 整理活动、次数、时间和源行号。Group events by item, retaining counts, timestamps and source rows.
3. 数出常见完整路径和直接相邻活动，分别画四类 BPI 流程图。Count complete paths and adjacent activities, then draw four BPI category maps.
4. 展示 Fluxicon 自己的路径，用明确的活动映射计算两份日志的环节覆盖。Describe Fluxicon's route and calculate activity coverage using explicit mappings.
5. 先定义结案和 Matching Rules，再检验 H1、H2。Define closure and matching before comparing the hypothesis groups.
6. 回到两笔真实采购的事件轨迹，解释为什么需要重查。Inspect two original traces to explain the proposed control.

![BPI and Fluxicon purchasing flows / 两份采购流程](visualizations/process_models/bpi_fluxicon_overview.png)

概览图文字根据观察到的路径整理。四张 BPI 分类图由原始日志的相邻活动计数自动生成，每张最多展示八个高频活动与它们之间十二条高频衔接。点是活动，箭头数字是直接相邻出现的次数。

The overview wording summarizes observed paths. The four BPI maps are generated from raw adjacent-event counts, displaying up to eight frequent activities and twelve frequent links. Nodes are activities; arrow labels count consecutive occurrences.

| BPI Item Category / 采购类别 | Cases / 项目数 | Map / 流程图 |
|---|---:|---|
| 3-way, invoice after GR / 收货后收票 | 15,182 | [View](visualizations/process_models/after_gr_dfg.png) |
| 3-way, invoice before GR permitted / 允许先收票 | 221,010 | [View](visualizations/process_models/before_gr_dfg.png) |
| 2-way / 两方匹配 | 1,044 | [View](visualizations/process_models/two_way_dfg.png) |
| Consignment / 寄售 | 14,498 | [View](visualizations/process_models/consignment_dfg.png) |

[流程说明 / Process report](reports/02_process_discovery_review.md) · [类别汇总 / Category counts](results/discovery/group_summary.csv) · [两份日志的环节覆盖 / Activity coverage](results/reference/stage_coverage.csv)

**Findings / 主要发现**

本节和下方假设汇总表都使用整体加权结果：先在每个采购类别里计算未通过率，再让两组使用相同的类别比例。分类结果另列在各假设的详细报告中。

This section and the hypothesis summary below both use category-weighted overall rates. Rates are calculated within each purchasing category, then combined using the same category proportions for both groups. Category-specific rates are shown in the detailed reports.

- **H1 — Order changes / 订单变更。** 整体加权后，有变更组未通过率为 **6.59%**，无变更组为 **3.19%**。分采购类别看，允许先收票类别的有变更组更高，收货后收票类别则更低，因此须同时查看分类结果。Overall weighted rates are **6.59% with changes** and **3.19% without changes**. The category-specific directions differ. [查看 H1 分类结果 / H1 category results](cp3_revised/h1_analysis.md)
- **H2 — GR cancellation / 收货冲销。** 整体加权后，有取消组未通过率为 **53.62%**，无取消组为 **2.96%**。差异主要出现在两类三方匹配。收货冲销值得触发重新匹配。Overall weighted rates are **53.62% with GR cancellation** and **2.96% without it**. Differences are mainly in the three-way categories. [查看 H2 分类结果 / H2 category results](cp3_revised/h2_analysis.md)
- **Business recommendation / 控制建议。** 收货冲销时提前重查，清账前核对所有适用项目，仍有差异的再回查凭证。Recheck after reversals, apply basic matching before clearance and investigate unresolved differences.

“未通过”表示未满足本研究按采购类别定义的日志匹配规则。次数、金额和事件顺序均有明确口径。同刻通过，只有明确倒序才触发时间规则。确认实际错付或经济损失还需要业务凭证。两项分析属于查看过数据后定义的探索性研究。

A failure means at least one study matching rule was unmet. Counts, amounts and timing are defined explicitly. Equal timestamps pass; strict precedence reversals fail. Establishing actual payment errors or losses requires supporting documents. Both analyses are exploratory and were defined after prior inspection.

**What the hypotheses check / 两个假设查什么**

先按 [共同 Matching Rules](cp3_revised/matching_rules.md) 核对有效收货、有效收票、次数、金额及时间顺序。有效次数是登记次数减对应冲销次数。每个项目至少一条规则失败就计一次。三方匹配以末次清账近似结案，寄售以末次收货近似结案，排除之后又有相关过账的项目。同刻记录计入结案状态。每次清账的前置记录都要检查，后续补录或再次清账仍保留先前倒序。

The shared rules check effective receipts, counts, amounts and precedence. Effective counts subtract reversals from postings. A case fails once if any applicable rule is unmet. Closure uses last clearance for three-way items and last GR for consignment, with later-posting exclusions. Tied events count at closure, and later postings cannot erase an earlier timing failure.

| Hypothesis / 假设 | Question / 比较问题 | Sample / 样本 | Overall weighted finding / 整体加权结果 |
|---|---|---|---|
| H1 | 改价或改量的项目是否更容易最终失配？ / Do changed items fail more often? | 181,541 个三方匹配项目 / Three-way items | 同类别权重下 6.59% 对 3.19%，但两类别方向相反 / 6.59% vs 3.19% after category weighting, with opposite category directions |
| H2 | 有收货冲销的项目是否更容易最终失配？ / Do cancelled items fail more often? | 194,917 个三方匹配或寄售项目 / Three-way and consignment items | 同类别权重下 53.62% 对 2.96%；差异主要在三方匹配 / 53.62% vs 2.96% after category weighting, mainly in three-way items |

H2 中，剔除“冲销次数超过对应登记次数”的 387 个项目后，调整后率差从 50.66 降到 24.47 个百分点。方向持续存在，幅度明显受到这些记录影响。金额算法仍无法替代逐笔凭证核对。

In H2, excluding 387 excess-reversal items reduced the adjusted difference from 50.66 to 24.47 percentage points. The direction persisted, while record features materially affected its size. Monetary checks still require document verification for business conclusions.

[H1 详细结果 / H1 results](cp3_revised/h1_analysis.md) · [H2 分析与案例 / H2 analysis and cases](cp3_revised/h2_analysis.md)

**Two real items / 两笔真实案例**

| Case | 冲销后的处理 / After cancellation | 清账时有效收货／收票 / Effective GR / IR at clearance |
|---|---|---:|
| 4507001475_00040 | 后来重新登记收货 / Replacement GR posted | **1 / 1** |
| 4507024319_00140 | 更改交付标志，未再登记收货 / Delivery indicator changed; no replacement GR recorded | **0 / 1** |

第一笔次数恢复匹配，第二笔到清账仍有差异。这解释了为什么检查需要追踪冲销后的处理。第一笔在保守口径下的金额仍待核。两笔完整原始轨迹与行号在 [h2_case_evidence.csv](cp3_revised/results/h2_case_evidence.csv)。

The first restored count matching; the second retained a count mismatch at clearance. The first item's monetary status remains unresolved under the conservative definition. The evidence file preserves both complete original traces and row numbers.

仅盯冲销也会漏掉很多差异。在允许先收票类别中，无取消组仍有 4,168 个项目未通过。因此建议所有适用项目都做清账前匹配，冲销发生时提前检查。

Cancellation-only review would miss many discrepancies: 4,168 failures in the invoice-before-GR-permitted category had no GR cancellation. Basic matching should cover every applicable item, with reversal prompting an earlier review.

**Run the project / 如何运行**

当前代码在本地运行。先准备 Python 环境，依赖版本记录在 requirements.txt。/ The code runs locally, using the dependencies pinned in requirements.txt.

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
~~~

BPI 源文件需要另行准备：BPI_2019.csv 和 BPI_Challenge_2019.xes，CSV 应为与 XES 对齐的当前项目格式。Fluxicon 原始 ZIP 位于 _internal_qa/papers/PurchasingExample.csv.zip，文件名需要保持一致。

Prepare BPI_2019.csv and BPI_Challenge_2019.xes separately. The CSV must use the project's XES-aligned schema. The Fluxicon archive is expected at _internal_qa/papers/PurchasingExample.csv.zip.

**换电脑时先配置路径。** 下列代码仍使用本地 BPI 路径，运行前按你的源文件位置修改对应变量：

**Configure the source paths on another computer.** These scripts currently contain local BPI paths:

| File / 文件 | Setting / 变量 |
|---|---|
| src/build_review_evidence.py | SOURCE，BPI 源目录 / Source directory |
| src/discover_processes.py | SOURCE，BPI CSV 文件 / Source CSV |
| cp3_revised/matching_rules.py | DEFAULT_SOURCE，BPI CSV 文件 / Source CSV |

H1 可用 --source 指定 CSV。数据验证也接受 --source；其余程序按上表读取路径。流程图脚本目前使用 Mac 的 Arial Unicode 字体路径，其他系统需在 plot_graph() 中配置可用字体。

H1 accepts a CSV via --source; validation accepts a source directory. Other analysis scripts use the settings above. Discovery also uses a macOS Arial Unicode font path; configure an available font in plot_graph() on another system.

从仓库根目录依次运行，第一条命令中的目录替换为你的 BPI 文件目录。/ Run from the repository root, replacing the source directory in the first command.

~~~sh
.venv/bin/python src/validate_data.py --source /path/to/BPI_source --output data
.venv/bin/python src/build_review_evidence.py
.venv/bin/python src/discover_processes.py
.venv/bin/python src/profile_reference.py
.venv/bin/python src/compare_processes.py
.venv/bin/python cp3_revised/run_analysis.py
.venv/bin/python cp3_revised/run_h2.py
~~~

validate_data.py 生成源文件指纹，H1/H2 会用它核对分析输入。仅更新报告措辞不会重新计算结果；如果修改匹配规则或样本条件，需重新运行相应分析。

Validation writes the source signature checked by H1/H2. Wording changes do not recalculate results; rule or population changes require a new analysis run.

**Code and outputs / 代码与输出**

| Script / 脚本 | Purpose / 做什么 | Main outputs / 主要输出 |
|---|---|---|
| [validate_data.py](src/validate_data.py) | 核对 XES/CSV，整理项目 / Validate and summarize | data/case_summary.csv、field_profile.csv、validation_metrics.json、source_manifest.csv |
| [build_review_evidence.py](src/build_review_evidence.py) | 提取质量核查样例 / Extract review examples | data/review_event_evidence.csv、review_diagnostics.json |
| [discover_processes.py](src/discover_processes.py) | 统计 BPI 路径并画四图 / Discover BPI flows | results/discovery/、visualizations/process_models/ |
| [profile_reference.py](src/profile_reference.py) | 整理 Fluxicon / Profile Fluxicon | results/reference/ 中的 reference_profile.json、activity_profile.csv、variant_summary.csv |
| [compare_processes.py](src/compare_processes.py) | 环节覆盖与概览 / Activity coverage and overview | stage_coverage.csv、bpi_fluxicon_overview.png |
| [matching_rules.py](cp3_revised/matching_rules.py) | 两个假设共用的次数、金额及时间判定 / Shared count, amount and timing rules | 由 H1/H2 调用 / Called by H1/H2 |
| [run_analysis.py](cp3_revised/run_analysis.py) | 检验订单变更 / Test H1 | h1_cases.csv、h1_results.csv、h1_selection.csv、estimates.json |
| [run_h2.py](cp3_revised/run_h2.py) | 检验收货冲销，提取案例 / Test H2 and trace cases | h2_cases.csv、h2_results.csv、h2_selection.csv、h2_estimates.csv、h2_case_evidence.csv、h2_run.json |

data/ 保存源数据概况和质量检查，results/ 保存流程统计，cp3_revised/results/ 保存两项假设结果，reports/ 和 cp3_revised/ 中的 Markdown 解释分析过程，visualizations/ 保存图片。

data/ holds source profiles and checks, results/ holds process counts, cp3_revised/results/ holds hypothesis outputs, the Markdown reports explain the analysis, and visualizations/ holds figures.

**Check the calculations / 核对计算**

~~~sh
PYTHONPATH=src:cp3_revised .venv/bin/python -m doctest -v src/*.py cp3_revised/*.py
.venv/bin/python -m unittest discover -s _internal_qa -p 'test_*.py'
.venv/bin/python _internal_qa/check_revised_cp3.py
.venv/bin/python _internal_qa/check_h2.py
~~~

函数的 docstring 全部使用英文，说明输入、输出和必要的假定。部分说明中带有 >>> 例子，doctest 会运行这些例子并核对结果，例如金额格式是否等价、同刻事件是否通过、收货冲销后补录是否恢复匹配。上面第一条命令运行这些例子，第二条运行现有的 14 项单元测试。

Function docstrings are written in English and describe inputs, outputs and relevant assumptions. Examples beginning with >>> are executable doctests for amount comparisons, timestamp ties, receipt replacement and other behavior. The first command runs these examples; the second runs the existing 14 unit tests.

单元测试检查时间、金额比较、编号和相邻活动计数，也覆盖同刻通过、早于建单、提前清账、后续清账仍保留违规等情况。后两项核对明细与汇总，并回到原始日志检查项目。两个核对脚本顶部也保留本地 SOURCE 路径，换电脑时需配置。

Unit tests check timestamps, amounts, identifiers, adjacency counts and precedence cases, including ties and repeated clearances. The other scripts reconcile saved outputs and inspect source traces. Configure their local SOURCE settings on another machine.

**What the evidence can tell us / 结论的范围**

同刻记录无法确定实际先后；重复行可能增加次数；结案根据可见结束活动判断；金额缺少改前改后版本和完整单据对应。因此，结果适合定位需要解释的记录和提出检查措施。确认具体交易错误时，仍需原始凭证。已观察到倒序但结案不明的项目，仍保留在 H2 全源表的 timing_failure、timing_failed_rules 两列，独立核查。

Ties leave event order uncertain, repeated rows affect counts, closure is inferred from visible milestones, and amounts lack old/new versions and complete document links. The results help identify records requiring explanation and motivate checks. Confirming transaction errors requires underlying documents. Timing flags on uncertain-closure traces remain in the H2 full-source table for separate review.

[BPI 数据概览 / Data overview](reports/01_data_validation_report.md) · [共同规则与假设定义 / Rules](cp3_revised/matching_rules.md) · [数据字典 / Dictionary](data/data_dictionary.csv)

匹配方法参考 Meyer zu Wickern 等人的 Analysis and prediction of purchasing compliance using process mining 第 2.2 节；具体操作化和假定见共同规则文档。/ Matching checks were adapted from that paper's §2.2, with the implementation choices documented in the shared rules.
