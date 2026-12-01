# H2 · 收货被冲销过，最后更容易未通过检查吗？ / GR cancellation and matching

**结论：本次数据支持 H2，差异主要出现在两类三方匹配。** 取消之后，值得核查项目的有效收货、内部收票及清账顺序是否仍然符合规则。

**The results support H2, especially in the two three-way categories.** After a cancellation, review whether effective receipts and clearance timing still meet the rules.

先看[共同 Matching Rules](matching_rules.md)，本页合在一起说明分组、比较方法、结果和真实案例。/ The shared rules define matching. This page explains the groups, comparisons, findings and original traces.

**1. H2 问什么，怎么分组？ / Question and groups**

**结案前或同刻有过收货冲销的项目，最终未通过适用规则的比例是否更高？** / **Do items with a GR cancellation at or before closure fail the applicable checks more often?**

纳入两类三方匹配和寄售，使用各自完整轨迹。两方匹配不要求收货，排除。三方匹配用末次清账判断结案，寄售用末次收货；缺少结束活动、其后又有相关过账等情况，按共同规则排除。没有固定 30 天、90 天或年份窗口。

Include both three-way categories and consignment using their full traces. Two-way items are excluded because GR is not required. Closure uses last clearance for three-way items and last GR for consignment, subject to the shared exclusions. There is no fixed 30-day, 90-day or calendar-year window.

**怎样分组 / Groups**

- 有取消组：结案前或同刻至少出现一次 Cancel Goods Receipt。
- 无取消组：结案前及同刻没有出现该活动。
- Cancellation group: at least one Cancel Goods Receipt at or before closure.
- No-cancellation group: no such activity at or before closure.

一个项目多次取消也只计一个项目。先取消、后来重新收货的项目仍在有取消组，最终是否匹配由完整记录决定。

Each item counts once regardless of cancellation repetitions. A cancelled item stays in that group even if it later receives a replacement GR; the final records determine whether it passes.

H0 是两组使用相同类别比例后的“有取消组－无取消组”未通过率差≤0；HA 是该差值>0。

H0 is a category-weighted cancellation-minus-no-cancellation failure-rate difference ≤0. HA is a difference >0.

**2. 最重要的结果 / Main results**

| Item Category / 采购类别 | 无收货冲销 / No GR cancellation | 有收货冲销 / GR cancellation |
|---|---:|---:|
| 收货后收票 / Invoice after GR | 1,554 / 9,277 (**17.75%**) | 127 / 166 (**77.51%**) |
| 允许先收票 / Invoice before GR permitted | 4,168 / 171,170 (**3.44%**) | 524 / 928 (**57.47%**) |
| 寄售 / Consignment | 0 / 13,256 (**1.00%**) | 1 / 120 (**1.83%**) |

有取消组共 1,214 个项目，652 个未通过（53.71%）；无取消组 193,703 个，5,722 个未通过（2.95%）。寄售只有一例未通过，需要单独看待。两组都使用同一类别比例后，未通过率为 **54.62% 对 2.96%**，相差 **51.66 个百分点**，95% 区间为 43.88 至 57.43 个百分点。

There are 652 failures among 1,214 cancelled items (53.71%) and 5,722 among 193,703 uncancelled items (2.95%). Consignment has one failure. With identical category weights, rates are **54.62% versus 2.96%**, difference **51.66 points**, 95% interval 43.88–57.43 points.

**3. 哪些情况会未通过？ / What fails?**

用[共同规则](matching_rules.md)检查次数、金额和顺序。每次清账时所需收货和内部收票应已记录，收货、收票也应在建单之后。收货后收票类别另检查先收货再内部收票。同刻通过，明确倒序标记。多条失败仍只计一个项目。

Apply the shared counts, amounts and precedence checks. Every clearance needs the required receipts already recorded, receipts must follow PO creation, and invoice-after-GR also requires GR before IR. Ties pass; strict reversals fail. Each item counts once.

本次入组项目中，**80 个存在明确倒序**：70 个清账早于首次收货，10 个清账早于首次内部收票。它们都在无收货取消组。另有 **33 个**在末次清账之后仍有相关过账，因此未纳入结案比较，但其倒序原因保留在 h2_cases.csv 中，单列核查。

Among included items, **80 have strict timing failures**: 70 clear before first GR and 10 before first IR, all in the no-GR-cancellation group. Another **33** have later postings and remain outside the closure comparison; their timing reasons are retained in h2_cases.csv.

**4. 两笔真实采购 / Two real items**

两笔都属于允许先收票类别，各有七条原始记录。下表为每一步后的“有效收货次数 / 有效收票次数”，日期均为 2018 年 UTC。

Both are invoice-before-GR-permitted items with seven source events each. Counts are effective GR / IR after each step; dates use 2018 UTC.

| 节点 / Step | 4507001475_00040 | 4507024319_00140 |
|---|---|---|
| 货票都已登记 / Both receipts recorded | 1 月 23 日，1 / 1，源行 41238 | 5 月 21 日，1 / 1，源行 546418 |
| 收货冲销 / Cancel GR | 1 月 24 日，0 / 1，源行 41239 | 7 月 5 日，0 / 1，源行 546419 |
| 后续处理 / Next activity | 1 月 31 日重新收货，1 / 1，源行 41240 | 7 月 26 日更改交付标志，0 / 1，源行 546420 |
| 清账 / Clearance | 4 月 26 日，**1 / 1**，源行 41241 | 8 月 30 日，**0 / 1**，源行 546421 |

第一笔次数恢复匹配，也通过时间检查；日志金额算法未发现差异，保守口径下金额仍待核。第二笔已有收货和收票在清账之前，时间检查通过，但收货冲销后没有补回，清账时有效次数仍对不上。

The first restores count matching and passes timing. Its logged-value checks pass while the conservative monetary outcome remains unresolved. The second also passes timing because GR and IR appeared before clearance, but its cancelled GR was never replaced, leaving a count mismatch.

这展示时间和次数检查各自能发现什么。完整记录见 [h2_case_evidence.csv](results/h2_case_evidence.csv)。

These cases show why both timing and counts matter. The evidence file preserves all original events.

**5. 结论能用于什么控制？ / Practical use**

有取消的 652 个未通过项目中，649 个靠次数或时间规则即可识别。冲销本身会减少有效次数，后续重新登记或相应冲销发票可能补平差异。建议在收货冲销时重查，清账前复核仍未解释的差异。

Of 652 cancelled failures, 649 fail counts or timing without amounts. Cancellation directly reduces effective counts; replacement postings or invoice reversals may resolve the mismatch. Recheck after reversal and review unexplained differences before clearance.

允许先收票类别中，无取消组仍有 4,168 个未通过项目。只盯取消组会漏掉大量差异，因此所有适用项目仍需要基本匹配。观察到的差异需要凭证解释，当前记录无法直接确定是否实际错付。

The invoice-before-GR-permitted category has 4,168 failures without cancellation. Basic matching should cover all applicable items. Investigating actual payment errors requires supporting documents.

**6. 复核结果 / Recalculations**

387 个项目存在某类冲销次数超过对应登记次数，其中 377 个在取消组。剔除后调整率差为 **25.47 个百分点**，95% 区间 20.79 至 28.15。这些记录明显影响差异大小。

In 387 items, reversals exceed corresponding postings; 377 belong to the cancellation group. Excluding them gives **25.47 points**, 95% interval 20.79–28.15. These records materially affect the difference.

| 怎么重算 / Recalculation | 调整后的率差，百分点 / Adjusted difference |
|---|---:|
| 次数与时间顺序 / Counts and timing | +50.70 |
| 完全重复行只留一次 / Exact deduplication | +51.22 |
| 论文额外结案次数条件 / Additional paper completion conditions | +44.58 |
| 排除冲销多于登记 / Exclude excess reversals | +24.47 |

论文额外条件是：收货后收票类别要求有效收票次数不少于有效收货次数；允许先收票类别要求两者相等。这会先筛掉部分失配项目，所以另列对照。

The additional paper conditions require effective IR ≥ GR for invoice-after-GR and equality for invoice-before-GR-permitted. They remove some count mismatches before analysis, so they are reported separately.

金额待核项目有取消组 565 个、无取消组 25,153 个。按最有利和最不利情形分配这些结果，观测率差范围为 +37.60 至 +97.06 个百分点。这一范围反映金额待定的不确定性。

There are 565 unresolved monetary outcomes in the cancellation group and 25,153 in the other group. Assigning these unknowns gives an observed difference range of +37.60 to +97.06 points.

**7. 样本和文件 / Population and files**

从 251,734 个项目中，排除两方匹配 1,044 个，以及结案无法确定的 55,773 个，留下 **194,917 个项目**，来自 **58,320 张订单**。结案不明中，53,850 个缺少结束活动，1,923 个之后又有相关过账。使用完整轨迹，不另限年份。同刻活动计入结案时状态。

Of 251,734 items, 1,044 two-way and 55,773 uncertain-closure items are excluded, leaving **194,917 items from 58,320 orders**. Uncertain closure includes 53,850 missing milestones and 1,923 later postings. Full traces are used without a year filter; tied activities are included at closure.

[项目与时间失败原因 / Cases](results/h2_cases.csv) · [分组计数 / Groups](results/h2_results.csv) · [纳入排除与倒序数 / Selection and timing counts](results/h2_selection.csv) · [计算结果 / Estimates](results/h2_estimates.csv) · [代码 / Code](run_h2.py)
