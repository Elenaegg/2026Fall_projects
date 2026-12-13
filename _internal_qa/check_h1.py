"""Independently verify H1 groups, pending cases and original clearance states."""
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
pending = pd.read_csv(OUT / 'h1_pending_cases.csv', low_memory=False)
groups = pd.read_csv(OUT / 'h1_results.csv')
selection = pd.read_csv(OUT / 'h1_selection.csv')
metadata = json.loads((OUT / 'h1_estimates.json').read_text())
assert cases.case_id.is_unique and pending.case_id.is_unique
assert not set(cases.case_id) & set(pending.case_id)
assert len(cases) == groups.cases.sum() == selection.query("selection == 'included'").cases.sum()
assert len(pending) == selection.query("selection == 'pending_clearance'").cases.sum()
assert selection.cases.sum() == metadata['source_cases'] == 251734
assert pending.selection.eq('pending_clearance').all() and 'matching_failure' not in pending
assert cases.matching_failure.eq(((cases.count_failure == 1) | (cases.timing_failure == 1)).astype(int)).all()
other = pd.read_csv(OUT / 'h2_cases.csv', low_memory=False).set_index('case_id')
assert set(cases.case_id) == set(other.query("selection == 'included'").index)
assert set(pending.case_id) == set(other.query("selection == 'pending_clearance'").index)
for column in ('gr_effective', 'ir_effective', 'matching_failure', 'count_failure',
               'timing_failure', 'timing_failed_rules', 'last_clearance_utc', 'failed_rules',
               'clearance_count', 'failed_clearances', 'post_clearance_postings'):
    left = cases.set_index('case_id')[column].fillna('')
    assert left.eq(other.loc[left.index, column].fillna('')).all(), column
for (category, changed), group in cases.groupby(['category', 'changed']):
    cell = groups[(groups.category == category) & (groups.changed == changed)].iloc[0]
    assert (cell.cases, cell.flagged, cell.count_fail, cell.timing_fail) == (
        len(group), group.matching_failure.sum(), group.count_failure.sum(), group.timing_failure.sum())
for changed, field in [(0, 'unchanged_rate'), (1, 'changed_rate')]:
    rate = sum(weight * cases[(cases.category == category) &
                             (cases.changed == changed)].matching_failure.mean()
               for category, weight in cases.category.value_counts(normalize=True).items())
    assert abs(rate - metadata['h1']['primary'][field]) < 1e-12

targets = pd.concat([
    cases.groupby(['category', 'changed', 'matching_failure', 'timing_failure']).head(1),
    cases[(cases.matching_failure == 1) & (cases.last_clearance_failure == 0)].head(3),
    cases[cases.post_clearance_postings > 0].head(3),
]).drop_duplicates('case_id').set_index('case_id')
target_ids = set(targets.index)
events = defaultdict(list)
with SOURCE.open(newline='', encoding='utf-8') as stream:
    for number, row in enumerate(csv.DictReader(stream), 2):
        if row['case:concept:name'] in target_ids:
            events[row['case:concept:name']].append((number, row))
for cid, case in targets.iterrows():
    rows = events[cid]
    assert (rows[0][0], rows[-1][0]) == (case.source_first, case.source_last)
    trace = [(number, row['concept:name'], datetime.fromisoformat(row['time:timestamp']))
             for number, row in rows]
    clearances = sorted(time for _, act, time in trace if act == 'Clear Invoice')
    end = clearances[-1]
    assert end.isoformat() == case.last_clearance_utc
    po = min(time for _, act, time in trace if act == 'Create Purchase Order Item')
    changes = sorted((time, number) for number, act, time in trace
                     if act in ('Change Price', 'Change Quantity') and po <= time <= end)
    assert bool(changes) == bool(case.changed)
    if changes:
        assert changes[0][1] == case.change_row
    count_failures, timing_failures = [], []
    for clear in clearances:
        prefix = [(act, time) for _, act, time in trace if time <= clear]
        counts = Counter(act for act, _ in prefix)
        gr = counts['Record Goods Receipt'] - counts['Cancel Goods Receipt']
        ir = counts['Record Invoice Receipt'] - counts['Cancel Invoice Receipt']
        count_failures.append(counts['Create Purchase Order Item'] != 1 or gr <= 0 or ir <= 0 or gr != ir)
        first = {}
        for act, time in prefix:
            first[act] = min(first.get(act, time), time)
        pairs = [('Record Goods Receipt', 'Create Purchase Order Item'),
                 ('Record Invoice Receipt', 'Create Purchase Order Item'),
                 ('Clear Invoice', 'Record Goods Receipt'),
                 ('Clear Invoice', 'Record Invoice Receipt')]
        if case.category == '3-way match, invoice after GR':
            pairs.append(('Record Invoice Receipt', 'Record Goods Receipt'))
        timing_failures.append(any(first[a] < first[b] for a, b in pairs if a in first and b in first))
    failed = [a or b for a, b in zip(count_failures, timing_failures)]
    assert (gr, ir, any(count_failures), any(timing_failures), any(failed)) == (
        case.gr_effective, case.ir_effective, case.count_failure, case.timing_failure, case.matching_failure)
    assert (len(clearances), sum(failed), failed[-1]) == (
        case.clearance_count, case.failed_clearances, case.last_clearance_failure)
    if any(failed):
        assert clearances[failed.index(True)].isoformat() == case.first_failed_clearance_utc
print(f'H1 checked: {len(cases)} cleared cases, {len(pending)} pending, {len(targets)} original traces.')
