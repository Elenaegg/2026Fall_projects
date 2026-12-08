# H1: Order changes and matching

**Conclusion: the relationship between order changes and matching failures depends on the purchasing category.** Changed items fail more often in the invoice-before-GR-permitted category and less often in invoice-after-GR.

**1. Question and groups**

Among closed three-way items whose complete event history falls in 2018–2019, is the final matching failure rate higher for items with a price or quantity change?

- **H0:** the category-weighted changed-minus-unchanged failure-rate difference is ≤ 0.
- **HA:** that difference is > 0.

An item belongs to the changed group if Change Price or Change Quantity occurs from PO creation through closure, including equal timestamps. Both activities in the same item still count as one changed item. Later changes are outside this exposure period, but their timestamps still count when checking the whole-case year condition.

**2. Scope and selection**

Every original event must fall in 2018 or 2019 UTC, **and** the case must meet the [closure rules](matching_rules.md). Cases can span both years. Events are never individually removed to create an eligible case. H1 uses only the two three-way categories. Closure is checked before matching results are classified; matching failures remain in the comparison.

Counts reconcile to all **251,734** source cases. Reasons are assigned in category, year, then closure order. The included sample contains **181,311 items from 52,141 purchase orders**, with **19,348 changed items (10.67%)** and **161,963 unchanged items**.

**3. Results by purchasing category**

| Item Category | Unchanged: failed / cases | Changed: failed / cases |
|---|---:|---:|
| Invoice before GR permitted | **2.23%** (3,436 / 154,061) | **6.39%** (1,140 / 17,848) |
| Invoice after GR | **17.91%** (1,415 / 7,902) | **7.47%** (112 / 1,500) |

Item Category is the original business classification. The category permitting invoice-first behavior also contains items that actually received goods first.

**4. Conclusion**

**H1 is not consistently supported across purchasing categories.** Changed cases have a higher failure rate when invoices are permitted before GR (**6.39% vs 2.23%**), but a lower rate in the invoice-after-GR category (**7.47% vs 17.91%**).

Businesses should review order changes according to the purchasing category and check whether receipt records still match before invoice clearance.  

**5. Files**

- [h1_cases.csv](results/h1_cases.csv): one row per included item, with change flags, matching results and original row ranges.
- [h1_results.csv](results/h1_results.csv): category and change-group totals.
- [h1_selection.csv](results/h1_selection.csv): included and excluded case counts.
- [h1_estimates.json](results/h1_estimates.json): weighted rates, their difference and analysis-year settings.

Generated from the original CSV by [run_h1.py](run_h1.py), using [matching_rules.py](matching_rules.py).
