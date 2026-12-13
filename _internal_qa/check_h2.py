"""Independently reconcile H2 clearance results, selection and observations."""
import csv
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'hypotheses/results'
SOURCE = Path('/Users/yidanhuang/PycharmProjects/ERP_Process_Mining/BPI_2019.csv')
cases = pd.read_csv(OUT / 'h2_cases.csv', low_memory=False)
cells = pd.read_csv(OUT / 'h2_results.csv')
checkpoints = pd.read_csv(OUT / 'h2_clearance_checks.csv')
selected = cases[cases.selection == 'included']
pending = cases[cases.selection == 'pending_clearance']
consignment = cases[cases.selection == 'consignment_observed']
assert cases.case_id.is_unique and len(cases) == 251734
assert cases.first_row.iloc[0] == 2 and cases.last_row.iloc[-1] == 1595924
assert (cases.first_row.iloc[1:].to_numpy() == cases.last_row.iloc[:-1].to_numpy() + 1).all()
assert len(selected) == cells.cases.sum()
assert set(selected.category) == {'3-way match, invoice before GR', '3-way match, invoice after GR'}
assert pending.matching_failure.isna().all() and consignment.matching_failure.isna().all()
assert selected.matching_failure.eq(((selected.count_failure == 1) | (selected.timing_failure == 1)).astype(int)).all()
for (category, flag), group in selected.groupby(['category', 'cancelled']):
    cell = cells[(cells.category == category) & (cells.cancelled == flag)].iloc[0]
    assert (len(group), group.matching_failure.sum()) == (cell.cases, cell.flagged)
assert not checkpoints.duplicated(['case_id', 'clearance_number']).any()
assert set(checkpoints.case_id) == set(selected.case_id)
assert len(checkpoints) == selected.clearance_count.sum()
for column in ('matching_failure', 'count_failure', 'timing_failure'):
    expected = checkpoints.groupby('case_id')[column].max()
    actual = selected.set_index('case_id').loc[expected.index, column]
    assert actual.eq(expected).all(), column
failed_counts = checkpoints.groupby('case_id').matching_failure.sum()
assert selected.set_index('case_id').loc[failed_counts.index, 'failed_clearances'].eq(failed_counts).all()
last = checkpoints.groupby('case_id').tail(1).set_index('case_id')
for column in ('gr_effective', 'ir_effective'):
    assert selected.set_index('case_id').loc[last.index, column].eq(last[column]).all()

examples = pd.concat([
    selected.groupby(['category', 'cancelled', 'matching_failure', 'timing_failure']).head(2),
    selected[(selected.matching_failure == 1) & (selected.last_clearance_failure == 0)].head(3),
    selected[selected.post_clearance_postings > 0].head(3),
    pending.groupby(['category', 'observed_cancelled']).head(1),
    consignment.groupby(['observed_cancelled', 'gr_observation_status']).head(1),
]).drop_duplicates('case_id').set_index('case_id')
example_ids = set(examples.index)
saved = cases.set_index('case_id')[['category', 'selection', 'first_row', 'last_row']].to_dict('index')
traces = defaultdict(list)
expected_checkpoints = 0
with SOURCE.open(newline='', encoding='utf-8') as stream:
    for cid, group in groupby(enumerate(csv.DictReader(stream), 2),
                              key=lambda pair: pair[1]['case:concept:name']):
        records = list(group)
        trace = [(number, row['concept:name'],
                  datetime.fromisoformat(row['time:timestamp']).astimezone(timezone.utc))
                 for number, row in records]
        row = saved[cid]
        assert (trace[0][0], trace[-1][0]) == (row['first_row'], row['last_row'])
        if row['category'] == '2-way match':
            expected = 'out_of_scope'
        elif any(time.year not in (2018, 2019) for _, _, time in trace):
            expected = 'outside_year_range'
        elif row['category'] == 'Consignment':
            expected = 'consignment_observed'
        else:
            clearances = sum(act == 'Clear Invoice' for _, act, _ in trace)
            expected = 'included' if clearances else 'pending_clearance'
            expected_checkpoints += clearances
        assert row['selection'] == expected, cid
        if cid in example_ids:
            traces[cid] = trace
assert expected_checkpoints == len(checkpoints)
for cid, row in examples.iterrows():
    trace = traces[cid]
    counts_at_end = Counter(act for _, act, _ in trace)
    gr_end = counts_at_end['Record Goods Receipt'] - counts_at_end['Cancel Goods Receipt']
    ir_end = counts_at_end['Record Invoice Receipt'] - counts_at_end['Cancel Invoice Receipt']
    assert (gr_end, ir_end) == (row.gr_effective_at_end, row.ir_effective_at_end)
    if row.selection == 'included':
        source_times = sorted(time for _, act, time in trace if act == 'Clear Invoice')
        stored = checkpoints[checkpoints.case_id == cid].sort_values('clearance_number')
        assert len(source_times) == len(stored)
        for clear, (_, check) in zip(source_times, stored.iterrows()):
            counts = Counter(act for _, act, time in trace if time <= clear)
            gr = counts['Record Goods Receipt'] - counts['Cancel Goods Receipt']
            ir = counts['Record Invoice Receipt'] - counts['Cancel Invoice Receipt']
            failed = counts['Create Purchase Order Item'] != 1 or gr <= 0 or ir <= 0 or gr != ir
            first = {}
            for _, act, time in trace:
                if time <= clear:
                    first[act] = min(first.get(act, time), time)
            pairs = [('Record Goods Receipt', 'Create Purchase Order Item'),
                     ('Record Invoice Receipt', 'Create Purchase Order Item'),
                     ('Clear Invoice', 'Record Goods Receipt'),
                     ('Clear Invoice', 'Record Invoice Receipt')]
            if row.category == '3-way match, invoice after GR':
                pairs.append(('Record Invoice Receipt', 'Record Goods Receipt'))
            timing = any(first[a] < first[b] for a, b in pairs if a in first and b in first)
            assert (clear.isoformat(), gr, ir, failed, timing, failed or timing) == (
                check.clearance_utc, check.gr_effective, check.ir_effective,
                check.count_failure, check.timing_failure, check.matching_failure)
        end = source_times[-1]
        assert row.cancelled == any(act == 'Cancel Goods Receipt' and time <= end
                                    for _, act, time in trace)
        assert row.post_clearance_gr_cancellations == sum(act == 'Cancel Goods Receipt' and time > end
                                                         for _, act, time in trace)
    elif row.selection == 'consignment_observed':
        has_posting = bool(counts_at_end['Record Goods Receipt'] or counts_at_end['Cancel Goods Receipt'])
        assert row.observed_cancelled == (counts_at_end['Cancel Goods Receipt'] > 0)
        if has_posting:
            assert row.observed_gr_issue == (gr_end <= 0)
        else:
            assert row.gr_observation_status == 'no_receipt_posting' and pd.isna(row.observed_issue)

observations = pd.read_csv(OUT / 'h2_consignment_results.csv')
for cancelled, group in consignment.groupby('observed_cancelled'):
    cell = observations[observations.cancelled == cancelled].iloc[0]
    screened = group[group.gr_observation_status != 'no_receipt_posting']
    assert (cell.cases, cell.screened_cases, cell.observed_issues) == (
        len(group), len(screened), screened.observed_issue.sum())
    assert math.isclose(cell.observed_issue_rate, screened.observed_issue.mean(), abs_tol=1e-12)
weights = selected.category.value_counts(normalize=True)
rates = [sum(weight * selected[(selected.category == category) &
                              (selected.cancelled == flag)].matching_failure.mean()
             for category, weight in weights.items()) for flag in (0, 1)]
estimate = pd.read_csv(OUT / 'h2_estimates.csv').iloc[0]
assert math.isclose(rates[0], estimate.no_cancel_rate, abs_tol=1e-12)
assert math.isclose(rates[1], estimate.cancel_rate, abs_tol=1e-12)
assert math.isclose(rates[1] - rates[0], estimate.difference, abs_tol=1e-12)
print(f'H2 checked: {len(cases)} source cases, {len(selected)} cleared, '
      f'{len(checkpoints)} clearances, {len(pending)} pending, '
      f'{len(consignment)} consignment observations, {len(examples)} source traces.')
