"""Profile the separately published educational purchasing reference log."""
import csv
import hashlib
import io
import json
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from validate_data import write_csv

ROOT = Path(__file__).resolve().parents[1]

def run() -> None:
    """Profile the Fluxicon purchasing archive and count observed sequences.
    
    Returns:
        None. Writes reference_profile.json, activity_profile.csv and
        variant_summary.csv under results/reference.
    Notes:
        Reads PurchasingExample.csv.zip from _internal_qa/papers.
        Activities are sorted by completion time, using source rows for ties.
        Also checks blank fields and completion times preceding start times.
    """
    # EN: Read the Fluxicon purchasing example from its ZIP and decode the CSV header correctly.
    # 中文：从压缩包读取 Fluxicon 采购示例，解码时处理文件头，确保第一列名称正确。
    archive = ROOT / '_internal_qa/papers/PurchasingExample.csv.zip'
    with zipfile.ZipFile(archive) as handle:
        content = handle.read('PurchasingExample.csv')
    rows = list(csv.DictReader(io.StringIO(content.decode('utf-8-sig'), newline='')))
    cases, activities, missing = defaultdict(list), Counter(), Counter()
    invalid_order = 0
    # EN: Check for blank fields and events ending before they start. Group activities by this dataset's own case ID.
    # 中文：检查空字段和结束早于开始的事件，再按这份数据自己的 Case ID 归集活动。
    for number, row in enumerate(rows, 2):
        start = datetime.strptime(row['Start Timestamp'], '%Y/%m/%d %H:%M:%S.%f')
        end = datetime.strptime(row['Complete Timestamp'], '%Y/%m/%d %H:%M:%S.%f')
        invalid_order += end < start
        cases[row['Case ID']].append((end, number, row['Activity']))
        activities[row['Activity']] += 1
        missing.update({k:int(v=='') for k,v in row.items()})
    # EN: Sort each case by completion time, breaking ties by source row, and count identical activity sequences.
    # 中文：每个 Case 按完成时间排序，同刻按原行号排列，再统计每种完整活动序列出现了多少次。
    variants = Counter(tuple(e[2] for e in sorted(events)) for events in cases.values())
    out = ROOT / 'results/reference'
    out.mkdir(parents=True, exist_ok=True)
    # EN: Record provenance, file hashes and field coverage, including whether monetary analysis is possible.
    # 中文：登记数据出处、文件指纹和字段覆盖情况，包括有无可用于金额分析的字段。
    result = {'source_url':'https://fluxicon.com/academic/material/files/PurchasingExample.csv.zip','publisher':'Fluxicon','provenance':'Educational scenario, simplified from a real purchasing process; not a second unmodified corporate log','license':'CC BY-NC-SA 3.0 per publisher tutorial page','archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'csv_sha256':hashlib.sha256(content).hexdigest(),'events':len(rows),'cases':len(cases),'activities':len(activities),'fields':list(rows[0]),'blank_counts':dict(missing),'end_before_start_events':invalid_order,'variants_by_completion_order':len(variants),'top1_case_share':variants.most_common(1)[0][1]/len(cases),'timestamp_timezone':'not supplied','amount_field_available':False,'po_item_identifier_available':False}
    (out/'reference_profile.json').write_text(json.dumps(result,indent=2))
    # EN: Export activity frequencies and rank complete sequences by the number of cases following them.
    # 中文：分别导出活动出现次数，以及按 Case 数排名的完整流程路径。
    write_csv(out/'activity_profile.csv',[{'activity':a,'events':n} for a,n in activities.most_common()])
    write_csv(out/'variant_summary.csv',[{'rank':i,'cases':n,'sequence_json':json.dumps(seq)} for i,(seq,n) in enumerate(variants.most_common(),1)])
    print(json.dumps(result,indent=2))

if __name__ == '__main__':
    run()
