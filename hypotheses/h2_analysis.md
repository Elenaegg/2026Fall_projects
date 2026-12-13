# H2: GR cancellation and matching at clearance

**Conclusion: the results support H2 in both three-way categories.** Cases with a GR cancellation at or before the last clearance fail the clearance checks more often. Consignment is a separate end-of-log observation, not part of the weighted clearance comparison.

**1. Question and groups**

Among three-way cases with an observed clearance and all original events in 2018-2019, do cases with GR cancellation fail the matching checks more often?

- **H0:** Cases with GR cancellation do not have a higher matching failure rate.
- **HA:** Cases with GR cancellation have a higher matching failure rate.

The cancellation group has at least one Cancel Goods Receipt at or before the last Clear Invoice, including ties. A later Record Goods Receipt may restore matching but does not change this group membership. Cancellations after the last clearance are kept as separate review flags and do not rewrite an earlier clearance state.

**2. Scope and selection**

Keep the whole-case year condition: every original event must be in 2018 or 2019 UTC. Include a three-way case when at least one clearance is recorded. Related postings afterward do not exclude it. Cases without clearance have no main matching verdict. The last GR is not used to infer consignment closure. See [matching rules](matching_rules.md).

| Selection or observation result | Cases |
|---|---:|
| Two-way items outside scope | 1,044 |
| At least one original event outside 2018-2019 | 251 |
| Three-way cases without clearance; retained as pending | 52,814 |
| Three-way cases in the main clearance comparison | 183,128 |
| Consignment cases retained for separate observation | 14,497 |

The main sample contains **183,128 cases from 52,906 purchase documents** and **193,308 Clear Invoice events**. It has **1,174 cases with cancellation** and **181,954 without cancellation**. These results describe observed clearance cases, not all procurement activity.

**3. Results by purchasing category**

| Item Category | No GR cancellation: failed / cases | GR cancellation: failed / cases |
|---|---:|---:|
| Invoice after GR | **19.03%** (1,794 / 9,429) | **81.54%** (159 / 195) |
| Invoice before GR permitted | **3.73%** (6,431 / 172,525) | **59.24%** (580 / 979) |

Check counts and timing at every clearance. Count a case once if any checkpoint fails. Later receipts cannot repair the earlier recorded checkpoint. The per-clearance CSV retains the timestamp, balances and failed rules for each check.

Using the included sample's category proportions for both groups, the weighted failure rates are **60.42% with cancellation** and **4.53% without cancellation**, a difference of **55.88 percentage points**.

**4. What changes when later postings are retained?**

| Three-way comparison | Cases | With cancellation | Without cancellation | Difference, percentage points |
|---|---:|---:|---:|---:|
| Strict endpoint restriction; counts at last clearance | 181,311 | 57.66% | 3.04% | +54.62 |
| Retain later postings; check every clearance | 183,128 | 60.42% | 4.53% | +55.88 |

The reference row uses only the two three-way categories so the category scope is comparable. The previously reported 53.75% versus 2.83% also included consignment; it is not a direct comparison with the clearance-only rates above.

The main sample retains **1,817 cases** with related postings after the last clearance. In **33** of them, a GR cancellation occurs after that clearance. These later events remain visible in the case table rather than removing the case from the analysis. They do not retrospectively change its earlier clearance outcome.

**5. Cases without clearance and consignment**

The **52,814** pending three-way cases remain visible in the case and pending-summary tables. Their observed cancellations, missing records and timing issues are retained, but they are not labelled passed or failed. **1,043** of these cases contain a GR cancellation. No observed clearance can mean processing is incomplete, not necessarily noncompliance.

For consignment, observe the complete in-year trace through its last event without claiming closure:

| Observed GR cancellation | All cases | Cases with GR or GR-cancellation postings | No receipt posting | Observed GR/timing issues | Issue rate among receipt-posting cases |
|---|---:|---:|---:|---:|---:|
| No | 14,291 | 13,259 | 1,032 | 0 | 0.00% |
| Yes | 206 | 206 | 0 | 68 | 33.01% |

The **68** flagged consignment observations have nonpositive effective GR. They are review signals at the end of the recorded trace; actual completion is unknown. The **1,032** cases with no receipt posting have no observed receipt-state verdict. The endpoint-restricted cancellation subset had only 1 flagged case out of 120; retaining all in-year observations exposes many states that the endpoint restriction omitted. Consignment rates are not pooled into the main H2 estimate.

**6. Two real cases**

Both examples are in the invoice-before-GR-permitted category. Counts are effective GR / IR.

| Step | 4507001475_00040 | 4507024319_00140 |
|---|---|---|
| Both receipts recorded | Jan 23: 1 / 1, source row 41238 | May 21: 1 / 1, source row 546418 |
| Cancel Goods Receipt | Jan 24: 0 / 1, row 41239 | Jul 5: 0 / 1, row 546419 |
| Next activity | Jan 31: Record Goods Receipt, 1 / 1, row 41240 | Jul 26: Change Delivery Indicator, 0 / 1, row 546420 |
| Clear Invoice | Apr 26: **1 / 1**, row 41241 | Aug 30: **0 / 1**, row 546421 |

The first restores count matching before its clearance and passes. The second has no new GR and fails the clearance count checks. [h2_case_evidence.csv](results/h2_case_evidence.csv) preserves both complete original traces.

**7. Business conclusion and files**

A GR cancellation should trigger a matching review. Check whether a new receipt or a corresponding invoice correction is needed. The higher failure rate in both three-way categories remains after retaining later-posting cases and reviewing every clearance. Keep pending cases and consignment observations visible as separate review populations.

- [h2_cases.csv](results/h2_cases.csv): every source case, with selection/observation status, main results where assessable and later-activity flags.
- [h2_clearance_checks.csv](results/h2_clearance_checks.csv): one row per clearance event, supporting both main hypotheses.
- [h2_selection.csv](results/h2_selection.csv): source-case counts and whole-trace timing observations by status.
- [h2_results.csv](results/h2_results.csv): main three-way category/group counts and rates.
- [h2_estimates.csv](results/h2_estimates.csv): overall weighted three-way rates and their difference.
- [h2_pending_results.csv](results/h2_pending_results.csv): observed records in cases without clearance, with no failure rate.
- [h2_consignment_results.csv](results/h2_consignment_results.csv): separate end-of-log GR observations and their explicit denominators.
- [h2_run.json](results/h2_run.json): source totals, year condition and assessment settings.

Generated by [run_h2.py](run_h2.py), using [matching_rules.py](matching_rules.py).
