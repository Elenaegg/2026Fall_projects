# H2 怎么检验收货冲销？ / Defining the GR-cancellation comparison

**H2 问的是：结案前出现过收货冲销的项目，最终未通过匹配规则的比例是否更高？**

**H2 asks whether items with a goods-receipt cancellation before closure have a higher final matching failure rate.**

先阅读 [共同 Matching Rules](01_specification.md)。H1 按订单变更分组，H2 按收货冲销分组，最终是否未通过都调用 matching_rules.py 判断。

Read the shared matching rules first. H1 groups by order changes and H2 by GR cancellation. Both call matching_rules.py to determine final failure.

**1. 比较哪些项目？ / Included items**

纳入两类三方匹配和寄售，使用各自完整轨迹。两方匹配不要求收货，排除。三方匹配用末次清账判断结案，寄售用末次收货；缺少结束活动、其后又有相关过账或存在冲销同刻等情况，按共同规则排除。没有固定 30 天、90 天或年份窗口。

Include both three-way categories and consignment using their full traces. Two-way items are excluded because GR is not required. Closure uses last clearance for three-way items and last GR for consignment, subject to the shared exclusions. There is no fixed 30-day, 90-day or calendar-year window.

**2. 怎样分组？ / The two groups**

- 有取消组：结案前至少出现一次 Cancel Goods Receipt。
- 无取消组：结案前没有出现该活动。
- Cancellation group: at least one Cancel Goods Receipt strictly before closure.
- No-cancellation group: no such activity before closure.

一个项目多次取消也只计一个项目。先取消、后来重新收货的项目仍在有取消组，最终是否匹配由完整记录决定。

Each item counts once regardless of cancellation repetitions. A cancelled item stays in that group even if it later receives a replacement GR; the final records determine whether it passes.

H0 是两组使用相同类别比例后的“有取消组－无取消组”未通过率差≤0；HA 是该差值>0。

H0 is a category-weighted cancellation-minus-no-cancellation failure-rate difference ≤0. HA is a difference >0.

**3. 未通过怎么算？ / The outcome**

用共同规则扣掉对应冲销次数，计算有效收货和收票，再检查该采购类别适用的次数和金额条件。至少一条失败就标记一次未通过。金额仍采用建单金额和冲销抵减的研究算法，复杂项目的金额可以保留为待核。

Apply the shared count and monetary rules after subtracting corresponding reversals. Any applicable failure flags the item once. Amounts use the declared creation-value/netting convention, with complex monetary cases marked unknown in the conservative classification.

**4. 为什么要分采购类别看？ / Why compare within category?**

三方匹配和寄售的收票要求不同，而且两组的类别构成可能不同。先列出每个类别的分母和未通过数，再给两组使用同一类别比例，算出整体差异。95% 统计区间考虑同一订单内多个项目之间的关联。

Receipt requirements and category mixes differ. Show each category's counts first, then give both groups the same category weights for the overall difference. The 95% interval accounts for items sharing an order.

**5. 还要怎样核对？ / Additional checks**

| 怎么重算 / Recalculation | 想回答什么 / Question |
|---|---|
| 只看有效次数和记录存在 / Count and presence only | 去掉金额算法后，两组是否仍有差异？ / Does the difference persist without amounts? |
| 完全相同事件只留一次 / Exact-row deduplication | 重复行是否放大了结果？ / Do repeated rows drive the result? |
| 再加论文的结案次数条件 / Paper completion-count filter | 采用更严格的次数条件筛选结案，结果会怎样？ / What if closure also requires the paper's count conditions? |
| 排除有效次数为负的项目 / Exclude negative effective counts | 冲销比登记还多的记录，对差异影响多大？ / How much do excess-reversal histories affect the result? |

论文额外条件是：收货后收票类别要求有效收票次数不少于有效收货次数；允许先收票类别要求两者相等。这会先筛掉部分失配项目，所以另列对照。

The additional paper conditions require effective IR ≥ GR for invoice-after-GR and equality for invoice-before-GR-permitted. They remove some count mismatches before analysis, so they are reported separately.

对于金额待核项目，还分别按“全都通过”和“全都失败”计算两端，了解金额无法确定时差异可以有多大。这个范围与统计区间用途不同。结果和两个真实案例见 [H2 结果报告](04_h2_review.md)。

Assigning unknown monetary outcomes to pass or fail gives a range of possible differences. This addresses unknown outcomes separately from sampling intervals. The results report includes that range and two real traces.

生成代码为 [run_h2.py](run_h2.py)，共同判定在 [matching_rules.py](matching_rules.py)。本项为看过数据后开展的探索性分析。/ The linked scripts produce this exploratory analysis, designed after data inspection.
