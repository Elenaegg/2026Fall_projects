"""Independently check final-matching H1 groups and selected original traces."""
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'hypotheses/results'
SOURCE = Path('/Users/yidanhuang/PycharmProjects/ERP_Process_Mining/BPI_2019.csv')
cases = pd.read_csv(OUT / 'h1_cases.csv', low_memory=False)
groups = pd.read_csv(OUT / 'h1_results.csv')
selection = pd.read_csv(OUT / 'h1_selection.csv')
estimates = json.loads((OUT / 'h1_estimates.json').read_text())
# Reconcile every group and the shared H1/H2 outcomes before checking individual source traces.
assert cases.case_id.is_unique
assert len(cases) == groups.cases.sum() == selection.query("selection == 'included'").cases.sum()
assert selection.cases.sum() == estimates['source_cases'] == 251734
assert cases.selection.eq('included').all()
assert (cases.matching_failure == ((cases.count_failure == 1) | (cases.timing_failure == 1)).astype(int)).all()
other = pd.read_csv(OUT / 'h2_cases.csv', low_memory=False).set_index('case_id')
eligible_three_way = other[(other.selection == 'included') &
                          other.category.isin(['3-way match, invoice before GR',
                                               '3-way match, invoice after GR'])]
assert set(cases.case_id) == set(eligible_three_way.index)
for column in ('gr_effective', 'ir_effective', 'matching_failure', 'count_failure', 'timing_failure', 'timing_failed_rules', 'close_utc', 'failed_rules'):
    left = cases.set_index('case_id')[column].fillna('')
    right = other.loc[left.index, column].fillna('')
    assert left.eq(right).all(), column
for (category, changed), group in cases.groupby(['category', 'changed']):
    cell = groups[(groups.category == category) & (groups.changed == changed)].iloc[0]
    assert (cell.cases, cell.flagged, cell.count_fail) == (
        len(group), group.matching_failure.sum(), group.count_failure.sum())
for changed, field in [(0, 'unchanged_rate'), (1, 'changed_rate')]:
    rate = 0
    for category, weight in cases.category.value_counts(normalize=True).items():
        cell = cases[(cases.category == category) & (cases.changed == changed)]
        rate += weight * cell.matching_failure.mean()
    assert abs(rate - estimates['h1']['primary'][field]) < 1e-12

targets = cases.groupby(['category', 'changed', 'matching_failure', 'timing_failure']).head(1).set_index('case_id')
events = defaultdict(list)
with SOURCE.open(newline='') as stream:
    for number, row in enumerate(csv.DictReader(stream), 2):
        if row['case:concept:name'] in targets.index:
            events[row['case:concept:name']].append((number, row))
# Recompute receipt counts and timing directly from each original trace.
for cid, case in targets.iterrows():
    rows = events[cid]
    assert (rows[0][0], rows[-1][0]) == (case.source_first, case.source_last)
    timestamps = [(number, row['concept:name'], datetime.fromisoformat(row['time:timestamp'])) for number, row in rows]
    close = max(time for _, activity, time in timestamps if activity == 'Clear Invoice')
    po = min(time for _, activity, time in timestamps if activity == 'Create Purchase Order Item')
    changes = [(time, number) for number, activity, time in timestamps
               if activity in ('Change Price', 'Change Quantity') and po <= time <= close]
    assert bool(changes) == bool(case.changed)
    if changes:
        assert min(changes)[1] == case.change_row
    counts = Counter(activity for _, activity, time in timestamps if time <= close)
    gr = counts['Record Goods Receipt'] - counts['Cancel Goods Receipt']
    ir = counts['Record Invoice Receipt'] - counts['Cancel Invoice Receipt']
    count_failure = gr <= 0 or ir <= 0 or gr != ir
    first = {}
    for _, activity, time in timestamps:
        first[activity] = min(first.get(activity, time), time)
    pairs = [('Record Goods Receipt', 'Create Purchase Order Item'),
             ('Record Invoice Receipt', 'Create Purchase Order Item'),
             ('Clear Invoice', 'Record Goods Receipt'),
             ('Clear Invoice', 'Record Invoice Receipt')]
    if case.category == '3-way match, invoice after GR':
        pairs.append(('Record Invoice Receipt', 'Record Goods Receipt'))
    timing_failure = any(first[a] < first[b] for a, b in pairs if a in first and b in first)
    assert int(timing_failure) == case.timing_failure
    assert (gr, ir, int(count_failure), int(count_failure or timing_failure)) == (
        case.gr_effective, case.ir_effective, case.count_failure, case.matching_failure)
print(f'H1 checked: {len(cases)} items, {len(targets)} source traces, shared H1/H2 matching outcomes.')
