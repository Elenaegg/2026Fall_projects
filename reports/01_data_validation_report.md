#  An overview of the BPI 2019 log


**The log records system activities from purchasing and order creation through receipts and clearance. 
A purchase order can contain multiple line items, that means a case contains multiple events. 
This page describes the log's size, business labels, activities and record features.**

**1. Size and unit of dataset**

| Measure |  Count |
|---|---:|
| Purchase documents | **76,349** | 
| Case  | **251,734** |
| Event  | **1,595,923** |
| Distinct activities | **42** |

one purchase doc could apply to multiple cases.  
For example, 2000000000_00001 identifies item 00001 in document 2000000000. 


The 21 fields totally to describe events, such as user, activity, time and amount, and item attributes, such as document, item, vendor, category and type.  
For detailed info about each field, pls check this [data_dictionary.csv](../data/data_dictionary.csv)

**2. Item Category  **


**Item Category describes the matching flow, with four source categories.** Counts below refer to cases.

| Item Category                                        | Case  |  Share |
|------------------------------------------------------|---:|---:|
| 3-way match, invoice before GR                       | 221,010 | 87.80% |
| 3-way match, invoice after GR  | 15,182 | 6.03% |
| Consignment                                   | 14,498 | 5.76% |
| 2-way match                               | 1,044 | 0.41% |


Three-way matching involves the purchase order (PO), goods receipt (GR) and invoice.  
Two-way matching requires no GR, and consignment invoicing is outside the observed process.   
These categories define the four process maps and the applicable **matching rules**.


**3.  Key recorded activities**

These are selected activities from the 42 labels. Counts refer to event rows, including repeated activities within a case.

| Activity                         |  Event count |
|----------------------------------|---:|
| Create Purchase Requisition Item | 46,592 |
| Create Purchase Order Item       | 251,734 |
| Vendor creates invoice           | 219,919 |
| Record Goods Receipt             | 314,097 |
| Record Invoice Receipt           | 228,760 |
| Clear Invoice                    | 194,393 |
| Change Price                     | 12,423 |
| Change Quantity                  | 21,449 |
| Cancel Goods Receipt             | 3,096 |
| Cancel Invoice Receipt | 7,096 |

 Price/quantity changes and GR cancellation are the leads investigated by H1 and H2.

**4. Dates and amounts**

Recorded event dates range from **1948-01-26 to 2020-04-09 UTC**, with most events in 2018.

|  Event year                | Events |
|----------------------------|---:|
|  Before 2018 | **318** |
| 2018                       | **1,550,468** |
| 2019                       | **45,135** |
| 2020                       | **2** |

318 条早期事件涉及 **264 个 Case**，包括 1948、1993、2001 等年份的记录。后续开展年度比较或计算业务时长时，需要明确日期范围并查看这些项目。当前 H1、H2 按完整轨迹检查匹配，没有额外年份筛选。

The 318 pre-2018 events belong to **264 cases**. Annual comparisons or duration calculations need an explicit date scope and review of these cases.   
Current H1 and H2 check full traces without an additional year filter.

The monetary attribute is Cumulative net worth (EUR). **247,102 cases (about 98.16%)** carry one distinct amount across their events, while **4,632** carry multiple values. There are **40,270 zero-amount events** and no negative-amount events. One amount can accompany multiple records, and price-change events have no separate old/new prices.

**5.  Records selected for review**

[review_event_evidence.csv](../data/review_event_evidence.csv) contains all events from four representative cases

| review_reason | What it shows                                                           |
|----|-------------------------------------------------------------------------|
| constant_amount_multiple_receipts | A full case with repeated GR and constant amounts                       |
| changing_amount | A full case with varying event amounts                                  |
| pre2018_timestamp | A full case containing pre-2018 events                                  |
| duplicate_event | A full case containing exact repeats, including their first occurrences |


**6. More detailed info for data itself**


| File | What it contains                                                                                                                |
|---|---------------------------------------------------------------------------------------------------------------------------------|
| **[case_summary.csv](../data/case_summary.csv)** | One row per item with event totals, core counts, first times and source rows.                                                   |
| **[data_dictionary.csv](../data/data_dictionary.csv)** | Field meanings, data types and interpretation notes.                                                                            |
| **[field_profile.csv](../data/field_profile.csv)** | Scope, blank and distinct-value counts                                                                                          |
| **[review_event_evidence.csv](../data/review_event_evidence.csv)** | The 4 traceable case examples.                                                                                                  |
| [validation_metrics.json](../data/validation_metrics.json) | Whole-log totals, frequencies, categories and reconciliation records. |
| [review_diagnostics.json](../data/review_diagnostics.json) |  Selection reasons, year counts and additional missing-field counts.               |
| [source_manifest.csv](../data/source_manifest.csv) |  Source CSV/XES names, sizes and signatures.                                               |


Continue with the [process maps](02_process_discovery_review.md), followed by the shared [matching rules](../cp3_revised/matching_rules.md).
