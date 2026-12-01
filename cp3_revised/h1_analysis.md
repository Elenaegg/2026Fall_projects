# H1 · 改过价格或数量的项目，是否更容易未通过检查？ / Order changes and matching

**结论先说。要按采购类别看。** 在允许先收票类别中，有变更组未通过率更高；收货后收票类别中则更低。给两组使用相同类别比例后，整体指标支持 H1，但这个方向没有在两个类别中同时成立。

**The answer depends on purchasing category.** Changed items fail more often in the invoice-before-GR-permitted category and less often in invoice-after-GR. The category-weighted overall comparison supports H1, with different directions by category.

先看[共同 Matching Rules](matching_rules.md)，再阅读本页的问题、做法和结果。/ Read the shared matching rules before the question, method and findings below.

**1. H1 问什么，怎么分组？ / Question and method**

**在可按日志判定结案的两类三方匹配项目中，结案前改过价格或数量的项目，最终未通过率是否更高？**

**Among observably closed three-way items, is the final matching failure rate higher for items with a price or quantity change before closure?**

- H0：给两组使用相同采购类别比例后，有变更组未通过率－无变更组未通过率≤0。
- HA：上述差值>0。
- H0: the category-weighted changed-minus-unchanged rate difference is ≤0.
- HA: that difference is >0.

建单起至结案时（含同刻）出现 Change Price 或 Change Quantity，就算有变更。两种活动都出现仍只计一个项目。结案后才变更的不倒算，结案同刻发生的变更计入有变更组。H1 使用两类三方匹配，[H2](h2_analysis.md) 另外包含寄售。

A price or quantity change from PO creation through closure, including equal timestamps, defines exposure. Both activities in one item count once. Later changes are outside this period. H1 uses the two three-way categories; H2 additionally includes consignment.

先按 Item Category 分开比较，再用全部入组项目的类别比例给两组加权。统计区间把同一订单的多个项目放在一起考虑。另用只看次数与顺序、去重、剔除负有效次数三种方法复算，检查结论是否受到金额假定或记录特点影响。

Compare within Item Category, then weight both groups using the eligible population's category shares. Intervals account for items sharing an order. Count-and-timing-only, exact-deduplicated and nonnegative-count recalculations check sensitivity to amounts and record features.

**2. 最重要的结果 / Main results**

| Item Category / 采购类别 | 无改价或改量 / Unchanged | 有改价或改量 / Changed |
|---|---:|---:|
| 允许先收票 / Invoice before GR permitted | **3.29%** (3,529 / 154,230) | **7.51%** (1,163 / 17,868) |
| 收货后收票 / Invoice after GR | **20.64%** (1,558 / 7,931) | **9.13%** (123 / 1,512) |

括号为“未通过项目数 / 该组项目数”。Item Category 是原始业务类别。“允许先收票”类别里也有实际先收货的项目。

Parentheses give failed items / group size. Item Category is the source business category. The category permitting invoice-first behavior also contains goods-first items.

**3. 这里到底检查什么？ / What is checked?**

先按[共同规则](matching_rules.md)计算有效收货、有效收票及金额，再检查项目中有没有明确倒序。收货、收票应在建单后；每次清账应在所需收货和内部收票之后；收货后收票类别还要求先收货再内部收票。同刻通过。一次提前清账即使后来补录或再次清账，倒序仍会保留。

Apply the shared count, monetary and timing rules. Receipts must follow PO creation, each clearance needs the first required receipts, and invoice-after-GR also needs GR before IR. Equal timestamps pass. A later posting or another clearance cannot erase an earlier timing failure.

H1 比较的是建单起至结案时（含同刻）有无 Change Price 或 Change Quantity。一个项目至少一条适用规则失败就计一次，多个失败原因单独列出。

H1 groups by price or quantity changes from creation through closure, including equal timestamps. Any applicable rule failure flags an item once, with all reasons retained.

**4. 样本有多大？ / Population**

入组 **181,541 个采购行项目**，来自 **52,202 张订单**。其中 **19,380 个有变更（10.68%）**，其余 162,161 个无变更。两类三方匹配使用完整轨迹，没有额外年份限制。

The cohort has **181,541 items from 52,202 orders**, including **19,380 changed items (10.68%)** and 162,161 unchanged items. Both three-way categories use full observed traces, without an extra year filter.

**5. 合并起来看，差多少？ / Overall comparison**

两组都使用入组样本的类别比例，有变更组 **7.59%**，无变更组 **4.19%**，相差 **4.40 个百分点**。按采购订单计算的 95% 区间为 **3.77 至 4.03 个百分点**。计算考虑同一订单内多个项目之间的关联。

Using the same eligible category shares gives **7.59% changed** versus **4.19% unchanged**, a difference of **4.40 percentage points**, with a document-clustered 95% interval of **3.77–4.03 points**.

允许先收票类别占大部分项目，因此合并结果主要受到这个类别影响。报告结论时同时展示分类表。订单变更可以作为该类别进一步核查的线索；当前比较尚未确定是哪种操作造成了差异。

The invoice-before-GR-permitted category accounts for most items and drives the overall comparison. Present the category table alongside it. Changes provide a review lead for that category; the comparison does not establish the cause.

**6. 记录和金额会不会影响结论？ / Recalculations**

| 怎么重算 / Method | 有变更 / Changed | 无变更 / Unchanged | 差多少个百分点 / Difference |
|---|---:|---:|---:|
| 全部适用规则 / All applicable rules | 6.59% | 3.19% | +3.40 |
| 次数与时间顺序 / Counts and timing | 6.46% | 3.05% | +3.41 |
| 完全重复行只留一次 / Exact deduplication | 6.16% | 3.09% | +3.07 |
| 排除冲销多于登记 / Exclude excess reversals | 6.11% | 3.02% | +3.09 |

有变更组的 1,286 个未通过项目中，1,258 个靠次数或明确倒序就能识别。金额字段没有改前、改后价格或数量，复杂项目通过日志金额算法后仍可能需要凭证核实。

Of 1,286 failed changed items, 1,258 fail counts or timing without using amounts. The source lacks old/new prices and quantities, so complex monetary outcomes may still need documents.

**7. 哪里看具体记录？ / Files**

[h1_cases.csv](results/h1_cases.csv) 一行一个入组项目，保留变更、有效次数、时间失败原因及源行号；[h1_results.csv](results/h1_results.csv) 按类别分组汇总；[h1_selection.csv](results/h1_selection.csv) 记录纳入排除；[estimates.json](results/estimates.json) 保存加权结果和区间。

The case table preserves changes, counts, timing failures and source rows. The other files provide groups, selection and weighted calculations. Generated by [run_analysis.py](run_analysis.py).

本次分析是在查看过数据后定义的探索性研究。/ This is exploratory analysis defined after prior data inspection.
