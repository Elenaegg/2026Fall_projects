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

**2. Item Category**


**Item Category describes the matching flow, with four source categories.** Counts below refer to cases.

| Item Category                          | Case  |  Share |
|----------------------------------------|---:|---:|
| 3-way match, invoice receipt before GR | 221,010 | 87.80% |
| 3-way match, invoice receipt after GR  | 15,182 | 6.03% |
| Consignment                            | 14,498 | 5.76% |
| 2-way match,  no GR                    | 1,044 | 0.41% |


Three-way matching involves the purchase order (PO), goods receipt (GR) and invoice.  
Two-way matching requires no GR.   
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

The 318 pre-2018 events belong to **264 cases**. Some recorded years are 1948, 1993 and 2001. The original data and overview retain these records.

A closer look at the unusually early dates:

| Recorded year | Events | What the records contain |
|---|---:|---|
| 1948 | 10, across 5 cases in PO 4507004931 | Five Vendor creates invoice and five Vendor creates debit memo records, all dated Jan 26, 1948. The same cases have PO creation, receipts and clearance in 2018. |
| 1993 | 9, across 9 cases in PO 4507014062 | Nine Vendor creates invoice records dated May 18, 1993. Their PO creation, receipts and clearance are in 2018. |

These dates are inconsistent with the surrounding purchasing histories. The log does not identify whether they came from data entry, extraction or another processing step. All these cases are excluded from H1/H2 by the whole-case year condition.

For H1 and H2, every original event must be in **2018 or 2019 UTC**; any event outside those years excludes the whole case. Both main comparisons use **183,128 three-way cases with at least one Clear Invoice**, checking the state at every clearance. Related postings afterward do not exclude the case. The **52,814** three-way cases without clearance remain pending, without a main pass/fail label. The **14,497** in-year consignment cases are separate end-of-log observations, not inferred closed cases. See the [assessment rules](../hypotheses/matching_rules.md). The four process maps continue to use the complete original log.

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


Continue with the [process maps](02_process_discovery_review.md), followed by the shared [matching rules](../hypotheses/matching_rules.md).
