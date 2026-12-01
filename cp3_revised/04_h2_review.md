# H2 · 收货被冲销过，最后更容易对不上账吗？ / GR cancellation and final matching

**结论：本次数据支持 H2，差异主要出现在两类三方匹配。** 有过收货冲销的项目，结案时未通过匹配规则的比例更高。值得复核的是冲销之后，有效收货和发票有没有重新对上。

**The results support H2, especially in the two three-way categories.** Items with GR cancellations have higher final matching failure rates. The practical review is whether the receipt and invoice records agree after the reversal.

**1. 最重要的比较 / The main comparison**

每格是“未通过项目数 / 组内项目数”，按各自采购类别适用的规则计算。一个项目失败多条仍只计一次。

Each cell shows failed items divided by the group total, using the category's applicable rules. Each item counts once.

| Item Category / 采购类别 | 无收货冲销 / No GR cancellation | 有收货冲销 / GR cancellation |
|---|---:|---:|
| 收货后收票 / Invoice after GR | 1,554 / 9,276 (**16.75%**) | 127 / 166 (**76.51%**) |
| 允许先收票 / Invoice before GR permitted | 4,082 / 171,142 (**2.39%**) | 524 / 928 (**56.47%**) |
| 寄售 / Consignment | 0 / 13,256 (**0%**) | 1 / 114 (**0.88%**) |

合计看，有取消组 1,208 个项目中，652 个未通过（53.97%）；无取消组 193,674 个项目中，5,636 个未通过（2.91%）。寄售只有一例未通过，需要单独看待。

In total, 652 of 1,208 cancelled items failed (53.97%), compared with 5,636 of 193,674 uncancelled items (2.91%). Consignment had only one failure and warrants separate interpretation.

给两组使用同一采购类别比例后，整体未通过率是 53.62% 对 2.92%，相差 50.71 个百分点。95% 统计区间为 43.93 至 57.48 个百分点，计算时考虑同一张订单下各行项目的关联。

Applying identical category weights gives 53.62% versus 2.92%, a difference of 50.71 percentage points. The 95% interval is 43.93–57.48 points, accounting for items sharing a purchase order.

**2. 两笔真实采购，差别出在哪？ / Two real items**

两笔都属于“允许先收票”类别，原始轨迹各有七条记录。它们都先登记了收货和发票，后来冲销收货。表中数字是每一步之后的“有效收货次数 / 有效收票次数”，时间均为 2018 年 UTC。

Both items belong to the invoice-before-GR-permitted category and have seven source events. Both initially recorded GR and IR before cancelling the GR. Numbers below are effective GR / effective IR after each step; dates are in 2018 UTC.

| 节点 / Step | 4507001475_00040 | 4507024319_00140 |
|---|---|---|
| 货票都已登记 / Both receipts recorded | 1 月 23 日，**1 / 1**，源行 41238 | 5 月 21 日，**1 / 1**，源行 546418 |
| 取消收货 / Cancel GR | 1 月 24 日，**0 / 1**，源行 41239 | 7 月 5 日，**0 / 1**，源行 546419 |
| 后续处理 / Next activity | 1 月 31 日重新收货，**1 / 1**，源行 41240 | 7 月 26 日更改交付标志，**0 / 1**，源行 546420 |
| 清账 / Clearance | 4 月 26 日，**1 / 1**，源行 41241 | 8 月 30 日，**0 / 1**，源行 546421 |

第一笔重新收货后，次数恢复匹配。按日志金额算法也未触发规则，保守口径下实际金额仍待核。第二笔直到清账都没有新的收货登记，更改交付标志没有增加有效收货次数，因此仅凭次数就能看到差异。

The first item restored count matching with a replacement GR. It also passed the logged-value checks, while its monetary status remains unknown under the conservative definition. The second reached clearance with zero effective GR and one effective IR. Changing the delivery indicator added no receipt, so its count mismatch is directly observable.

这两个案例展示为什么冲销后需要重查。分组发生率来自全部入组项目。[完整 14 条事件与源行号 / All 14 original events](results/h2_case_evidence.csv)

**3. 这意味着企业可以怎么做？ / What can a business do with this?**

有取消的 652 个未通过项目中，649 个仅靠次数和记录存在检查就已经未通过。冲销本身会扣减有效次数；重新登记或相应冲销发票后，差异可能消失。因此，建议在收货冲销发生时重新匹配，清账前复核仍未解释的差异。

Of the 652 cancelled items that failed, 649 already failed a count or presence rule. A reversal directly reduces the effective count, and replacement postings or invoice reversals may resolve the difference. Recheck matching after GR cancellation and investigate unexplained differences before clearance.

同时，在“允许先收票”类别中，无取消组仍有 4,082 个未通过项目。有取消组的 524 个只占该类别全部未通过项目的约 11.4%。因此，所有适用项目仍需要清账前的基本匹配，取消活动可以把检查时点提前。

The invoice-before-GR-permitted category still has 4,082 failures without GR cancellation. The 524 cancelled failures account for about 11.4% of that category's failures. Basic pre-clearance matching should cover all applicable items; cancellation can trigger an earlier check.

这些结果支持重点复核。判断实际是否错付、由谁或哪次操作造成差异，还需要凭证和更细的单据对应关系。

The results support targeted review. Establishing a payment error or its cause requires documents and more detailed transaction links.

**4. 记录问题会不会影响结果？ / Do record issues affect the result?**

有 387 个项目的某类冲销次数多于对应登记次数，其中 377 个位于收货取消组。剔除这 387 个项目后，调整后的率差从 50.71 降到 **24.52 个百分点**，95% 区间为 20.84 至 28.20。方向仍然相同，幅度受到这些记录明显影响。这项复算是在第一次结果出来后追加的。

In 387 items, a receipt-reversal count exceeded its corresponding posting count; 377 were in the GR-cancellation group. Excluding them reduced the adjusted difference from 50.71 to **24.52 points**, with a 95% interval of 20.84–28.20. The direction persisted, but these records materially affected the size. This check was added after the first run.

| 换一种方法重算 / Recalculation | 两组未通过率相差多少个百分点 / Adjusted difference in percentage points |
|---|---:|
| 只看次数和记录存在 / Count and presence checks only | +50.75 |
| 完全重复行只留一次后再查 / Remove exact duplicate rows | +51.27 |
| 再要求符合论文的结案次数条件 / Add paper completion-count conditions | +44.63 |
| 排除冲销比登记多的项目 / Exclude excess-reversal items | +24.52 |

如果复杂项目的金额保持待核，有取消组 559 个、无取消组 25,207 个的最终金额状态无法确定。把这些待定结果按最有利和最不利情况分配，调整后的观测率差范围为 +37.62 至 +97.10 个百分点。这个范围说明金额待定带来的不确定性，95% 统计区间则用于描述抽样波动。

Under the conservative monetary definition, 559 cancelled and 25,207 uncancelled items have unresolved monetary outcomes. Assigning those unknown outcomes to the most favorable or unfavorable possibilities gives an adjusted observed difference between +37.62 and +97.10 points. This range addresses unknown outcomes; the 95% interval addresses sampling variation.

**5. 我们用了哪些项目？ / Included items**

从 251,734 个原始项目中，排除两方匹配 1,044 个，以及结案无法确定的 55,808 个，留下 **194,882 个项目**，来自 **58,308 张订单**。结案不明中，53,850 个没有结束活动，1,923 个在结束后又有相关过账或重启等，35 个存在同刻不明。

Of 251,734 source items, 1,044 two-way items and 55,808 items with uncertain closure were excluded. The analysis retains **194,882 items from 58,308 orders**. Uncertain closure includes 53,850 missing endpoints, 1,923 later postings or reopenings and 35 ambiguous ties.

结案和金额算法见 [共同规则](01_specification.md)，分组方式见 [H2 定义](03_h2_specification.md)。本次使用完整轨迹，没有固定观察天数或额外年份限制。

The shared rules define closure and amounts; the H2 specification defines the groups. Full traces are used without a fixed follow-up duration or additional year filter.

**6. 去哪里核对？ / Where to inspect**

[逐项目明细 / Cases](results/h2_cases.csv) · [分组计数 / Groups](results/h2_results.csv) · [纳入排除 / Selection](results/h2_selection.csv) · [计算结果 / Calculations](results/h2_estimates.csv) · [生成代码 / Code](run_h2.py)
