"""Reconcile H2 denominators and independently inspect selected source traces."""
import csv
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'hypotheses/results'
source = Path('/Users/yidanhuang/PycharmProjects/ERP_Process_Mining/BPI_2019.csv')
#  Check that one row per source item accounts for the entire CSV without gaps.

cases = pd.read_csv(OUT / 'h2_cases.csv', low_memory=False)
cells = pd.read_csv(OUT / 'h2_results.csv').query("scenario == 'raw'")
assert cases.case_id.is_unique and cases.first_row.iloc[0] == 2
assert (cases.first_row.iloc[1:].to_numpy() == cases.last_row.iloc[:-1].to_numpy()+1).all()
assert cases.last_row.iloc[-1] == 1595924
# Reconcile the eligible denominator and count/timing outcomes.

selected = cases[cases.selection == 'included']
assert len(selected) == cells.cases.sum()
assert (selected.matching_failure == ((selected.count_failure == 1) | (selected.timing_failure == 1)).astype(int)).all()
# Compare each cancellation group's case count and failure count with the reported cell.

for (category, flag), group in selected.groupby(['category', 'cancelled']):
    row = cells[(cells.category == category) & (cells.cancelled == flag)].iloc[0]
    assert (len(group), group.matching_failure.sum()) == (row.cases, row.flagged)
# Select up to two items per category, cancellation group and matching outcome for source review.
examples = selected.groupby(['category', 'cancelled', 'matching_failure', 'timing_failure']).head(2).set_index('case_id')
traces = defaultdict(list)
indexed = cases.set_index('case_id')
postings = {'Record Goods Receipt', 'Record Invoice Receipt', 'Cancel Goods Receipt',
            'Cancel Invoice Receipt', 'Record Subsequent Invoice', 'Cancel Subsequent Invoice',
            'Delete Purchase Order Item', 'Reactivate Purchase Order Item'}
with source.open(newline='', encoding='utf-8') as stream:
    for cid, group in groupby(enumerate(csv.DictReader(stream), 2),
                              key=lambda pair: pair[1]['case:concept:name']):
        records = list(group)
        trace = [(number, record['concept:name'],
                  datetime.fromisoformat(record['time:timestamp']).astimezone(timezone.utc))
                 for number, record in records]
        saved = indexed.loc[cid]
        assert (trace[0][0], trace[-1][0]) == (saved.first_row, saved.last_row)
        # Independently check both inclusion conditions against every original case.
        if saved.category == '2-way match':
            expected = 'out_of_scope'
        elif any(time.year not in (2018, 2019) for _, _, time in trace):
            expected = 'outside_year_range'
        else:
            terminal = 'Record Goods Receipt' if saved.category == 'Consignment' else 'Clear Invoice'
            end = max((time for _, act, time in trace if act == terminal), default=None)
            expected = ('missing_milestone' if end is None else
                        'posting_after_milestone' if any(act in postings and time > end
                                                         for _, act, time in trace) else 'included')
        assert saved.selection == expected, cid
        if cid in examples.index:
            traces[cid] = trace
# Reconstruct closure time, prior cancellation and net receipt counts from those original events.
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
    assert row.matching_failure == int(failed or timing)
print(f'Checked {len(cases)} unique items, {len(selected)} eligible, {len(examples)} original traces.')

# Independently reproduce category-weighted rates from the saved case table.
weights = selected.category.value_counts(normalize=True)
rates = []
for flag in (0, 1):
    rates.append(sum(weight * selected[(selected.category == category) &
                                      (selected.cancelled == flag)].matching_failure.mean()
                     for category, weight in weights.items()))
estimate = pd.read_csv(OUT / 'h2_estimates.csv').query("scenario == 'raw'").iloc[0]
assert math.isclose(rates[0], estimate.no_cancel_rate, abs_tol=1e-12)
assert math.isclose(rates[1], estimate.cancel_rate, abs_tol=1e-12)
assert math.isclose(rates[1]-rates[0], estimate.difference, abs_tol=1e-12)
