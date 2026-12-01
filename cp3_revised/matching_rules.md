# Matching Rules · 怎样判断采购记录是否匹配？ / How matching is checked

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

**4. 再检查五条时间规则 / Five precedence checks**

同刻通过，只有严格早于前置活动才算倒序。这里的收票是企业内部 Record Invoice Receipt，建单是 Create Purchase Order Item。

Equal timestamps pass. A timing failure requires an event to occur strictly before its prerequisite. IR means internal invoice receipt, and PO means PO-item creation.

| 规则 / Rule | 正常条件 / Required order | 何时未通过 / Failure |
|---|---|---|
| T1 | PO ≤ GR | 任一收货发生在建单前 / GR before PO creation |
| T2 | PO ≤ IR | 任一内部收票发生在建单前 / IR before PO creation |
| T3 | GR ≤ 每次清账 / each clearance | 某次清账早于首次收货 / A clearance before the first GR |
| T4 | IR ≤ 每次清账 / each clearance | 某次清账早于首次内部收票 / A clearance before the first IR |
| T5 | GR ≤ IR | 收货后收票类别中，内部收票早于首次收货 / In invoice-after-GR, IR before the first GR |

两类三方匹配检查 T1–T4；收货后收票类别再检查 T5。寄售检查 T1，两方匹配仍在研究范围外。对同一项目每次清账都检查，先清账再补录的事实会一直保留，即使之后再次清账。缺少某种记录由次数规则标记，时间规则专门标记已观察到的明确倒序。

Both three-way categories use T1–T4; invoice-after-GR also uses T5. Consignment uses T1. Every clearance is checked, so later receipts or another clearance cannot erase an earlier reversal of order. Missing records are handled by count rules; timing checks flag observed strict reversals.

这是采购行层面的检查，要求该项目至少已有对应活动。多轮收货、发票的逐单据配对仍需要更多字段。规则使用项目的首次建单和首次收货／内部收票判断是否已经出现前置活动。

These are purchase-item-level checks for prerequisite presence. Matching each receipt or invoice round to a specific document requires further fields. The first PO, GR and IR times establish whether each prerequisite had appeared.

**5. 哪些项目算可以观察到结案？ / When is closure observable?**

三方匹配取末次 Clear Invoice，寄售取末次 Record Goods Receipt。如果之后又出现收货、内部收票、收货或收票冲销、后续发票登记或冲销、订单行删除或重启，就要看到新的结束活动才能纳入。与结束活动同刻的记录一并计入结案时状态，同刻本身通过顺序检查。

Three-way items use their last clearance and consignment their last GR. Later receipt postings, receipt reversals, subsequent invoices or reversals, deletion or reactivation require another closing milestone. Records tied with the milestone are included in the closure state; ties pass precedence checks.

即使项目因后续过账而无法纳入结案比较，已经发现的倒序仍保存在 h2_cases.csv 的 timing_failure 和 timing_failed_rules 中，单列核查，不混入已结案分母。这是根据现有日志判断结案。它依赖系统记录是否完整，两项假设都使用完整观测轨迹，没有额外的年份筛选。

Observed timing failures in excluded traces remain in h2_cases.csv for review, outside the closed-case denominator. Closure is inferred from the available records and depends on their completeness. Both analyses use the full observed history without an additional year filter.

**6. 金额怎么处理，哪里需要保留判断？ / Handling amounts**

净收货金额＝收货登记行金额之和－收货冲销行金额之和，收票同理。订单金额取唯一建单事件上的金额，代码按十进制数精确比较。

Net GR is the sum of GR posting amounts minus GR reversal amounts; IR is calculated the same way. The PO value comes from its single creation event. The code compares exact decimal values.

原始金额字段没有单列改前、改后价格或数量。在两类三方匹配中，已核查的改价、改量事件金额均与建单金额一致，不能从这一列还原真实金额版本。舍入、多轮交易及后续发票也会影响金额解释。

The source lacks separate old/new prices and quantities. Checked price/quantity-change events in the two three-way categories carry the same amount as creation. This does not reconstruct the effective financial version. Rounding, repeated transactions and subsequent invoices also affect interpretation.

所以结果同时保留“次数与时间检查”和“再加入金额后的检查”。保守判断中，次数或时间顺序已经失败的项目可确定未通过；两项通过但涉及冲销、价格数量币种变化、后续发票或多次登记的复杂项目，其金额标为待核。简单项目要求唯一建单、一次收货，三方匹配还要求一次内部收票，才能直接按金额算法判断。

Results retain both count-and-timing checks and full monetary checks. In the conservative classification, count or timing failures remain failures. Complex items passing both with reversals, changes, subsequent invoices or multiple postings have unknown monetary status. Direct amount assessment is limited to a single PO creation and one GR, plus one IR for three-way items, without those complications.

次数与金额规则参考 Meyer zu Wickern 等人的 Analysis and prediction of purchasing compliance using process mining 第 2.2 节。/ Count and monetary rules were adapted from that paper's §2.2. [BPI 数据来源 / Dataset](https://doi.org/10.4121/uuid:d06aff4b-79f0-45e6-8ec8-e19730c248f1)

[H1 · 订单变更 / Order changes](h1_analysis.md) · [H2 · 收货冲销 / GR cancellation](h2_analysis.md)
