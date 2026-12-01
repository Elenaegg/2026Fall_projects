"""Produce bounded source-event evidence and additional quality diagnostics."""
import csv
import json
from collections import Counter
from pathlib import Path
from validate_data import stamp, write_csv

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path('/Users/yidanhuang/PycharmProjects/ERP_Process_Mining')

def run() -> None:
    """Extract targeted source examples and whole-log quality counts.
    
    Returns:
        None. Writes review_event_evidence.csv and review_diagnostics.json
        under data, using case_summary.csv and the configured source CSV.
    Notes:
        Keeps two complete amount-pattern examples and up to 20 additional
        rows for each of early timestamps and exact repeats. This selection
        is for inspection and does not estimate population failure rates.
    """
    # EN: Choose one whole item for each amount pattern so reviewers can inspect its full history.
    # 中文：两种金额情况各挑一个项目：多次收货但金额恒定，以及金额发生变化。保留这些项目的完整轨迹。
    selected = {}
    for row in csv.DictReader((ROOT / 'data/case_summary.csv').open()):
        if row['amount_distinct_count'] == '1' and int(row['Record Goods Receipt_count']) > 1 and 'constant_amount_multiple_receipts' not in selected.values():
            selected[row['case_id']] = 'constant_amount_multiple_receipts'
        if int(row['amount_distinct_count']) > 1 and 'changing_amount' not in selected.values():
            selected[row['case_id']] = 'changing_amount'
    evidence, counts, years, missing_cases = [], Counter(), Counter(), set()
    last_case, fingerprints = None, set()
    for number, row in enumerate(csv.DictReader((SOURCE / 'BPI_2019.csv').open()), 2):
        cid = row['case:concept:name']
        # EN: Reset duplicate tracking for each item and check its category against the two receipt flags.
        # 中文：切换项目时重新记录已见事件，并核对类别与两个收货标志是否一致。
        if cid != last_case:
            fingerprints = set()
            last_case = cid
            category = row['case:Item Category']
            expected = {'3-way match, invoice after GR': ('True', 'True'), '3-way match, invoice before GR': ('False', 'True'), '2-way match': ('False', 'False'), 'Consignment': ('False', 'True')}[category]
            counts['category_flag_inconsistent_cases'] += (row['case:GR-Based Inv. Verif.'], row['case:Goods Receipt']) != expected
        # EN: Compare every field with earlier rows in this item and tally quality indicators across the whole log.
        # 中文：用全部字段检查本项目是否已有相同行，同时统计全日志的年份和缺失情况。
        fingerprint = tuple(row.values())
        duplicate = fingerprint in fingerprints
        fingerprints.add(fingerprint)
        years[stamp(row['time:timestamp']).year] += 1
        counts['user_NONE_events'] += row['User'] == 'NONE'
        if not row['case:Spend area text']:
            missing_cases.add(cid)
        # EN: Give whole-item examples priority. Of the remaining rows, sample up to 20 per reason, checking early dates first.
        # 中文：已选项目的全部行优先保留。其余行先查早于 2018 年，再查完全重复，两种原因各最多取 20 行。
        reason = selected.get(cid)
        if not reason and stamp(row['time:timestamp']).year < 2018 and counts['pre2018_samples'] < 20:
            reason = 'pre2018_timestamp'
            counts['pre2018_samples'] += 1
        if not reason and duplicate and counts['duplicate_samples'] < 20:
            reason = 'duplicate_event'
            counts['duplicate_samples'] += 1
        if reason:
            evidence.append({'csv_row': number, 'review_reason': reason, **row})
    # EN: Save the original row number and review reason alongside the source fields.
    # 中文：导出原始字段、源行号和选取原因，方便逐行回查。
    write_csv(ROOT / 'data/review_event_evidence.csv', evidence)
    result = {'counts': dict(counts), 'event_years': dict(years), 'cases_missing_spend_area': len(missing_cases), 'selected_case_reasons': selected, 'evidence_rows': len(evidence)}
    (ROOT / 'data/review_diagnostics.json').write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    run()
