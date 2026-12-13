# Matching Rules

H1 and H2 ask whether **the receipt records match when an invoice is cleared**. We check effective receipt counts and activity order. The main comparisons use the two three-way categories. Consignment is reported separately because its invoicing process is outside this log.

**1. Effective receipt count checks**

PO is the purchase-order item, GR is Record Goods Receipt, and IR is Record Invoice Receipt. Clear Invoice is the accounting clearance activity.

```text
Effective GR = GR records - GR cancellations
Effective IR = IR records - IR cancellations
```

At each Clear Invoice timestamp, use only events recorded at or before that time:

| Check | Plain-language question | Condition |
|---|---|---|
| Valid GR | Is a goods receipt still recorded after cancellations? | Effective GR > 0 |
| Valid IR | Is an invoice receipt still recorded after cancellations? | Effective IR > 0 |
| Count agreement | Do the remaining receipt counts agree? | Effective GR = effective IR |

Each original case must contain exactly one PO creation, and it must already be recorded at the clearance checkpoint. Counts refer to recorded events, not physical quantities or matched invoice-document pairs. Repeated or partial processing can leave different case-level counts at a checkpoint; these checks identify records for review.

**A note on the amount field.** Most cases repeat the same recorded amount across their events. Historical overwriting or reuse of a case-level value may explain this, but the log does not confirm the mechanism. Matching therefore uses effective counts and timing.

**2. Timing checks**

Equal timestamps pass. Only a strict reversal fails.

| Rule | Required order |
|---|---|
| T1 | PO creation at or before GR. |
| T2 | PO creation at or before IR. |
| T3 | First GR at or before every Clear Invoice. |
| T4 | First IR at or before every Clear Invoice. |
| T5 | For invoice-after-GR items, first GR at or before IR. |

Both three-way categories use T1-T4; invoice-after-GR also uses T5. At each clearance, timing checks use the history available up to that timestamp. Missing receipts fail the count checks. A later receipt or later clearance cannot erase an earlier failed checkpoint.

**3. Which cases enter the main comparisons?**

- **Whole-case year condition:** every original event must fall in 2018 or 2019 UTC. A case may span both years. One event outside the range excludes the entire case, including when it occurs after the last clearance. Events are never trimmed.
- **Observed clearance:** a three-way case must contain at least one Clear Invoice. This provides a checkable point; it does not prove business closure or matching success.

Related postings after the last clearance **do not exclude the case**. They are retained through `post_clearance_postings`, `post_clearance_gr_cancellations` and `post_clearance_changes`. Whole-trace receipt balances and timing flags are also kept as observations.

Three-way cases without Clear Invoice receive `pending_clearance`. They have no main pass/fail outcome. Their observed changes, cancellations, missing records and explicit timing issues remain available for review. No observed clearance does not establish a final failure.

**4. How do we count failures and define groups?**

Evaluate every Clear Invoice event, including repeated clearances. All records with the same timestamp count at that checkpoint, regardless of their source row order. If any applicable check fails at any clearance, the case fails once.

- **H1:** Change Price or Change Quantity between PO creation and the last clearance defines the changed group, including ties.
- **H2:** Cancel Goods Receipt at or before the last clearance defines the cancellation group, including ties.

An activity after the last clearance remains visible but does not change the earlier exposure group or clearance state. A later correction can restore the last observed balance without removing an earlier failure. `gr_effective` and `ir_effective` describe the last clearance; `matching_failure` describes whether any clearance failed. The per-clearance table explains differences between these fields.

Compare groups within each category, then give both groups the same category proportions from the included sample. These are failure rates among observed cleared cases, not estimates of noncompliance across all purchases. Cases without clearance remain a separate population.

**5. Consignment observations**

Do not use the last GR as proof of closure. Retain all in-year consignment cases and observe their state at the last recorded event:

- Positive effective GR: a receipt remains in the log.
- Nonpositive effective GR after a GR or cancellation posting: an observed GR issue for review.
- No GR or cancellation posting: no receipt state to assess; no final pass/fail label.

Also retain T1 observations. Invoice checks do not apply. Cancellation groups use the complete recorded trace. Observation rates use cases with at least one GR or GR-cancellation posting. They describe the recorded state, do not establish business closure, and are not pooled into H2's clearance comparison.

**6. Traceable outputs**

[h1_cases.csv](results/h1_cases.csv) contains the main H1 cases; [h1_pending_cases.csv](results/h1_pending_cases.csv) retains its pending cases. [h2_cases.csv](results/h2_cases.csv) retains every source case and its selection or observation status. [h2_clearance_checks.csv](results/h2_clearance_checks.csv) records every checkpoint used by both main comparisons. Separate H2 tables summarize pending cases and consignment observations.

Implemented in [matching_rules.py](matching_rules.py). The data overview and process maps still use the complete original log.

[H1: order changes](h1_analysis.md) | [H2: GR cancellation](h2_analysis.md)
