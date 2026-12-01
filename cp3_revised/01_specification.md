# 先说明怎么算匹配，再检验 H1 / Matching rules and the H1 question

H1 看订单改价或改量，H2 看收货冲销。两项都问：有过这种活动的项目，到结案时是否更容易留下匹配差异？因此，先给“结案”和“未通过”一个共同定义。程序在 matching_rules.py 中实现这些定义。

H1 studies order changes and H2 studies GR cancellations. Both ask whether items with the activity are more likely to fail matching at observed closure. matching_rules.py implements the shared definitions below.

**1. 什么叫匹配？ / What does matching check?**

采购订单记录订购要求，收货登记说明交付情况，内部收票登记说明系统收到的发票。匹配就是按采购类别核对这些记录。一个项目至少一条适用规则未满足，就标为未通过；多条失败也只计一次。

Matching compares the order, goods-receipt and internal invoice-receipt records under the item's purchasing category. An item fails if any applicable rule is unmet, and it counts once even if several rules fail.

“潜在不合规”在本研究里指这套日志检查发现了差异。具体是否错付、损失多少，需要进一步核对业务凭证。

Potential non-compliance here means a discrepancy under the study's log checks. Establishing an erroneous payment or a loss requires transaction documents.

**2. 有效次数怎么算？ / Effective receipt counts**

~~~text
有效收货次数 / Effective GR = Record Goods Receipt − Cancel Goods Receipt
有效收票次数 / Effective IR = Record Invoice Receipt − Cancel Invoice Receipt
~~~

例如，登记收货一次再冲销一次，有效收货为零；随后重新登记一次，就恢复为一。这里数的是事件，假定一次冲销抵减一次对应登记。日志缺少逐单据对应关系时，这属于研究假定。

One GR followed by one GR cancellation gives zero effective GR. A replacement posting restores it to one. Counts refer to events, with one reversal assumed to offset one posting. Document-level pairing is not established by these counts.

**3. 两类三方匹配检查哪五条？ / Five checks for the three-way categories**

| 检查 / Check | 计算条件 / Condition | 想核对什么 / Purpose |
|---|---|---|
| 有效收货 / Valid GR | 有效收货次数 > 0 / Effective GR > 0 | 冲销后仍有收货依据 / A receipt remains after reversals |
| 有效收票 / Valid IR | 有效收票次数 > 0 / Effective IR > 0 | 冲销后仍有发票记录 / An invoice receipt remains |
| 次数一致 / Count agreement | 有效收货次数＝有效收票次数 / Effective GR = effective IR | 两边登记次数能对上 / Receipt counts agree |
| 订单与收票金额 / PO–IR amount | 建单金额×有效收票次数＝净收票金额 / PO creation value × effective IR = net IR | 按研究算法核对订单与发票 / Compare PO and invoice values |
| 收货与收票金额 / GR–IR amount | 净收货金额＝净收票金额 / Net GR = net IR | 货与票金额能对上 / Goods and invoice values agree |

寄售只检查有效收货大于零，以及“建单金额×有效收货次数＝净收货金额”。本日志的寄售发票流程在其他系统中处理。两方匹配无需收货，本次两个假设都排除这类项目。

Consignment requires positive effective GR and PO creation value × effective GR = net GR. Its invoice handling is outside this observed process. Two-way items require no GR and are excluded from both hypotheses.

**4. 哪些项目算可以观察到结案？ / When is closure observable?**

三方匹配取末次 Clear Invoice，寄售取末次 Record Goods Receipt。如果之后又出现收货、内部收票、收货或收票冲销、后续发票登记或冲销、订单行删除或重启，就要看到新的结束活动才能纳入。与结束活动同刻的冲销、删除或重启也会让结案不明确。

Three-way items use their last clearance and consignment their last GR. Later receipt postings, receipt reversals, subsequent invoices or reversals, deletion or reactivation require another closing milestone. Reversals, deletion or reactivation tied with that milestone also leave closure uncertain.

这是根据现有日志判断结案。它依赖系统记录是否完整，两项假设都使用完整观测轨迹，没有额外的年份筛选。

Closure is inferred from the available records and depends on their completeness. Both analyses use the full observed history without an additional year filter.

**5. 金额怎么处理，哪里需要保留判断？ / Handling amounts**

净收货金额＝收货登记行金额之和－收货冲销行金额之和，收票同理。订单金额取唯一建单事件上的金额，代码按十进制数精确比较。

Net GR is the sum of GR posting amounts minus GR reversal amounts; IR is calculated the same way. The PO value comes from its single creation event. The code compares exact decimal values.

原始金额字段没有单列改前、改后价格或数量。在两类三方匹配中，已核查的改价、改量事件金额均与建单金额一致，不能从这一列还原真实金额版本。舍入、多轮交易及后续发票也会影响金额解释。

The source lacks separate old/new prices and quantities. Checked price/quantity-change events in the two three-way categories carry the same amount as creation. This does not reconstruct the effective financial version. Rounding, repeated transactions and subsequent invoices also affect interpretation.

所以结果同时保留“次数检查”和“加入金额后的检查”。保守判断中，次数已经失败的项目可确定未通过；次数通过但涉及冲销、价格数量币种变化、后续发票或多次登记的复杂项目，其金额标为待核。简单项目要求唯一建单、一次收货，三方匹配还要求一次内部收票，才能直接按金额算法判断。

Results retain both count-only and full monetary checks. In the conservative classification, count failures remain failures. Count-passing complex items with reversals, changes, subsequent invoices or multiple postings have unknown monetary status. Direct amount assessment is limited to a single PO creation and one GR, plus one IR for three-way items, without those complications.

**6. H1 具体问什么？ / The H1 question**

**在可按日志判定结案的两类三方匹配项目中，结案前改过价格或数量的项目，最终未通过率是否更高？**

**Among observably closed three-way items, is the final matching failure rate higher for items with a price or quantity change before closure?**

- H0：给两组使用相同采购类别比例后，有变更组未通过率－无变更组未通过率≤0。
- HA：上述差值>0。
- H0: the category-weighted changed-minus-unchanged rate difference is ≤0.
- HA: that difference is >0.

建单起至结案前出现 Change Price 或 Change Quantity，就算有变更。两种活动都出现仍只计一个项目。结案后才变更的不倒算；如果只有结案同刻的候选变更，就排除该项目。H1 使用两类三方匹配，[H2](03_h2_specification.md) 另外包含寄售。

A price or quantity change from PO creation up to, but excluding, closure defines exposure. Both activities in one item count once. Later changes are outside this period, and change-only ties at closure are excluded. H1 uses the two three-way categories; H2 additionally includes consignment.

先按 Item Category 分开比较，再用全部入组项目的类别比例给两组加权。统计区间把同一订单的多个项目放在一起考虑。另用只看次数、去重、剔除负有效次数三种方法复算，检查结论是否受到金额假定或记录特点影响。

Compare within Item Category, then weight both groups using the eligible population's category shares. Intervals account for items sharing an order. Count-only, exact-deduplicated and nonnegative-count recalculations check sensitivity to amounts and record features.

H1、H2 都是探索性分析，当前定义形成前已经查看过数据。观察到两组不同，不足以确定是哪次操作造成了差异。H1 结果见 [结果报告](02_review.md)。

Both analyses are exploratory and were defined after prior data inspection. Group differences do not isolate which action caused the outcome. See the H1 results report.

规则参考 Meyer zu Wickern 等人的 Analysis and prediction of purchasing compliance using process mining 第 2.2 节。/ Rules were adapted from that paper's §2.2. [BPI 数据来源 / Dataset](https://doi.org/10.4121/uuid:d06aff4b-79f0-45e6-8ec8-e19730c248f1)
