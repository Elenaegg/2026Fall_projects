"""Independently check final-matching H1 groups and selected original traces."""
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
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
assert (cases.proxy_failure >= cases.non_monetary_failure).all()
assert (cases.non_monetary_failure == ((cases.count_failure == 1) | (cases.timing_failure == 1)).astype(int)).all()
assert (groups.flagged == groups.non_monetary_fail + groups.amount_only_fail).all()
other = pd.read_csv(OUT / 'h2_cases.csv', low_memory=False).set_index('case_id')
eligible_three_way = other[(other.selection == 'included') &
                          other.category.isin(['3-way match, invoice before GR',
                                               '3-way match, invoice after GR'])]
assert set(cases.case_id) == set(eligible_three_way.index)
for column in ('gr_effective', 'ir_effective', 'proxy_failure', 'count_failure', 'timing_failure', 'timing_failed_rules', 'non_monetary_failure', 'close_utc', 'failed_rules'):
    left = cases.set_index('case_id')[column].fillna('')
    right = other.loc[left.index, column].fillna('')
    assert left.eq(right).all(), column
for (category, changed), group in cases.groupby(['category', 'changed']):
    cell = groups[(groups.category == category) & (groups.changed == changed)].iloc[0]
    assert (cell.cases, cell.flagged, cell.count_fail) == (
        len(group), group.proxy_failure.sum(), group.count_failure.sum())
for changed, field in [(0, 'unchanged_rate'), (1, 'changed_rate')]:
    rate = 0
    for category, weight in cases.category.value_counts(normalize=True).items():
        cell = cases[(cases.category == category) & (cases.changed == changed)]
        rate += weight * cell.proxy_failure.mean()
    assert abs(rate - estimates['h1']['primary'][field]) < 1e-12

targets = cases.groupby(['category', 'changed', 'proxy_failure', 'timing_failure']).head(1).set_index('case_id')
events = defaultdict(list)
with SOURCE.open(newline='') as stream:
    for number, row in enumerate(csv.DictReader(stream), 2):
        if row['case:concept:name'] in targets.index:
            events[row['case:concept:name']].append((number, row))
# Recompute counts and monetary equalities directly from source values for each example.
for cid, case in targets.iterrows():
    rows = events[cid]
    assert (rows[0][0], rows[-1][0]) == (case.source_first, case.source_last)
    timestamps = [(number, row['concept:name'], datetime.fromisoformat(row['time:timestamp']),
                   Decimal(row['Cumulative net worth (EUR)'])) for number, row in rows]
    close = max(time for _, activity, time, _ in timestamps if activity == 'Clear Invoice')
    po = min(time for _, activity, time, _ in timestamps if activity == 'Create Purchase Order Item')
    changes = [(time, number) for number, activity, time, _ in timestamps
               if activity in ('Change Price', 'Change Quantity') and po <= time <= close]
    assert bool(changes) == bool(case.changed)
    if changes:
        assert min(changes)[1] == case.change_row
    counts = Counter(activity for _, activity, time, _ in timestamps if time <= close)
    values = Counter()
    for _, activity, time, amount in timestamps:
        if time <= close:
            values[activity] += amount
    gr = counts['Record Goods Receipt'] - counts['Cancel Goods Receipt']
    ir = counts['Record Invoice Receipt'] - counts['Cancel Invoice Receipt']
    count_failure = gr <= 0 or ir <= 0 or gr != ir
    net_gr = values['Record Goods Receipt'] - values['Cancel Goods Receipt']
    net_ir = values['Record Invoice Receipt'] - values['Cancel Invoice Receipt']
    amount_failure = net_gr != net_ir or (
        ir > 0 and values['Create Purchase Order Item'] * ir != net_ir)
    first = {}
    for _, activity, time, _ in timestamps:
        first[activity] = min(first.get(activity, time), time)
    pairs = [('Record Goods Receipt', 'Create Purchase Order Item'),
             ('Record Invoice Receipt', 'Create Purchase Order Item'),
             ('Clear Invoice', 'Record Goods Receipt'),
             ('Clear Invoice', 'Record Invoice Receipt')]
    if case.category == '3-way match, invoice after GR':
        pairs.append(('Record Invoice Receipt', 'Record Goods Receipt'))
    timing_failure = any(first[a] < first[b] for a, b in pairs if a in first and b in first)
    assert int(timing_failure) == case.timing_failure
    assert (gr, ir, int(count_failure), int(count_failure or timing_failure or amount_failure)) == (
        case.gr_effective, case.ir_effective, case.count_failure, case.proxy_failure)
print(f'H1 checked: {len(cases)} items, {len(targets)} source traces, shared H1/H2 matching outcomes.')
