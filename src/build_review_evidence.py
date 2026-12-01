"""Extract four complete source-case examples for review."""
import csv
import json
from collections import Counter
from itertools import groupby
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
        Keeps one distinct complete case for each of four review reasons,
        without limiting event rows. This selection
        is for inspection and does not estimate population failure rates.
    """
    # Select separate complete cases for the two amount patterns and early dates.
    selected = {}
    for row in csv.DictReader((ROOT / 'data/case_summary.csv').open()):
        if row['amount_distinct_count'] == '1' and int(row['Record Goods Receipt_count']) > 1 and 'constant_amount_multiple_receipts' not in selected.values():
            selected[row['case_id']] = 'constant_amount_multiple_receipts'
        if row['case_id'] not in selected and int(row['amount_distinct_count']) > 1 and 'changing_amount' not in selected.values():
            selected[row['case_id']] = 'changing_amount'
        if row['case_id'] not in selected and int(row['pre2018_event_count']) > 0 and 'pre2018_timestamp' not in selected.values():
            selected[row['case_id']] = 'pre2018_timestamp'
    evidence, counts, years, missing_cases = [], Counter(), Counter(), set()
    with (SOURCE / 'BPI_2019.csv').open(newline='', encoding='utf-8') as handle:
        for cid, group in groupby(enumerate(csv.DictReader(handle), 2),
                                  key=lambda pair: pair[1]['case:concept:name']):
            numbered = list(group)
            first = numbered[0][1]
            fingerprints = set()
            has_duplicate = False
            category = first['case:Item Category']
            expected = {'3-way match, invoice after GR': ('True', 'True'), '3-way match, invoice before GR': ('False', 'True'), '2-way match': ('False', 'False'), 'Consignment': ('False', 'True')}[category]
            counts['category_flag_inconsistent_cases'] += (first['case:GR-Based Inv. Verif.'], first['case:Goods Receipt']) != expected
            for number, row in numbered:
                fingerprint = tuple(row.values())
                has_duplicate |= fingerprint in fingerprints
                fingerprints.add(fingerprint)
                years[stamp(row['time:timestamp']).year] += 1
                counts['user_NONE_events'] += row['User'] == 'NONE'
                if not row['case:Spend area text']:
                    missing_cases.add(cid)
            # Select a separate duplicate case example and export every event, including first occurrences.
            if cid not in selected and has_duplicate and 'duplicate_event' not in selected.values():
                selected[cid] = 'duplicate_event'
            reason = selected.get(cid)
            if reason:
                evidence.extend({'csv_row': number, 'review_reason': reason, **row}
                                for number, row in numbered)
    # Save the original row number and review reason alongside the source fields.

    write_csv(ROOT / 'data/review_event_evidence.csv', evidence)
    result = {'counts': dict(counts), 'event_years': dict(years), 'cases_missing_spend_area': len(missing_cases), 'selected_case_reasons': selected, 'evidence_rows': len(evidence), 'evidence_rows_by_reason': dict(Counter(row['review_reason'] for row in evidence))}
    (ROOT / 'data/review_diagnostics.json').write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    run()
