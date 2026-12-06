"""Score final matching rules once per purchase item and compare cancellation groups."""
import csv
import json
from datetime import datetime
from itertools import groupby
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

from matching_rules import ANALYSIS_YEARS, CG, CI, CLEAR, DEFAULT_SOURCE, GR, HERE, IR, score, digest

OUT = HERE / 'results'


# Tabulate the two cancellation groups within each category, then give both the same category weights.
# 先在每个类别内分别统计有无取消的项目，再用相同的类别构成比较两组。
def compare(data: pd.DataFrame, scenario: str) -> tuple[list[dict], list[dict]]:
    """Summarize H2 groups and calculate category-weighted rate differences.
    
    Args:
        data: Included item rows with cancellation, category, document and
            the shared outcome columns.
        scenario: Label identifying the raw or recalculated population.
    Returns:
        Group-count records and estimate records. Rate differences and
        intervals are fractions. Monetary-unknown assignments also give
        lower/upper bounds on the observed difference.
    Raises:
        ValueError: If a category lacks one of the two cancellation groups.
    Notes:
        Intervals group item contributions by purchase document. Estimates
        require at least two documents.
    """
    items = []
    estimates = []
    weights = data.category.value_counts(normalize=True)
    for (category, cancelled), cell in data.groupby(['category', 'cancelled']):
        items.append(dict(scenario=scenario, category=category, cancelled=int(cancelled),
                          cases=len(cell), count_fail=int(cell.count_failure.sum()),
                          timing_fail=int(cell.timing_failure.sum()),
                          non_monetary_fail=int(cell.non_monetary_failure.sum()),
                          proxy_fail=int(cell.proxy_failure.sum()), guarded_fail=int((cell.guarded == 'fail').sum()),
                          guarded_pass=int((cell.guarded == 'pass').sum()), unknown=int((cell.guarded == 'unknown').sum())))
    for metric in ('non_monetary_failure', 'proxy_failure'):
        influence = pd.Series(0., index=data.index)
        rates = [0., 0.]
        lower = [0., 0.]
        upper = [0., 0.]
        for category, weight in weights.items():
            for cancelled in (0, 1):
                cell = data[(data.category == category) & (data.cancelled == cancelled)]
                if cell.empty:
                    raise ValueError('No common support for category ' + category)
                rate = cell[metric].mean()
                rates[cancelled] += weight * rate
                #  Bound each group's failure rate by assigning all unresolved items to pass or to fail.
                # 分别把待定项目全部算通过或全部算失败，得到每组未通过率的上下界。
                lower[cancelled] += weight * (cell.guarded == 'fail').mean()
                upper[cancelled] += weight * (cell.guarded != 'pass').mean()
                influence.loc[cell.index] = (2 * cancelled - 1) * weight * (cell[metric]-rate) / len(cell)
        # form the interval for the rate difference by clustering items within the same purchase order.
        # 按采购订单聚类，估计两个组未通过率之差的区间。
        clusters = influence.groupby(data.document).sum()
        n = len(clusters)
        margin = t.ppf(.975, n-1) * np.sqrt(n / (n-1) * clusters.pow(2).sum())
        diff = rates[1]-rates[0]
        estimates.append(dict(scenario=scenario, metric=metric, cases=len(data), documents=n,
                              no_cancel_rate=rates[0], cancel_rate=rates[1], difference=diff,
                              ci_low=diff-margin, ci_high=diff+margin, guarded_difference_min=lower[1]-upper[0],
                              guarded_difference_max=upper[1]-lower[0]))
    return items, estimates


def example_events(case_id: str, first_row: int, rows: list[dict[str, str]], result: dict) -> list[dict]:
    """Attach source row numbers and running effective counts to a selected trace.
    
    Args:
        case_id: Identifier of the selected purchase item.
        first_row: First CSV row number, counting the header as row one.
        rows: All source event rows in their existing order.
        result: Shared matching outcome for that included item.
    Returns:
        Event records with timestamps, amounts and counts after each event.
    Notes:
        Asserts that final running counts equal the shared scoring result.
    """
    #  Follow the balance after every posting, including the cancellation and any replacement.
    # 按原始行逐步计算有效收货和收票次数，保留冲销及之后的重新登记。
    gr = ir = 0
    events = []
    for number, row in enumerate(rows, first_row):
        activity = row['concept:name']
        gr += int(activity == GR) - int(activity == CG)
        ir += int(activity == IR) - int(activity == CI)
        events.append(dict(case_id=case_id, csv_row=number, timestamp=row['time:timestamp'],
                           activity=activity, gr_effective_after=gr, ir_effective_after=ir,
                           source_amount_eur=row['Cumulative net worth (EUR)']))
    assert (gr, ir) == (result['gr_effective'], result['ir_effective'])
    return events


def main() -> None:
    """Run H2 against the configured CSV and save groups, cases and examples.
    
    Returns:
        None. Writes h2_cases.csv, h2_selection.csv, h2_results.csv,
        h2_estimates.csv, h2_case_evidence.csv and h2_run.json.
    Notes:
        Requires all source events in the shared analysis years and observable
        closure. Checks the source signature, evaluates shared rules, and repeats
        the comparison with deduplication and two alternative case filters.
    """
    #  Confirm the current log matches the source used in CP1.
    # 核对当前日志与 CP1 核验过的源文件是否一致。
    signature = digest(DEFAULT_SOURCE)
    manifest = pd.read_csv(HERE.parent / 'data/source_manifest.csv').set_index('file')
    assert signature == manifest.loc[DEFAULT_SOURCE.name, 'sha256']
    items, dedup = [], []
    example_ids = {"4507001475_00040", "4507024319_00140"}
    examples = []
    start = 2
    with DEFAULT_SOURCE.open(newline='') as handle:
        for cid, group in groupby(csv.DictReader(handle), key=lambda r: r['case:concept:name']):
            rows = list(group)
            base = dict(case_id=cid, document=rows[0]['case:Purchasing Document'],
                        category=rows[0]['case:Item Category'], first_row=start, last_row=start+len(rows)-1)
            result = score(rows)
            items.append({**base, **result})
            if cid in example_ids:
                examples.extend(example_events(cid, start, rows, result))
            #  Score an alternative trace after keeping just the first occurrence of each exact row in this item.
            # 另取去重轨迹复算：同一项目内全字段相同的行仅保留首次出现。
            seen = {}
            for row in rows:
                seen.setdefault(tuple(row.values()), row)
            alt = result if len(seen) == len(rows) else score(list(seen.values()))
            if alt['selection'] == 'included':
                dedup.append({**base, **alt})
            start += len(rows)
    frame = pd.DataFrame(items)
    assert frame.case_id.is_unique and (len(frame), start-2) == (251734, 1595923)
    included = frame[frame.selection == 'included']
    summary, intervals = [], []
    #  Compare the raw result with exact deduplication, the paper's completion filter and exclusion of negative effective counts.
    # 用全字段去重、论文结案条件、剔除负有效次数三种口径分别与原始结果对照。
    for name, data in [('raw', included), ('exact_dedup', pd.DataFrame(dedup)),
                       ('paper_count_filter', included[included.paper_complete == True]),
                       ('nonnegative_counts', included[(included.gr_effective >= 0) & (included.ir_effective >= 0)])]:
        cells, stats = compare(data, name)
        summary.extend(cells)
        intervals.extend(stats)
    #  Write one traceable record per source item, plus inclusion counts, group results and adjusted differences.
    # 写出每个源项目的结果与行号，另存纳入排除数、分组结果和调整后率差。
    OUT.mkdir(exist_ok=True)
    for col in ['cancelled','gr_effective','ir_effective','count_failure','timing_failure','non_monetary_failure','proxy_failure']:
        frame[col] = frame[col].astype('Int64')
    assert {event['case_id'] for event in examples} == example_ids
    pd.DataFrame(examples).to_csv(OUT / 'h2_case_evidence.csv', index=False)
    frame.to_csv(OUT / 'h2_cases.csv', index=False)
    frame.groupby(['category','selection']).agg(cases=('case_id', 'size'),
        timing_fail=('timing_failure', 'sum')).to_csv(OUT / 'h2_selection.csv')
    pd.DataFrame(summary).to_csv(OUT / 'h2_results.csv', index=False)
    pd.DataFrame(intervals).to_csv(OUT / 'h2_estimates.csv', index=False)
    (OUT / 'h2_run.json').write_text(json.dumps(dict(source_sha256=signature,
        spec_sha256=digest(HERE/'h2_analysis.md'), analysis_years=list(ANALYSIS_YEARS),
        year_filter='all_original_events', closure_required=True,
        events=start-2, cases=len(frame), included_cases=len(included)), indent=2))


if __name__ == '__main__':
    main()
