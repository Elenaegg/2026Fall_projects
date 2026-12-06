# H1: Order changes and matching

**Conclusion: the category-weighted comparison supports H1, but the two purchasing categories have opposite directions.** Changed items fail more often in the invoice-before-GR-permitted category and less often in invoice-after-GR. The year restriction leaves this overall pattern unchanged.

**1. Question and groups**

Among closed three-way items whose complete event history falls in 2018–2019, is the final matching failure rate higher for items with a price or quantity change?

- **H0:** the category-weighted changed-minus-unchanged failure-rate difference is ≤ 0.
- **HA:** that difference is > 0.

An item belongs to the changed group if Change Price or Change Quantity occurs from PO creation through closure, including equal timestamps. Both activities in the same item still count as one changed item. Later changes are outside this exposure period, but their timestamps still count when checking the whole-case year condition.

**2. Scope and selection**

Every original event must fall in 2018 or 2019 UTC, **and** the case must meet the [closure rules](matching_rules.md). Cases can span both years. Events are never individually removed to create an eligible case. H1 uses only the two three-way categories. Closure is checked before matching results are classified; matching failures remain in the comparison.

| Selection result | Cases |
|---|---:|
| Outside the hypothesis categories | 15,542 |
| At least one event outside 2018–2019 | 250 |
| No required ending activity | 52,814 |
| Related posting after the ending activity | 1,817 |
| Included: both year and closure conditions met | 181,311 |

Counts reconcile to all **251,734** source cases. Reasons are assigned in category, year, then closure order. The included sample contains **181,311 items from 52,141 purchase orders**, with **19,348 changed items (10.67%)** and **161,963 unchanged items**.

**3. Results by purchasing category**

| Item Category | Unchanged: failed / cases | Changed: failed / cases |
|---|---:|---:|
| Invoice before GR permitted | **2.29%** (3,525 / 154,061) | **6.51%** (1,162 / 17,848) |
| Invoice after GR | **19.64%** (1,552 / 7,902) | **7.87%** (118 / 1,500) |

Item Category is the original business classification. The category permitting invoice-first behavior also contains items that actually received goods first.

**4. How the comparison works**

Apply the shared count, amount and timing checks to each included item. Any applicable failure counts the item once. Compare changed and unchanged items within category, then give both groups the same category proportions from the full included sample. The interval calculation groups items belonging to the same purchase order.

The weighted rates are **6.58% changed** and **3.19% unchanged**: a difference of **3.39 percentage points**, with a 95% interval of **2.76–4.03 points**. These weighted rates differ from simply pooling all failed items across categories.

**5. Recalculations**

| Method | Changed | Unchanged | Difference, percentage points |
|---|---:|---:|---:|
| All applicable rules | 6.58% | 3.19% | +3.39 |
| Counts and timing | 6.44% | 3.04% | +3.40 |
| Exact duplicate rows kept once | 6.15% | 3.09% | +3.06 |
| Exclude excess reversals | 6.10% | 3.02% | +3.08 |

All comparisons use the same whole-case year requirement. The main finding remains category-dependent: a blanket statement that all changed orders fail more often would miss the lower failure rate in invoice-after-GR.

**6. Files**

- [h1_cases.csv](results/h1_cases.csv): one row per included item, with change flags, matching results and original row ranges.
- [h1_results.csv](results/h1_results.csv): category and change-group totals.
- [h1_selection.csv](results/h1_selection.csv): included and excluded case counts.
- [h1_estimates.json](results/h1_estimates.json): weighted results, intervals and analysis-year settings.

Generated from the original CSV by [run_h1.py](run_h1.py), using [matching_rules.py](matching_rules.py).
