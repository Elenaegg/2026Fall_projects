# H2: GR cancellation and matching

**Conclusion: the results support H2.** Items with a GR cancellation have higher final failure rates in both three-way categories. Consignment has only one failure and needs to be read separately. The year restriction leaves this pattern unchanged.

**1. Question and groups**

Among closed three-way and consignment items whose complete event history falls in 2018–2019, is the final matching failure rate higher for items with a GR cancellation at or before closure?

- **H0:** the category-weighted cancellation-minus-no-cancellation failure-rate difference is ≤ 0.
- **HA:** that difference is > 0.

The cancellation group contains items with at least one Cancel Goods Receipt at or before closure, including equal timestamps. All other included items are in the no-cancellation group. Repeated cancellations count as one exposed item. A later replacement GR does not change group membership; it changes the final matching state.

**2. Scope and selection**

Every event in the original trace must fall in 2018 or 2019 UTC, **and** the case must meet the [closure rules](matching_rules.md). Both conditions are required. Whole cases are excluded rather than trimmed. Two-way items are outside H2 because GR is not required. Three-way closure uses the last Clear Invoice; consignment uses the last Record Goods Receipt, with the shared later-posting exclusions.

| Selection result | Cases |
|---|---:|
| Outside the hypothesis categories | 1,044 |
| At least one event outside 2018–2019 | 251 |
| No required ending activity | 53,846 |
| Related posting after the ending activity | 1,907 |
| Included: both year and closure conditions met | 194,686 |

The sample contains **194,686 items from 58,259 purchase orders**. Selection counts reconcile to all **251,734** source cases. Reasons are assigned in category, year, then closure order. Closure does not require passing the matching checks.

**3. Results by purchasing category**

| Item Category | No GR cancellation: failed / cases | GR cancellation: failed / cases |
|---|---:|---:|
| Invoice after GR | **16.74%** (1,547 / 9,242) | **76.88%** (123 / 160) |
| Invoice before GR permitted | **2.43%** (4,163 / 170,985) | **56.71%** (524 / 924) |
| Consignment | **0.00%** (0 / 13,255) | **0.83%** (1 / 120) |

Across the groups, **648 / 1,204 cancelled items (53.82%)** fail, compared with **5,710 / 193,482 items without cancellation (2.95%)**. These are unweighted totals.

To compare groups with the same category mix, apply the included sample's category proportions to both groups. The weighted failure rates are **53.85% with cancellation** and **2.96% without cancellation**: a difference of **50.89 percentage points**, with a purchase-order-grouped 95% interval of **44.12–57.65 points**.

**4. What is checked?**

The shared rules check effective receipt counts, amounts and timing. Equal timestamps pass. Only strict reversals fail. Any applicable failure counts the item once, even when several checks fail.

Of the included items, **79 have timing failures**: 70 clear before first GR and 9 before first internal invoice receipt. All are in the no-GR-cancellation group. Another **32** items have timing failures but later related postings, so they are excluded from the closed-case comparison. The full-source H2 table preserves these reasons and those on date-excluded traces.

**5. Two real items**

Both items are in the invoice-before-GR-permitted category. Each has seven original events, all in 2018. Counts below are effective GR / IR after the stated step.

| Step | 4507001475_00040 | 4507024319_00140 |
|---|---|---|
| Both receipts recorded | Jan 23: 1 / 1, source row 41238 | May 21: 1 / 1, source row 546418 |
| Cancel GR | Jan 24: 0 / 1, row 41239 | Jul 5: 0 / 1, row 546419 |
| Next activity | Jan 31: replacement GR, 1 / 1, row 41240 | Jul 26: delivery indicator changed, 0 / 1, row 546420 |
| Clearance | Apr 26: **1 / 1**, row 41241 | Aug 30: **0 / 1**, row 546421 |

The first restores count matching and passes the study's final checks. The second passes the timestamp checks because GR and IR occurred before clearance, but its cancelled GR was never replaced. It therefore fails the effective-count checks. [h2_case_evidence.csv](results/h2_case_evidence.csv) preserves both complete traces.

**6. Recalculations**

| Method | Included cases | Weighted difference, percentage points |
|---|---:|---:|
| Counts and timing | 194,686 | +50.93 |
| Exact duplicate rows kept once | 194,686 | +51.46 |
| Additional paper completion-count conditions | 189,302 | +44.83 |
| Exclude excess reversals | 194,299 | +24.66 |

There are **387** items with more reversals than corresponding postings; **377** are in the cancellation group. Excluding these reduces the difference, while the cancellation group still has the higher rate.

The paper's additional count conditions require effective IR ≥ GR for invoice-after-GR and equality for invoice-before-GR-permitted. This is a separate comparison because it removes some count mismatches before testing the outcome. Every recalculation retains the whole-case 2018–2019 requirement.

**7. Business conclusion and files**

After a GR cancellation, check whether a replacement receipt or corresponding invoice reversal restores matching. Recheck unresolved differences before clearance. Of the 648 failed cancelled items, 645 fail counts or timing alone.

Basic matching should still cover every applicable item: the invoice-before-GR-permitted category contains **4,163 failures without a GR cancellation**. Consignment's one failure should not be presented as broad evidence for that category.

- [h2_cases.csv](results/h2_cases.csv): all original cases, selection reasons, row ranges and matching results where included.
- [h2_selection.csv](results/h2_selection.csv): selection counts and timing flags.
- [h2_results.csv](results/h2_results.csv): category/group counts for each recalculation.
- [h2_estimates.csv](results/h2_estimates.csv): weighted rates, differences and intervals.
- [h2_run.json](results/h2_run.json): source totals and year/closure settings.

Generated by [run_h2.py](run_h2.py), using [matching_rules.py](matching_rules.py).
