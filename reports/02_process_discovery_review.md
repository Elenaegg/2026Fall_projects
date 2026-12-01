# 采购流程实际怎么走？ / How do the purchasing processes run?

先看每个项目经历了哪些活动，再把相同路径汇总，就能知道常见的业务走法。本报告先分别介绍 BPI 和 Fluxicon，再展示 BPI 四种采购类别的相邻活动图。

Grouping each case's activity sequence shows which routes are common. This report introduces the BPI and Fluxicon paths, then shows the four BPI category maps.

**1. 两份日志里各有什么流程？ / The two observed flows**

![BPI 与 Fluxicon 采购流程 / Purchasing flows](../visualizations/process_models/bpi_fluxicon_overview.png)

**BPI。** 两类三方匹配最常见的完整路径相同：创建订单行 → 供应商开票 → 企业记录收货 → 企业内部收票 → 清账。其他项目还可能出现创建采购申请、改价、改量、收货冲销等活动。供应商开票和企业内部收票分别记录，图中保留这个区别。

**BPI.** The leading sequence in both three-way categories is PO-item creation → vendor creates invoice → goods receipt → internal invoice receipt → clearance. Other items include requisition creation, price or quantity changes and GR cancellations. Vendor invoice creation and internal invoice receipt are separate recorded events.

**Fluxicon。** 这是采购教学日志。最常见的完整路径有 88 个 Case：提出申请 → 询价、比价 → 选择供应商、商定条件 → 建单、确认 → 交付 → 放行订单并批准付款 → 发送、放行发票 → 授权付款、付款。另有 103 个 Case 记录处理供应商争议，源字段没有说明争议原因。

**Fluxicon.** This educational purchasing log's leading sequence covers 88 cases: requisition → quotations and comparison → supplier selection and terms → PO creation and confirmation → delivery → order release and payment approval → invoice submission and release → payment authorization and payment. Supplier-dispute handling appears in 103 cases; the source fields do not give dispute reasons.

并排概览图的文字根据已发现的路径整理。下面的覆盖表由 compare_processes.py 自动计算，统计每份日志中多少 Case 出现过对应活动。各自使用自己的 Case 总数，事件含义与粒度也各自保留。

The overview wording summarizes the observed paths. compare_processes.py computes the coverage table from the variants, using each log's own case denominator and activity labels.

| 记录 / Recorded activity | BPI 行项目 / 251,734 items | Fluxicon / 608 cases |
|---|---:|---:|
| 创建采购申请 / Create requisition | 46,592 (18.51%) | 608 (100%) |
| 创建订单行或订单 / Create PO item or PO | 251,734 (100%) | 413 (67.93%) |
| 记录收货或交付 / Record GR or deliver | 234,479 (93.15%) | 413 (67.93%) |
| 供应商开票或发送发票 / Vendor creates or sends invoice | 209,946 (83.40%) | 413 (67.93%) |
| 清账或付款 / Clear or pay invoice | 183,677 (72.96%) | 413 (67.93%) |

表里的比例表示记录覆盖。如果某个项目没有对应事件，企业是否在别的系统完成该环节还需要更多信息。完整映射见 [stage_coverage.csv](../results/reference/stage_coverage.csv)，两份日志的字段含义见 [Fluxicon 概况](../results/reference/reference_profile.json) 和 [BPI 字典](../data/data_dictionary.csv)。

Coverage describes what is recorded. Missing an event leaves open whether the activity occurred elsewhere. The linked mapping and field descriptions document the source labels.

**2. BPI 为什么分成四张图？ / Why four BPI maps?**

源数据的 Item Category 已区分四类业务，它们对收货和发票的要求不同，因此分别统计。同一个类别内也会出现多种实际路径。

The source Item Category distinguishes four purchasing flows with different receipt requirements. Each category can contain many observed sequences.

| Item Category / 类别 | 项目数 / Items | 最常见完整路径 / Leading sequence | 走该路径的项目 / Items following it |
|---|---:|---|---:|
| 收货后收票 / Invoice after GR | 15,182 | 建单→供应商开票→收货→内部收票→清账 / PO→vendor invoice→GR→IR→clear | 2,327 (15.33%) |
| 允许先收票 / Invoice before GR permitted | 221,010 | 同上 / Same sequence | 47,959 (21.70%) |
| 两方匹配 / Two-way | 1,044 | 建单→更改审批 / PO→approval change | 226 (21.65%) |
| 寄售 / Consignment | 14,498 | 建单→收货 / PO→GR | 8,776 (60.53%) |

“允许先收票”表示这类业务允许的顺序，其中也可以先收货。两方匹配的最常见路径停在审批更改，这只是日志中的观测终点，能否判定完成还要看具体规则。

The category permitting invoice-first behavior also contains goods-first items. The leading two-way trace ends at approval change; completion needs a separate definition.

**3. 怎么读图上的点和箭头？ / Reading the maps**

一个点是一种活动。箭头表示同一个项目的日志中，两条记录直接相邻。例如“建单→收货→收票”贡献两次衔接：建单→收货，以及收货→收票。箭头数字是这种衔接在全类别中出现的次数。

A node is an activity. An arrow connects consecutive records within one item. PO→GR→IR contributes PO→GR and GR→IR, and each arrow's number counts occurrences across the category.

discover_processes.py 按 Case 读取原始顺序，统计完整路径与相邻活动。为方便读图，每张图展示最多八个高频活动，以及它们之间最多十二条高频衔接。完整统计保存在 CSV 中。同刻事件沿用原始行顺序，时间戳无法证明它们实际谁先发生。

discover_processes.py counts original case sequences and adjacent events. Each map displays up to eight frequent activities and twelve frequent links between them. CSV outputs retain the complete counts. Timestamp ties follow source row order and leave actual precedence uncertain.

图中的覆盖率是“画出的衔接出现次数÷全部衔接出现次数”。top1_case_share 则是“最常见完整路径的项目数÷类别项目数”。这两个比例分别描述图的简化程度和项目路径的集中程度。

Map coverage is displayed edge occurrences divided by all edge occurrences. top1_case_share is the fraction of items following the leading complete sequence. They describe different aspects of the process.

**收货后收票 / Invoice after GR**

![收货后收票](../visualizations/process_models/after_gr_dfg.png)

**允许先收票 / Invoice before GR permitted**

![允许先收票](../visualizations/process_models/before_gr_dfg.png)

**两方匹配 / Two-way**

![两方匹配](../visualizations/process_models/two_way_dfg.png)

**寄售 / Consignment**

![寄售](../visualizations/process_models/consignment_dfg.png)

**4. 从流程走向研究问题 / From flows to hypotheses**

全量日志里有 12,423 次 Change Price、21,449 次 Change Quantity 和 3,096 次 Cancel Goods Receipt。订单变更会改变采购要求，收货冲销会改变有效收货记录，因此分别提出 H1、H2。先按共同 Matching Rules 定义什么叫未通过，再检验这些活动与最终结果是否有关。

The full log includes 12,423 price-change, 21,449 quantity-change and 3,096 GR-cancellation events. These motivate H1 and H2. The shared matching rules define the outcome before the groups are compared.

[共同规则 / Shared rules](../cp3_revised/01_specification.md) · [类别汇总 / Category counts](../results/discovery/group_summary.csv) · [完整路径 / Variants](../results/discovery/variant_summary.csv) · [相邻活动 / Edges](../results/discovery/dfg_edges.csv)

[流程发现代码 / Discovery code](../src/discover_processes.py) · [Fluxicon 处理 / Reference processing](../src/profile_reference.py) · [两份流程概览 / Overview code](../src/compare_processes.py)
