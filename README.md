# ERP Process Mining & Operational Controls Research

**This project uses event logs to understand procurement processes and identify potential internal control problems.**

**The data**

| Dataset  | Events | Cases | Activities | Role                                                                                      |
|---|---|---|------------|-------------------------------------------------------------------------------------------|
| BPI Challenge 2019 | 1,595,923 | 251,734 purchase-order items |          42 | H1/H2 / Validation, category maps and both hypotheses                                     |
| Fluxicon Purchasing  | 9,119 | 608 cases |          21 |  Purchasing flow and recorded activity coverage |


[BPI dataset and citation](https://research.tue.nl/p/en/datasets/bpi-challenge-2019) · [Fluxicon event log](https://fluxicon.com/academic/material/)

**From events to business processes**

1. Check whether CSV conversion preserved the supplied XES.
2. Group events by item, retaining counts, timestamps and source rows.
3. Count complete paths and adjacent activities, then draw four BPI category maps.
4. Describe Fluxicon's route and calculate activity coverage.
5. Define matching rules and compare only closed cases whose complete original history falls in 2018–2019.
6. Inspect two original cases to explain the proposed control.

![BPI & Fluxicon purchasing flows ](visualizations/process_models/bpi_fluxicon_overview.png)


 The four BPI maps are generated from raw adjacent-event counts, displaying frequent activities and frequent links. 

| BPI Item Category        | Cases  | Map  |
|--------------------------|---:|---|
| 3-way, invoice after GR  | 15,182 | [View](visualizations/process_models/after_gr_dfg.png) |
| 3-way, invoice before GR | 221,010 | [View](visualizations/process_models/before_gr_dfg.png) |
| 2-way, no GR             | 1,044 | [View](visualizations/process_models/two_way_dfg.png) |
| Consignment              | 14,498 | [View](visualizations/process_models/consignment_dfg.png) |

[Process report](reports/02_process_discovery_review.md) · [BPI Category counts](results/discovery/group_summary.csv) · [2 dataset activity coverage](results/reference/stage_coverage.csv)

**Findings**

This section and the hypothesis summary below both use category-weighted overall rates. Rates are calculated within each purchasing category, then combined using the same category proportions for both groups. Category-specific rates are shown in the detailed reports.

- **H1 — Order changes** Overall weighted rates are **6.44% with changes** and **3.04% without changes**. The category-specific directions differ. [H1 category results](hypotheses/h1_analysis.md)
- **H2 — GR cancellation** Overall weighted rates are **53.75% with GR cancellation** and **2.83% without it**. Differences are mainly in the three-way categories. [H2 category results](hypotheses/h2_analysis.md)
- **Business recommendation** Recheck after reversals, apply basic matching before clearance and investigate unresolved differences.


A failure means at least one study matching rule was unmet.   
Effective receipt counts and timing are defined explicitly. Equal timestamps pass; strict precedence reversals fail.
Establishing actual payment errors or losses requires supporting documents. Both analyses are exploratory and were defined after prior inspection.

**What the hypotheses check**

Both hypotheses require two independent conditions: **every original event is in 2018 or 2019 UTC**, and **the case meets the closure rules**. A case may span both years. Any event outside the range excludes the whole case; individual events are not cut out. Closure is assessed before matching and does not mean the case passed. The data overview and four process maps still describe the full original log.

The shared rules check positive effective receipts, agreement between GR and IR counts, and activity order. Consignment uses its applicable GR checks. Effective counts subtract reversals from postings. A case fails once if any applicable rule is unmet. Closure uses last clearance for three-way items and last GR for consignment, with later-posting exclusions. Tied events count at closure, and later postings cannot erase an earlier timing failure.

| Hypothesis | Question  | Sample  | Overall weighted finding  |
|---|---|---|---|
| H1 | Do changed items fail more often? | 181,311 three-way items |  6.44% vs 3.04% after category weighting, with opposite category directions |
| H2 |  Do cancelled items fail more often? | 194,686 three-way and consignment items | 53.75% vs 2.83% after category weighting, mainly in three-way items |

The weighted differences are **3.40 percentage points for H1** and **50.93 percentage points for H2**.

[ H1 results](hypotheses/h1_analysis.md) · [H2 analysis and cases](hypotheses/h2_analysis.md)

**Two real case examples**

| Case |  After cancellation | Effective GR / IR at clearance |
|---|---|---:|
| 4507001475_00040 |  Replacement GR posted | **1 / 1** |
| 4507024319_00140 |  Delivery indicator changed; no replacement GR recorded | **0 / 1** |

The first restored count matching; the second retained a count mismatch at clearance. The evidence file preserves both complete original traces and row numbers.


Cancellation-only review would miss many discrepancies: 4,052 failures in the invoice-before-GR-permitted category had no GR cancellation. Basic matching should cover every applicable item, with reversal prompting an earlier review.

**Run the project**

The code runs locally, using the dependencies pinned in requirements.txt.

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
~~~

Prepare BPI_2019.csv and BPI_Challenge_2019.xes separately. The CSV must use the project's XES-aligned schema. The Fluxicon archive is expected at _internal_qa/papers/PurchasingExample.csv.zip.

**Configure the source paths on another computer.** These scripts currently contain local BPI paths:

| File  | Setting                        |
|---|--------------------------------|
| src/build_review_evidence.py | SOURCE, BPI Source directory   |
| src/discover_processes.py | SOURCE, BPI Source CSV         |
| hypotheses/matching_rules.py | DEFAULT_SOURCE, BPI Source CSV |

H1 accepts a CSV via --source; validation accepts a source directory. Other analysis scripts use the settings above. Discovery also uses a macOS Arial Unicode font path; configure an available font in plot_graph() on another system.

Run from the repository root, replacing the source directory in the first command.

~~~sh
.venv/bin/python src/validate_data.py --source /path/to/BPI_source --output data
.venv/bin/python src/build_review_evidence.py
.venv/bin/python src/discover_processes.py
.venv/bin/python src/profile_reference.py
.venv/bin/python src/compare_processes.py
.venv/bin/python hypotheses/run_h1.py
.venv/bin/python hypotheses/run_h2.py
~~~

**Project layout**

| Folder | Contents |
|---|---|
| `src/` | Python scripts for data preparation, process discovery and the two-log overview |
| `data/` | BPI data profiles, field descriptions and selected review records |
| `results/discovery/` | BPI process and path statistics |
| `results/reference/` | Fluxicon statistics and the two-log coverage table |
| `hypotheses/` | Shared matching rules, H1/H2 scripts and their explanations |
| `hypotheses/results/` | H1/H2 case tables, group results and calculation records |
| `reports/` | Data overview and process-map explanations |
| `visualizations/process_models/` | Generated PNG and SVG figures |
| `_internal_qa/` | Unit tests and independent result checks |

**Code and outputs**

| Script  | Purpose                                                                   | Main outputs                                                                                        |
|---|---------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| [validate_data.py](src/validate_data.py) |  Validate and summarize                           | data/case_summary.csv, field_profile.csv, validation_metrics.json, source_manifest.csv              |
| [build_review_evidence.py](src/build_review_evidence.py) |  Extract review examples                                | data/review_event_evidence.csv, review_diagnostics.json                                             |
| [discover_processes.py](src/discover_processes.py) |  Discover BPI flows                                | results/discovery/, visualizations/process_models/                                                  |
| [profile_reference.py](src/profile_reference.py) | Profile Fluxicon                                          | results/reference/  reference_profile.json, activity_profile.csv, variant_summary.csv               |
| [compare_processes.py](src/compare_processes.py) | Activity coverage and overview                           | stage_coverage.csv, bpi_fluxicon_overview.png                                                       |
| [matching_rules.py](hypotheses/matching_rules.py) |  Shared year, closure, count and timing rules |  Called by H1/H2                                                                     |
| [run_h1.py](hypotheses/run_h1.py) |  Test H1                                                    | h1_cases.csv, h1_results.csv, h1_selection.csv, h1_estimates.json                                      |
| [run_h2.py](hypotheses/run_h2.py) | Test H2 and trace cases                           | h2_cases.csv, h2_results.csv, h2_selection.csv, h2_estimates.csv, h2_case_evidence.csv, h2_run.json |


data/ holds source profiles and checks, results/ holds process counts, hypotheses/results/ holds hypothesis outputs, the Markdown reports explain the analysis, and visualizations/ holds figures.

**Check the calculations**

~~~sh
PYTHONPATH=src:hypotheses .venv/bin/python -m doctest -v src/*.py hypotheses/*.py
.venv/bin/python -m unittest discover -s _internal_qa -p 'test_*.py'
.venv/bin/python _internal_qa/check_h1.py
.venv/bin/python _internal_qa/check_h2.py
~~~

Function docstrings describe inputs, outputs and relevant assumptions. Examples beginning with >>> are executable doctests for amount comparisons, timestamp ties, receipt replacement and other behavior. 

Unit tests check timestamps, amounts, identifiers, adjacency counts and precedence cases, including ties and repeated clearances. The other scripts reconcile saved outputs and inspect source traces.
