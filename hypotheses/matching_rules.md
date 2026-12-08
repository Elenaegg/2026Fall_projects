# Matching Rules: do the purchasing records agree?

We check two things: **do the effective receipt counts match, and did the activities happen in the required order?** H1 and H2 use these same checks.

**1. Effective receipt count checks**

PO is the purchase-order item, GR is a recorded goods receipt, and IR is an internally recorded invoice receipt. Clear Invoice is the accounting clearance activity.

First subtract cancellations:

```text
Effective GR count = GR records − GR cancellations
Effective IR count = IR records − IR cancellations
```

For both three-way categories:

| Check | Plain-language question | Calculation |
|---|---|---|
| Valid GR | Is a goods receipt still recorded after cancellations? | Effective GR > 0 |
| Valid IR | Is an invoice receipt still recorded after cancellations? | Effective IR > 0 |
| Count agreement | Do the remaining receipt counts agree? | Effective GR = effective IR |

Both effective counts must be positive: two zero counts do not pass simply because they are equal. These are counts of recorded events, not quantities of physical goods.

For **consignment**, require positive effective GR. Invoice checks do not apply to its observed process.

**A note on the amount field.** Most cases repeat the same recorded amount across their events. This may reflect historical values being overwritten or a case-level value being reused, but the log does not confirm the mechanism. Since individual invoice amounts cannot be reliably established from these records, matching uses effective receipt counts and timing.

**2. Timing checks**

**Equal timestamps pass. Only an activity recorded strictly before its prerequisite fails.**

| Rule | What should happen? |
|---|---|
| T1 | Create the PO before recording goods receipt: PO ≤ GR. |
| T2 | Create the PO before recording invoice receipt: PO ≤ IR. |
| T3 | Record goods receipt before clearance: first GR ≤ each Clear Invoice. |
| T4 | Record invoice receipt before clearance: first IR ≤ each Clear Invoice. |
| T5 | For invoice-after-GR items, record goods receipt before invoice receipt: first GR ≤ IR. |

Both three-way categories use T1–T4. Invoice-after-GR also uses T5. Consignment uses T1. Missing receipts fail the count checks; a later receipt or another clearance does not erase an earlier timing failure.

**3. Which cases do we analyze?**

A case is one PO line item. It must meet **both** conditions:

- **Year:** every event in the complete original case falls in 2018 or 2019 UTC. A case can span both years. One event outside the range excludes the whole case; events are never cut out.
- **Closure:** a three-way case has a last Clear Invoice, or a consignment case has a last GR, with no related posting after that point. Related postings include receipts, receipt cancellations, subsequent invoices or their cancellations, and PO-item deletion or reactivation. Events at the ending timestamp are included.

**Closure does not mean matching passed.** We select cases first, then check them. H1 includes the two three-way categories. H2 also includes consignment. Both exclude two-way items, which require no GR.

Selection tables assign one reason per case, checking category, year, then closure. H1's case table contains included cases; H2's table retains every source case and its selection reason. The data overview and process maps use the full original log.

**4. How do we report the result?**

One failed applicable check makes the case fail. A case failing several checks still counts **once**. Failed rule names are kept for review.

Implemented in [matching_rules.py](matching_rules.py). The count checks were adapted from §2.2 of *Analysis and prediction of purchasing compliance using process mining* by Meyer zu Wickern and colleagues.

[H1: order changes](h1_analysis.md) · [H2: GR cancellation](h2_analysis.md)
