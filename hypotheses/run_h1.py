"""Compare order-change groups using matching checks at every clearance."""
import argparse
import csv
import json
from collections import Counter
from datetime import datetime
from itertools import groupby
from pathlib import Path

import pandas as pd

from matching_rules import AFTER, BEFORE, ANALYSIS_YEARS, DEFAULT_SOURCE, HERE, ROOT, PO, PRICE, QTY, score, digest


def extract(source: Path) -> tuple[pd.DataFrame, pd.DataFrame, Counter, dict]:
    """Read source and return cleared cases, pending cases, selection counts and totals.

    Measure changes from PO creation through the last clearance, or through the
    last event for pending cases. Keep all original events for the year condition.
    """
    records = []
    pending = []
    selection = Counter()
    totals = Counter()
    with source.open(newline='', encoding='utf-8') as stream:
        for cid, group in groupby(enumerate(csv.DictReader(stream), 2),
                                  lambda pair: pair[1]['case:concept:name']):
            numbered = list(group)
            rows = [row for number, row in numbered]
            totals['source_cases'] += 1
            totals['source_events'] += len(rows)
            category = rows[0]['case:Item Category']
            if category not in (BEFORE, AFTER):
                selection[category, 'out_of_scope'] += 1
                continue
            result = score(rows)
            result.pop('clearance_checks', None)
            selection[category, result['selection']] += 1
            if result['selection'] not in ('included', 'pending_clearance'):
                continue
            po = min(datetime.fromisoformat(row['time:timestamp'])
                     for row in rows if row['concept:name'] == PO)
            changes = [(datetime.fromisoformat(row['time:timestamp']), number, row['concept:name'])
                       for number, row in numbered if row['concept:name'] in (PRICE, QTY)]
            end = datetime.fromisoformat(result.get('last_clearance_utc', result['observation_end_utc']))
            prior = sorted(change for change in changes if po <= change[0] <= end)
            base = dict(case_id=cid, document=rows[0]['case:Purchasing Document'], category=category,
                        source_first=numbered[0][0], source_last=numbered[-1][0])
            if result['selection'] == 'pending_clearance':
                pending.append({**base, **result,
                                'observed_changed': int(bool(prior)),
                                'observed_price_changed': int(any(c[2] == PRICE for c in prior)),
                                'observed_quantity_changed': int(any(c[2] == QTY for c in prior))})
                continue
            base.update(
                        changed=int(bool(prior)), price_changed=int(any(c[2] == PRICE for c in prior)),
                        quantity_changed=int(any(c[2] == QTY for c in prior)),
                        change_row=prior[0][1] if prior else None)
            records.append({**base, **result})
    return pd.DataFrame(records), pd.DataFrame(pending), selection, dict(totals)


def estimate_h1(frame: pd.DataFrame, outcome: str) -> dict:
    """Return outcome rates using the same category weights for both change groups.

    Require both groups in every category; report the difference in percentage points.
    """
    groups = frame.groupby(['category', 'changed'])[outcome].mean()
    weights = frame.category.value_counts(normalize=True)
    rates = [sum(weight * groups.loc[(category, change)]
                 for category, weight in weights.items()) for change in (0, 1)]
    difference = rates[1] - rates[0]
    return dict(outcome=outcome, cases=len(frame), documents=int(frame.document.nunique()),
                unchanged_rate=rates[0], changed_rate=rates[1],
                difference_pp=100 * difference)


def main() -> None:
    """Read the configured source and write H1 case tables, groups and metadata.

    Reject a source checksum that differs from data/source_manifest.csv.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=DEFAULT_SOURCE)
    parser.add_argument('--out', type=Path, default=HERE / 'results')
    args = parser.parse_args()
    signature = digest(args.source)
    manifest = pd.read_csv(ROOT / 'data/source_manifest.csv').set_index('file')
    if signature != manifest.loc['BPI_2019.csv', 'sha256']:
        raise ValueError('Source checksum differs from CP1')
    frame, pending, selection, totals = extract(args.source)
    assert frame.case_id.is_unique and sum(selection.values()) == totals['source_cases']
    results = []
    for (category, changed), group in frame.groupby(['category', 'changed']):
        results.append(dict(category=category, changed=changed, cases=len(group),
                            flagged=int(group.matching_failure.sum()), rate=group.matching_failure.mean(),
                            count_fail=int(group.count_failure.sum()),
                            timing_fail=int(group.timing_failure.sum())))
    estimates = dict(primary=estimate_h1(frame, 'matching_failure'))
    args.out.mkdir(parents=True, exist_ok=True)
    frame['change_row'] = frame.change_row.astype('Int64')
    frame.to_csv(args.out / 'h1_cases.csv', index=False)
    pending.to_csv(args.out / 'h1_pending_cases.csv', index=False)
    pd.DataFrame(results).to_csv(args.out / 'h1_results.csv', index=False)
    pd.DataFrame([dict(category=c, selection=s, cases=n) for (c, s), n in selection.items()]).to_csv(
        args.out / 'h1_selection.csv', index=False)
    metadata = dict(spec_sha256=digest(HERE / 'h1_analysis.md'), source_sha256=signature,
                    analysis_years=list(ANALYSIS_YEARS), year_filter='all_original_events',
                    clearance_required=True, later_postings_excluded=False,
                    assessment='each_clearance', pending_cases=len(pending),
                    matching_checks=['effective_counts', 'timing'],
                    **totals, h1=estimates)
    (args.out / 'h1_estimates.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(metadata, indent=2))


if __name__ == '__main__':
    main()
