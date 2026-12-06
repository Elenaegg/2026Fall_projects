# Matching Rules: do the purchasing records agree?

We check two things: **do the counts and amounts match, and did the activities happen in the required order?** H1 and H2 use these same checks.

**1. Count and amount checks**

PO is the purchase-order item, GR is a recorded goods receipt, and IR is an internally recorded invoice receipt. Clear Invoice is the accounting clearance activity.

First subtract cancellations:

```text
Effective GR count = GR records − GR cancellations
Effective IR count = IR records − IR cancellations
```

One receipt followed by one cancellation leaves zero effective receipts. Recording a replacement restores the count to one. These are event counts, not numbers of physical units.

For both three-way categories:

| Check | Plain-language question | Calculation |
|---|---|---|
| Valid GR | Is a goods receipt still recorded after cancellations? | Effective GR > 0 |
| Valid IR | Is an invoice receipt still recorded after cancellations? | Effective IR > 0 |
| Count agreement | Do the remaining receipt counts agree? | Effective GR = effective IR |
| PO–IR amount | Does the recorded invoice value match the study's order-value calculation? | PO creation value × effective IR = net IR value |
| GR–IR amount | Do the net goods and invoice values agree? | Net GR value = net IR value |

Net value means the sum of receipt-event values minus the sum of the corresponding cancellation values. PO value is taken from the single PO-creation event. The PO–IR comparison applies when effective IR is positive; zero or negative IR already fails the valid-IR check.

For **consignment**, check positive effective GR and PO creation value × effective GR = net GR value. Invoice checks do not apply to its observed process.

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

Implemented in [matching_rules.py](matching_rules.py). Count and amount checks were adapted from §2.2 of *Analysis and prediction of purchasing compliance using process mining* by Meyer zu Wickern and colleagues.

[H1: order changes](h1_analysis.md) · [H2: GR cancellation](h2_analysis.md)
