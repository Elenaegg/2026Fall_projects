"""Reconcile H2 denominators and independently inspect selected source traces."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cp3_revised/results'
source = Path('/Users/yidanhuang/PycharmProjects/ERP_Process_Mining/BPI_2019.csv')
#  Check that one row per source item accounts for the entire CSV without gaps.

cases = pd.read_csv(OUT / 'h2_cases.csv', low_memory=False)
cells = pd.read_csv(OUT / 'h2_results.csv').query("scenario == 'raw'")
assert cases.case_id.is_unique and cases.first_row.iloc[0] == 2
assert (cases.first_row.iloc[1:].to_numpy() == cases.last_row.iloc[:-1].to_numpy()+1).all()
assert cases.last_row.iloc[-1] == 1595924
#  Reconcile the eligible denominator and the mutually exclusive fail, pass and unknown counts.

selected = cases[cases.selection == 'included']
assert len(selected) == cells.cases.sum()
assert (cells.cases == cells.guarded_fail + cells.guarded_pass + cells.unknown).all()
assert (selected.proxy_failure >= selected.non_monetary_failure).all()
assert (selected.non_monetary_failure == ((selected.count_failure == 1) | (selected.timing_failure == 1)).astype(int)).all()
# Compare each cancellation group's case count and failure count with the reported cell.

for (category, flag), group in selected.groupby(['category', 'cancelled']):
    row = cells[(cells.category == category) & (cells.cancelled == flag)].iloc[0]
    assert (len(group), group.proxy_failure.sum()) == (row.cases, row.proxy_fail)
# Select up to two items per category, exposure and conservative outcome for source review.
# 按类别、有无取消及保守口径结果划组，每组最多抽两个项目回看源日志。
examples = selected.groupby(['category', 'cancelled', 'guarded', 'timing_failure']).head(2).set_index('case_id')
traces = defaultdict(list)
with source.open() as stream:
    for number, record in enumerate(csv.DictReader(stream), 2):
        cid = record['case:concept:name']
        if cid in examples.index:
            traces[cid].append((number, record['concept:name'], datetime.fromisoformat(record['time:timestamp'])))
# Reconstruct closure time, prior cancellation and net receipt counts from those original events.
# 从抽中项目的原始事件重建结案时间、结案前取消标记以及有效收货收票次数。
for cid, row in examples.iterrows():
    trace = traces[cid]
    terminal = 'Record Goods Receipt' if row.category == 'Consignment' else 'Clear Invoice'
    end = max(time for _, act, time in trace if act == terminal)
    counts = Counter(act for _, act, time in trace if time <= end)
    gr = counts['Record Goods Receipt'] - counts['Cancel Goods Receipt']
    ir = counts['Record Invoice Receipt'] - counts['Cancel Invoice Receipt']
    failed = gr <= 0 or (row.category != 'Consignment' and (ir <= 0 or ir != gr))
    assert (trace[0][0], trace[-1][0], end.isoformat()) == (row.first_row, row.last_row, row.close_utc)
    assert row.cancelled == any(act == 'Cancel Goods Receipt' and time <= end for _, act, time in trace)
    first = {}
    for _, activity, time in trace:
        first[activity] = min(first.get(activity, time), time)
    pairs = [('Record Goods Receipt', 'Create Purchase Order Item')]
    if row.category != 'Consignment':
        pairs.extend([('Record Invoice Receipt', 'Create Purchase Order Item'),
                      ('Clear Invoice', 'Record Goods Receipt'),
                      ('Clear Invoice', 'Record Invoice Receipt')])
        if row.category == '3-way match, invoice after GR':
            pairs.append(('Record Invoice Receipt', 'Record Goods Receipt'))
    timing = any(first[a] < first[b] for a, b in pairs if a in first and b in first)
    assert int(timing) == row.timing_failure
    assert (gr, ir, failed) == (row.gr_effective, row.ir_effective, row.count_failure)
print(f'Checked {len(cases)} unique items, {len(selected)} eligible, {len(examples)} original traces.')
