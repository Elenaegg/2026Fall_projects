# H1 · 改过价格或数量的项目，最后更容易对不上账吗？
# H1 · Are changed orders more likely to fail the final matching checks?

**结论先说。要按采购类别看。** 在“允许先收票”的类别中，改过价格或数量的项目，最终未通过匹配检查的比例更高；在“收货后收票”的类别中，结果恰好相反。因此，单凭“订单改过”这个信息，还不能给所有采购项目统一判断风险。

**The result depends on the purchasing category.** Changed items had a higher final failure rate in the category allowing invoice receipt before goods receipt. In the invoice-after-GR category, changed items had a lower rate. An order change alone therefore gives an incomplete picture of matching risk across these categories.

**1. 最重要的结果表 / The main result**

下表按原始数据中的 Item Category 分开比较。同一类别中，分别计算有变更和无变更项目的未通过率。括号是“未通过项目数 / 该组全部项目数”。

The table compares changed and unchanged items within each source Item Category. Each cell shows the failure rate and the number of failed items divided by the group total.

| Item Category / 采购类别 | 无改价或改量 / Unchanged | 有改价或改量 / Changed | 观察结果 / What we observed |
|---|---:|---:|---|
| 允许先收票 / Invoice before GR permitted | **2.24%** (3,448 / 154,208) | **6.48%** (1,158 / 17,862) | 有变更组高 4.25 个百分点 / Changed higher by 4.25 points |
| 收货后收票 / Invoice after GR | **19.65%** (1,558 / 7,930) | **8.13%** (123 / 1,512) | 有变更组低 11.51 个百分点 / Changed lower by 11.51 points |

“允许先收票”是源数据已有的业务类别。其中有些项目实际仍是先收货、后收票。本表按类别分组，组内每个项目的具体事件顺序可以不同。表中的百分点差使用未四舍五入的发生率计算。

“Invoice before GR permitted” is a source business category. It also contains items where goods were actually recorded first. The table groups by this category label. Percentage-point differences use the unrounded rates.

**2. 这里的变更、结案和未通过，分别指什么？ / What do the labels mean?**

- **有变更**：从建单起到结案前，出现过 Change Price（改价）或 Change Quantity（改量）。一个项目两种活动都有，也只计一个有变更项目。
- **结案**：对三方匹配，取日志中的末次 Clear Invoice（清账）。如果之后又有相关收货、收票、冲销或重启等记录，且没有新的结束活动，就排除。同刻无法判断的情况也排除。
- **未通过**：结案时至少一条适用 Matching Rule 没满足。检查有效收货、有效收票、双方次数是否相等，以及按研究金额算法能否对上。多条规则失败，一个项目也只计一次。

- **Changed** means a Change Price or Change Quantity event occurred from PO creation up to, but excluding, observed closure. Each item counts once.
- **Closure** uses the last recorded clearance for three-way items. Items with relevant later postings or ambiguous reversal/reopening ties are excluded.
- **Failed** means at least one applicable matching rule was unmet at closure. Rules cover effective receipts, count equality and the declared monetary checks. Each failed item counts once.

详细公式和金额假定在两个假设共用的[匹配规则说明](01_specification.md)中。这里的“未通过”表示日志需要进一步核对，实际是否错付仍需凭证。

The [shared specification](01_specification.md) gives the formulas and monetary assumptions. A failed check identifies records to investigate. Transaction documents are needed to establish an erroneous payment.

**3. 我们比较了哪些项目？ / Which items did we compare?**

使用 BPI 原始日志中的两类三方匹配项目，按照上面的结案条件筛选后，留下 **181,512 个采购行项目**，来自 **52,195 张订单**。其中 **19,374 个有变更（10.67%）**，**162,138 个无变更**。本次使用完整观测轨迹，没有额外限定清账年份。

The analysis includes **181,512 three-way purchase items** from **52,195 orders**. There are **19,374 changed items (10.67%)** and **162,138 unchanged items**. It uses the full observed history, with no additional clearance-year restriction.

**4. 为什么还出现了 6.57% 对 3.14%？ / Why report 6.57% versus 3.14%?**

这两个数回答一个额外问题：**如果有变更组和无变更组的采购类别比例完全一样，整体未通过率分别是多少？**

These rates answer an additional question: **What would each group's failure rate be if both groups had the same purchasing-category mix?**

入组项目中，“允许先收票”占约 **94.80%**，“收货后收票”占约 **5.20%**。给两组都使用这套比例，算出来有变更组为 **6.57%**，无变更组为 **3.14%**，相差 **3.43 个百分点**。

Eligible items are approximately **94.80% invoice-before-GR-permitted** and **5.20% invoice-after-GR**. Applying these weights to both groups gives **6.57% for changed items** and **3.14% for unchanged items**, a difference of **3.43 percentage points**.

这个合并数字主要受项目数更多的“允许先收票”类别影响。因此，解释结果时先看上面的分类表，再看整体数字。

The larger invoice-before-GR-permitted category contributes most to this combined result. The category table is essential for interpreting the overall rates.

代码还计算了差异的统计区间，用来衡量结果的不确定性。95% 区间约为 **2.80 至 4.06 个百分点**，计算时考虑了同一张订单下多个项目之间的关联。

The code also calculates a 95% interval of **2.80 to 4.06 percentage points**, accounting for items belonging to the same purchase order.

**5. H1 最后得到什么结论？ / What is the answer to H1?**

H1 原本问“有变更组的最终未通过率是否更高”。**按上述相同类别比例计算的整体指标，结果支持 H1。分类结果则说明，这个关系没有在两类业务中同时成立。**

H1 asks whether changed items have a higher final failure rate. **The category-weighted overall result supports H1. The category-specific results show that the relationship differs between the two business categories.**

从业务上看，允许先收票类别的变更项目可以作为进一步核查的线索。对收货后收票类别，当前数据中有变更组的未通过率更低，无法据此认为改价或改量增加了风险。要解释两类业务为什么不同，还需要进一步案例分析。

For the invoice-before-GR-permitted category, changed items are a useful lead for further review. In the invoice-after-GR category, changed items have a lower observed failure rate. Explaining the difference between categories requires further case analysis.

本次按是否发生变更比较最终结果，没有确定失配最早发生在哪个时点，也没有单独算出改价或改量造成的影响。因此，报告里的结论是观察到的关联。

This analysis compares final outcomes by change history. It does not establish when a mismatch first arose or isolate the effect of a price or quantity change. The finding describes an observed association.

**6. 我们还做了哪些复核？ / What else did we check?**

有变更组的 **1,281 个未通过项目**中，**1,253 个仅凭次数规则就已未通过**。这说明大部分命中可以直接从有效收货和收票次数中识别。

Of the **1,281 changed items that failed**, **1,253 already failed a count rule**. Most flagged items can therefore be identified from the effective receipt counts.

下面三次复算都在检查合并结果受数据处理方式影响有多大。所有行都给两组使用相同的采购类别比例。

The following recalculations check how the combined result responds to data handling. Each row uses the same category weights for both groups.

| 怎么重算 / Recalculation | 有变更 / Changed | 无变更 / Unchanged | 相差多少个百分点 / Difference in percentage points |
|---|---:|---:|---:|
| 按全部适用规则检查 / All applicable checks | 6.57% | 3.14% | +3.43 |
| 只检查有效次数与记录是否存在 / Count and presence checks only | 6.43% | 3.00% | +3.44 |
| 同一项目内完全相同的事件只留一条，再检查 / Remove exact repeated rows and recheck | 6.14% | 3.05% | +3.09 |
| 排除取消次数多于对应登记次数的项目，再检查 / Exclude items with more reversals than postings | 6.09% | 2.97% | +3.12 |

金额字段没有分别记录改前、改后的单价或数量。金额计算采用建单金额，并将登记金额减去对应冲销金额。复杂项目即使通过这套计算，实际金额仍可能需要凭证核实。

The log lacks separate old/new unit prices and quantities. The monetary checks use the creation amount and offset postings with reversal values. Complex items may still need documentary verification even when they pass these calculations.

**7. 去哪里看每笔记录和计算结果？ / Where can I inspect the results?**

| 文件 / File | 用途 / Purpose |
|---|---|
| [h1_cases.csv](results/h1_cases.csv) | 一行一个项目，含变更标记、有效次数、失败规则及源行号 / One row per item with changes, effective counts, failed rules and source row numbers |
| [h1_results.csv](results/h1_results.csv) | 按采购类别和是否变更汇总分母、未通过数及比例 / Group totals and failure rates by category and change history |
| [h1_selection.csv](results/h1_selection.csv) | 各类别有多少项目纳入，多少项目因什么原因排除 / Inclusion and exclusion counts |
| [estimates.json](results/estimates.json) | 合并结果、统计区间和复算结果 / Combined rates, intervals and recalculations |
| [run_analysis.py](run_analysis.py) | 从原始日志生成以上结果 / Code producing these outputs from the source log |
