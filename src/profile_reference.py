"""Count activities and complete sequences in the Fluxicon purchasing example."""
import csv
import io
import json
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from validate_data import write_csv

ROOT = Path(__file__).resolve().parents[1]

def run() -> None:
    """Profile PurchasingExample.csv.zip and write activity and variant counts.

    Order events by completion time, with source rows breaking ties.
    """
    archive = ROOT / '_internal_qa/papers/PurchasingExample.csv.zip'
    with zipfile.ZipFile(archive) as handle:
        content = handle.read('PurchasingExample.csv')
    rows = list(csv.DictReader(io.StringIO(content.decode('utf-8-sig'), newline='')))
    cases, activities, missing = defaultdict(list), Counter(), Counter()
    invalid_order = 0
    # Check for blank fields and events ending before they start. Group activities by this dataset's own case ID.
    for number, row in enumerate(rows, 2):
        start = datetime.strptime(row['Start Timestamp'], '%Y/%m/%d %H:%M:%S.%f')
        end = datetime.strptime(row['Complete Timestamp'], '%Y/%m/%d %H:%M:%S.%f')
        invalid_order += end < start
        cases[row['Case ID']].append((end, number, row['Activity']))
        activities[row['Activity']] += 1
        missing.update({k:int(v=='') for k,v in row.items()})
    variants = Counter(tuple(e[2] for e in sorted(events)) for events in cases.values())
    out = ROOT / 'results/reference'
    out.mkdir(parents=True, exist_ok=True)

    result = {'source_url':'https://fluxicon.com/academic/material/files/PurchasingExample.csv.zip','publisher':'Fluxicon','events':len(rows),'cases':len(cases),'activities':len(activities),'fields':list(rows[0]),'blank_counts':dict(missing),'end_before_start_events':invalid_order,'variants_by_completion_order':len(variants),'top1_case_share':variants.most_common(1)[0][1]/len(cases),'timestamp_timezone':'not supplied','amount_field_available':False,'po_item_identifier_available':False}
    (out/'reference_profile.json').write_text(json.dumps(result,indent=2))
    write_csv(out/'activity_profile.csv',[{'activity':a,'events':n} for a,n in activities.most_common()])
    write_csv(out/'variant_summary.csv',[{'rank':i,'cases':n,'sequence_json':json.dumps(seq)} for i,(seq,n) in enumerate(variants.most_common(),1)])
    print(json.dumps(result,indent=2))

if __name__ == '__main__':
    run()
