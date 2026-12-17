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
5. Keep cases whose complete history falls in 2018-2019, check three-way cases at clearance, and report pending cases and consignment observations separately.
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

Both main comparisons use the two three-way categories and the same **183,128 cases with an observed clearance**. Rates are calculated within category, then combined using the same category proportions for both groups.

- **H1 - Order changes:** weighted failure rates are **9.47% with changes** and **4.36% without changes**, a **5.11 percentage-point** difference. Directions still differ by category, so H1 is not consistently supported across both categories. [H1 analysis](hypotheses/h1_analysis.md)
- **H2 - GR cancellation:** weighted failure rates are **60.42% with cancellation** and **4.53% without it**, a **55.88 percentage-point** difference. The cancellation group is higher in both three-way categories. [H2 analysis](hypotheses/h2_analysis.md)
- **Separate consignment observations:** 68 of 206 cases with cancellation have a nonpositive effective GR at the end of the recorded trace. These are observed issues, not confirmed final failures. Another 1,032 consignment cases have no receipt posting to assess.
- **Business recommendation:** review matching after changes and reversals, and retain earlier clearance discrepancies even when later records restore balance.

A failure means at least one study count or timing check was unmet at a recorded clearance. Equal timestamps pass. Counts describe logged events; identifying actual payment errors requires supporting records.

**What the hypotheses check**

Every original event must be in **2018 or 2019 UTC**. A case may span both years. Any event outside the range excludes the whole case, including events after the last clearance. Individual events are never cut out. The data overview and four process maps still use the full original log.

For the main comparisons, a three-way case needs at least one Clear Invoice. Related postings afterward **do not exclude it**. Evaluate the receipt state at every clearance, including tied records. One failed checkpoint makes one failed case. Later corrections do not erase earlier failures, and activities after the last clearance remain separate review flags.

Cases without clearance remain **pending**, with no main pass/fail verdict. Consignment is observed separately through the last recorded event; the last GR is not treated as proof of closure. Neither population is silently treated as passed or pooled into the clearance failure rates.

| Analysis | Population | Cases | Main finding |
|---|---|---:|---|
| H1 | Three-way cases with clearance | 183,128 | 9.47% vs 4.36%; opposite category directions |
| H2 | The same three-way clearance cases | 183,128 | 60.42% vs 4.53%; higher with cancellation in both categories |
| Pending | Three-way cases with no recorded clearance | 52,814 | Separate observations; no main failure rate |
| Consignment | Complete in-year original traces | 14,497 | Separate end-of-log receipt observations |

The [standalone pending analysis](pending_analysis/pending_analysis.md) separates the 52,814 never-cleared three-way cases into **25,302** with missing effective receipts, **643** with positive unequal receipt counts and **26,869** with positive equal receipt counts. It reports source-date coverage and observable case spans independently of H1/H2; no payment deadline is assumed.

Retaining later-posting cases adds **1,817** cases to the three-way comparison. Checking each clearance identifies **2,162** additional failures among previously included cases whose final count state had recovered. The detailed reports explain the assessment-method comparison and its denominators.

[Shared matching rules](hypotheses/matching_rules.md) | [H1 results](hypotheses/h1_analysis.md) | [H2 results and observations](hypotheses/h2_analysis.md)

**Two real case examples**

| Case |  After cancellation | Effective GR / IR at clearance |
|---|---|---:|
| 4507001475_00040 |  Record Goods Receipt posted again | **1 / 1** |
| 4507024319_00140 |  Delivery indicator changed; no replacement GR recorded | **0 / 1** |

The first restored count matching; the second retained a count mismatch at clearance. The evidence file preserves both complete original traces and row numbers.


Cancellation-only review would miss many discrepancies: 6,431 failures in the invoice-before-GR-permitted category had no GR cancellation. Basic matching should cover every applicable item, with reversal prompting an earlier review.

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
.venv/bin/python pending_analysis/run_pending.py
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
| `pending_analysis/` | Independent pending-case script, English report and results in its own results/ folder |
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
| [matching_rules.py](hypotheses/matching_rules.py) |  Shared year selection, clearance checks and receipt observations |  Called by H1/H2                                                                     |
| [run_h1.py](hypotheses/run_h1.py) |  Test H1                                                    | h1_cases.csv, h1_pending_cases.csv, h1_results.csv, h1_selection.csv, h1_estimates.json                                      |
| [run_h2.py](hypotheses/run_h2.py) | Test H2 and trace cases                           | h2_cases.csv, h2_results.csv, h2_estimates.csv, h2_clearance_checks.csv, h2_pending_results.csv, h2_consignment_results.csv, h2_selection.csv, h2_case_evidence.csv, h2_run.json |
| [run_pending.py](pending_analysis/run_pending.py) | Describe three pending receipt states and observable time spans | pending_analysis/results/: three case CSVs, group summaries, source-month counts and pending_run.json |


data/ holds source profiles and checks, results/ holds process counts, hypotheses/results/ holds hypothesis outputs, the Markdown reports explain the analysis, and visualizations/ holds figures.

The pending script fills [report_template.md](pending_analysis/report_template.md) to generate its report. Edit that template to change the wording without changing the calculations. Scripts retain short English docstrings and executable examples.

**Check the calculations**

~~~sh
PYTHONPATH=src:hypotheses .venv/bin/python -m doctest -v src/*.py hypotheses/*.py
.venv/bin/python -m unittest discover -s _internal_qa -p 'test_*.py'
.venv/bin/python _internal_qa/check_h1.py
.venv/bin/python _internal_qa/check_h2.py
.venv/bin/python -m doctest pending_analysis/run_pending.py
.venv/bin/python _internal_qa/check_pending.py
~~~

Function docstrings describe inputs, outputs and relevant assumptions. Examples beginning with >>> are executable doctests for amount comparisons, timestamp ties, receipt replacement and other behavior. 

Unit tests check timestamps, amounts, identifiers, adjacency counts and precedence cases, including ties, repeated clearances, later reversals, pending cases and consignment observations. The other scripts reconcile saved outputs and inspect source traces.

**AI use statement**

I used ChatGPT and Codex to assist with developing, debugging and testing. AI also helped explain purchasing-process concepts, discuss analysis methods, and draft English documentation and presentation materials. I directed the business questions and challenged the proposed assumptions, including the amount checks, case-selection conditions, and treatment of cases without invoice clearance. These discussions led to revisions to the analysis.
