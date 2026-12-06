# Purchasing Processes Map


Grouping each case's activity sequence shows which routes are common.   
This report introduces the BPI and Fluxicon paths, then shows the four BPI category maps. These maps use the full original log. The whole-case 2018–2019 and closure restrictions apply to H1/H2 only.

**1. The two dataset observed flows**

![BPI & Fluxicon Purchasing flows](../visualizations/process_models/bpi_fluxicon_overview.png)

**BPI.** The leading sequence in both three-way categories is PO-item creation → vendor creates invoice → goods receipt → internal invoice receipt → clearance. 

**Fluxicon.** This educational purchasing log's leading sequence covers 88 cases: requisition → quotations and comparison → supplier selection and terms → PO creation and confirmation → delivery → order release and payment approval → invoice submission and release → payment authorization and payment. 

The overview wording summarizes the observed paths. compare_processes.py computes the coverage table from the variants, using each log's own case denominator and activity labels.

| Recorded activity                | BPI 251,734 cases | Fluxicon / 608 cases |
|----------------------------------|------------------:|---:|
| Create requisition               |   46,592 (18.51%) | 608 (100%) |
| Create PO item or PO             |    251,734 (100%) | 413 (67.93%) |
| Record GR or deliver             |  234,479 (93.15%) | 413 (67.93%) |
|  Vendor creates or sends invoice |  209,946 (83.40%) | 413 (67.93%) |
|  Clear or pay invoice |  183,677 (72.96%) | 413 (67.93%) |

Coverage describes what is recorded [stage_coverage.csv](../results/reference/stage_coverage.csv). Here is [field descriptions](../results/reference/reference_profile.json), [activity rank](../results/reference/activity_profile.csv) and [variant summary](../results/reference/variant_summary.csv) for Fluxicon.

**2. Four purchasing flows based on 4 item categories**


| Item Category         |   Items |  Leading sequence  | Cases following it |
|--------------------------------|--------:|------------------------------------|-------------------:|
| 3-way match, invoice after GR  |  15,182 |  PO→GR→IR→clear     |     2,327 (15.33%) |
| 3-way match, invoice before GR | 221,010 |  PO→IR→GR→clear               |    47,959 (21.70%) |
| 2-way match                    |   1,044 |  PO→approval change |       226 (21.65%) |
| Consignment                    |  14,498 | PO→GR                  |     8,776 (60.53%) |


**3. Reading the maps**

A node is an activity. An arrow connects consecutive records within one item.   
PO→GR→IR contributes PO→GR and GR→IR, and each arrow's number counts occurrences across the category.

discover_processes.py counts original case sequences and adjacent events.   
Each map displays up to eight frequent activities and twelve frequent links between them.   
CSV outputs retain the complete counts. 


Map coverage is displayed edge occurrences divided by all edge occurrences.   
top1_case_share is the fraction of items following the leading complete sequence.   
They describe different aspects of the process.

**3-way match,Invoice after GR**

![Invoice after GR](../visualizations/process_models/after_gr_dfg.png)

**3-way match, invoice before GR/Invoice before GR permitted**

![invoice before GR](../visualizations/process_models/before_gr_dfg.png)

**2-way match**

![2-way match](../visualizations/process_models/two_way_dfg.png)

**Consignment**

![Consignment](../visualizations/process_models/consignment_dfg.png)

**4.From flows to hypotheses**



The full log includes 12,423 price-change, 21,449 quantity-change and 3,096 GR-cancellation events.   
These motivate H1 and H2. The shared matching rules define the outcome before the groups are compared.

[matching rules](../hypotheses/matching_rules.md) · [BPI Category counts](../results/discovery/group_summary.csv) · [BPI Variants](../results/discovery/variant_summary.csv) · [BPI Edges](../results/discovery/dfg_edges.csv)

[Discovery code](../src/discover_processes.py) · [Fluxicon processing code](../src/profile_reference.py) · [ Two dataset overview code](../src/compare_processes.py)
