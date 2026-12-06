"""Test whether order changes are associated with final matching-rule failure."""
import argparse
import csv
import json
from collections import Counter
from datetime import datetime
from itertools import groupby
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

from matching_rules import AFTER, BEFORE, ANALYSIS_YEARS, DEFAULT_SOURCE, HERE, ROOT, PO, PRICE, QTY, score, digest


#  Changes from PO creation through observed closure define the exposure, including ties.
# 用建单起至结案时（含同刻）的改价或改量划分项目。
def extract(source: Path) -> tuple[pd.DataFrame, pd.DataFrame, Counter, dict]:
    """Build raw and exactly deduplicated H1 cohorts from source traces.
    
    Args:
        source: XES-aligned BPI CSV in validated source order.
    Returns:
        Raw included cases, deduplicated cases, selection counts by category
        and reason, and source totals.
    Notes:
        Requires all source events in the shared analysis years and observable
        closure. Price/quantity changes from PO creation
        through closure define exposure; tied changes are included.
    """
    records, dedup_records = [], []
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
            if result['selection'] != 'included':
                selection[category, result['selection']] += 1
                continue
            close = datetime.fromisoformat(result['close_utc'])
            po = min(datetime.fromisoformat(row['time:timestamp'])
                     for row in rows if row['concept:name'] == PO)
            changes = [(datetime.fromisoformat(row['time:timestamp']), number, row['concept:name'])
                       for number, row in numbered if row['concept:name'] in (PRICE, QTY)]
            prior = sorted(change for change in changes if po <= change[0] <= close)
            selection[category, 'included'] += 1
            base = dict(case_id=cid, document=rows[0]['case:Purchasing Document'], category=category,
                        source_first=numbered[0][0], source_last=numbered[-1][0],
                        changed=int(bool(prior)), price_changed=int(any(c[2] == PRICE for c in prior)),
                        quantity_changed=int(any(c[2] == QTY for c in prior)),
                        change_row=prior[0][1] if prior else None)
            records.append({**base, **result})
            #  Reapply the same matching rules after keeping one copy of each exact event row.
            # 同一项目内完全相同的事件只留首次出现，再执行同一套匹配规则。
            unique = {}
            for row in rows:
                unique.setdefault(tuple(row.values()), row)
            alternative = result if len(unique) == len(rows) else score(list(unique.values()))
            if alternative['selection'] == 'included':
                dedup_records.append({**base, **alternative})
    return pd.DataFrame(records), pd.DataFrame(dedup_records), selection, dict(totals)


#  Give both groups the same category weights and account for items sharing a purchase order.
# 两组使用同一类别权重，区间计算考虑同一采购订单内多个行项目的关联。
def estimate_h1(frame: pd.DataFrame, outcome: str) -> dict:
    """Compare change groups using identical purchasing-category weights.
    
    Args:
        frame: Included cases with category, changed, document and outcome.
        outcome: Binary failure column to compare.
    Returns:
        Group rates, case/order totals and a changed-minus-unchanged difference
        with its 95% document-clustered interval. Differences use percentage
        points; rates use fractions.
    Notes:
        Both change groups must be present in each category. Requires at
        least two purchase documents for the interval.
    """
    groups = frame.groupby(['category', 'changed'])[outcome].agg(['mean', 'size'])
    weights = frame.category.value_counts(normalize=True)
    rates = [sum(weight * groups.loc[(category, change), 'mean']
                 for category, weight in weights.items()) for change in (0, 1)]
    centered = frame.join(groups, on=['category', 'changed'])
    influence = ((centered[outcome] - centered['mean']) / centered['size']
                 * centered.category.map(weights) * (2 * centered.changed - 1))
    clusters = influence.groupby(frame.document).sum()
    count = len(clusters)
    margin = t.ppf(.975, count - 1) * np.sqrt(clusters.pow(2).sum() * count / (count - 1))
    difference = rates[1] - rates[0]
    return dict(outcome=outcome, cases=len(frame), documents=count,
                unchanged_rate=rates[0], changed_rate=rates[1],
                difference_pp=100 * difference, low_pp=100 * (difference - margin),
                high_pp=100 * (difference + margin))


def main() -> None:
    """Run H1 from command-line source/output paths and save its results.
    
    Returns:
        None. Writes h1_cases.csv, h1_results.csv, h1_selection.csv and
        h1_estimates.json to the requested output directory.
    Raises:
        ValueError: If the source signature differs from the CP1 manifest.
    Notes:
        Reports all rules, counts/timing without amounts, exact deduplication
        and the exclusion of negative effective counts.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=DEFAULT_SOURCE)
    parser.add_argument('--out', type=Path, default=HERE / 'results')
    args = parser.parse_args()
    signature = digest(args.source)
    manifest = pd.read_csv(ROOT / 'data/source_manifest.csv').set_index('file')
    if signature != manifest.loc['BPI_2019.csv', 'sha256']:
        raise ValueError('Source checksum differs from CP1')
    frame, dedup, selection, totals = extract(args.source)
    assert frame.case_id.is_unique and sum(selection.values()) == totals['source_cases']
    # One case counts once even if several rules failed. Keep count-only failures visible.
    # 一个项目失败多条也只计一次，并单列仅凭次数即可确定的未通过数。
    results = []
    for (category, changed), group in frame.groupby(['category', 'changed']):
        results.append(dict(category=category, changed=changed, cases=len(group),
                            flagged=int(group.proxy_failure.sum()), rate=group.proxy_failure.mean(),
                            count_fail=int(group.count_failure.sum()),
                            timing_fail=int(group.timing_failure.sum()),
                            non_monetary_fail=int(group.non_monetary_failure.sum()),
                            amount_only_fail=int(((group.proxy_failure == 1) & (group.non_monetary_failure == 0)).sum()),
                            guarded_unknown=int((group.guarded == 'unknown').sum())))
    nonnegative = frame[(frame.gr_effective >= 0) & (frame.ir_effective >= 0)]
    estimates = dict(primary=estimate_h1(frame, 'proxy_failure'),
                     without_amounts=estimate_h1(frame, 'non_monetary_failure'),
                     exact_dedup=estimate_h1(dedup, 'proxy_failure'),
                     nonnegative_counts=estimate_h1(nonnegative, 'proxy_failure'))
    args.out.mkdir(parents=True, exist_ok=True)
    frame['change_row'] = frame.change_row.astype('Int64')
    frame.to_csv(args.out / 'h1_cases.csv', index=False)
    pd.DataFrame(results).to_csv(args.out / 'h1_results.csv', index=False)
    pd.DataFrame([dict(category=c, selection=s, cases=n) for (c, s), n in selection.items()]).to_csv(
        args.out / 'h1_selection.csv', index=False)
    metadata = dict(spec_sha256=digest(HERE / 'h1_analysis.md'), source_sha256=signature,
                    analysis_years=list(ANALYSIS_YEARS), year_filter='all_original_events',
                    closure_required=True, **totals, h1=estimates)
    (args.out / 'h1_estimates.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(metadata, indent=2))


if __name__ == '__main__':
    main()
