"""Score final matching rules once per purchase item and compare cancellation groups."""
import csv
import json
from itertools import groupby

import pandas as pd

from matching_rules import ANALYSIS_YEARS, CG, CI, CLEAR, DEFAULT_SOURCE, GR, HERE, IR, score, digest

OUT = HERE / 'results'


# Tabulate the two cancellation groups within each category, then give both the same category weights.
def compare(data: pd.DataFrame) -> tuple[list[dict], dict]:
    """Summarize H2 groups and calculate category-weighted rate differences.
    
    Args:
        data: Included item rows with cancellation, category, document and
            the shared outcome columns.
    Returns:
        Group-count records and weighted-rate estimates. Rates and rate
        differences are fractions.
    Raises:
        ValueError: If a category lacks one of the two cancellation groups.
    """
    items = []
    weights = data.category.value_counts(normalize=True)
    for (category, cancelled), cell in data.groupby(['category', 'cancelled']):
        items.append(dict(category=category, cancelled=int(cancelled),
                          cases=len(cell), flagged=int(cell.matching_failure.sum()),
                          rate=cell.matching_failure.mean(),
                          count_fail=int(cell.count_failure.sum()),
                          timing_fail=int(cell.timing_failure.sum())))
    rates = [0., 0.]
    for category, weight in weights.items():
        for cancelled in (0, 1):
            cell = data[(data.category == category) & (data.cancelled == cancelled)]
            if cell.empty:
                raise ValueError('No common support for category ' + category)
            rate = cell.matching_failure.mean()
            rates[cancelled] += weight * rate
    diff = rates[1]-rates[0]
    estimates = dict(cases=len(data), documents=int(data.document.nunique()),
                     no_cancel_rate=rates[0], cancel_rate=rates[1], difference=diff)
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
        closure. Checks the source signature and compares cancellation groups
        using the shared matching rules.
    """
    signature = digest(DEFAULT_SOURCE)
    manifest = pd.read_csv(HERE.parent / 'data/source_manifest.csv').set_index('file')
    assert signature == manifest.loc[DEFAULT_SOURCE.name, 'sha256']
    items = []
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
            start += len(rows)
    frame = pd.DataFrame(items)
    assert frame.case_id.is_unique and (len(frame), start-2) == (251734, 1595923)
    included = frame[frame.selection == 'included']
    summary, estimates = compare(included)
    #  Write one traceable record per source item, plus inclusion counts, group results and adjusted differences.
    OUT.mkdir(exist_ok=True)
    for col in ['cancelled','gr_effective','ir_effective','count_failure','timing_failure','matching_failure']:
        frame[col] = frame[col].astype('Int64')
    assert {event['case_id'] for event in examples} == example_ids
    pd.DataFrame(examples).to_csv(OUT / 'h2_case_evidence.csv', index=False)
    frame.to_csv(OUT / 'h2_cases.csv', index=False)
    frame.groupby(['category','selection']).agg(cases=('case_id', 'size'),
        timing_fail=('timing_failure', 'sum')).to_csv(OUT / 'h2_selection.csv')
    pd.DataFrame(summary).to_csv(OUT / 'h2_results.csv', index=False)
    pd.DataFrame([estimates]).to_csv(OUT / 'h2_estimates.csv', index=False)
    (OUT / 'h2_run.json').write_text(json.dumps(dict(source_sha256=signature,
        spec_sha256=digest(HERE/'h2_analysis.md'), analysis_years=list(ANALYSIS_YEARS),
        year_filter='all_original_events', closure_required=True,
        matching_checks=['effective_counts', 'timing'],
        events=start-2, cases=len(frame), included_cases=len(included)), indent=2))


if __name__ == '__main__':
    main()
