"""Shared year selection, clearance checks and separate case observations."""
import hashlib
from collections import Counter
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_SOURCE = Path('/Users/yidanhuang/PycharmProjects/ERP_Process_Mining/BPI_2019.csv')
ANALYSIS_YEARS = (2018, 2019)
AFTER = '3-way match, invoice after GR'
BEFORE = '3-way match, invoice before GR'
PO = 'Create Purchase Order Item'
GR = 'Record Goods Receipt'
IR = 'Record Invoice Receipt'
CLEAR = 'Clear Invoice'
CG = 'Cancel Goods Receipt'
CI = 'Cancel Invoice Receipt'
PRICE = 'Change Price'
QTY = 'Change Quantity'

#  Both hypotheses use the same source signature and the same item-level rule evaluation.
def digest(path: Path) -> str:
    """Calculate a file's SHA-256 signature without loading the whole file.
    
    Args:
        path: Existing readable file.
    Returns:
        A hexadecimal signature identifying the file contents.
    """
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(2**20), b''):
            result.update(block)
    return result.hexdigest()

CONSIGN = 'Consignment'
CATEGORIES = (AFTER, BEFORE, CONSIGN)
SUB = {'Record Subsequent Invoice', 'Cancel Subsequent Invoice'}
REOPEN = {'Delete Purchase Order Item', 'Reactivate Purchase Order Item'}
POSTINGS = {GR, IR, CG, CI} | SUB | REOPEN

# Only strict reversals fail. A simultaneous prerequisite counts as already recorded.
def timing_failures(events: list, category: str) -> list[str]:
    """Identify strict project-level reversals of the required activity order.
    
    Args:
        events: Tuples of activity name and parsed datetime.
        category: Purchasing category determining applicable precedence rules.
    Returns:
        Failed T1-T5 rule names, in rule order. Missing activities are left
        to count checks. Equal timestamps pass.
    Notes:
        First occurrences establish prerequisite presence for every clearance.
        Later corrections cannot erase an earlier observed timing failure.
    
    >>> early = datetime.fromisoformat('2018-01-01T00:00:00+00:00')
    >>> later = datetime.fromisoformat('2018-01-02T00:00:00+00:00')
    >>> timing_failures([(PO, early), (GR, early), (IR, early), (CLEAR, early)], AFTER)
    []
    >>> events = [(PO, early), (IR, early), (CLEAR, early), (GR, later), (CLEAR, later)]
    >>> timing_failures(events, BEFORE)
    ['T3_clear_before_gr']
    >>> timing_failures([(PO, early), (IR, early), (GR, later)], AFTER)
    ['T5_ir_before_gr']
    """
    first = {}
    for activity, when in events:
        first[activity] = min(first.get(activity, when), when)
    comparisons = [('T1_gr_before_po', GR, PO)]
    if category != CONSIGN:
        comparisons.extend([('T2_ir_before_po', IR, PO),
                            ('T3_clear_before_gr', CLEAR, GR),
                            ('T4_clear_before_ir', CLEAR, IR)])
        if category == AFTER:
            comparisons.append(('T5_ir_before_gr', IR, GR))
    return [name for name, later, prerequisite in comparisons
            if later in first and prerequisite in first and first[later] < first[prerequisite]]


# Evaluate every three-way clearance using the receipt state available then.
def clearance_checks(events: list, category: str) -> list[dict]:
    """Check the receipt state at every three-way clearance timestamp.

    Args:
        events: Activity/datetime pairs for one complete original case.
        category: One of the two three-way purchasing categories.
    Returns:
        One record per Clear Invoice event, with effective counts and failures.
        All events tied with a clearance are included, regardless of row order.
    Notes:
        Later receipts cannot repair an earlier failed checkpoint. Events after
        the last clearance do not change the already observed clearance result.
    """
    checks = []
    counts = Counter()
    prefix = []
    for when, batch in groupby(sorted(events, key=lambda event: event[1]),
                               key=lambda event: event[1]):
        simultaneous = list(batch)
        prefix.extend(simultaneous)
        counts.update(activity for activity, _ in simultaneous)
        clearances = sum(activity == CLEAR for activity, _ in simultaneous)
        if not clearances:
            continue
        gr = counts[GR] - counts[CG]
        ir = counts[IR] - counts[CI]
        tests = {'po_created': counts[PO] == 1,
                 'gr_positive': gr > 0, 'ir_positive': ir > 0,
                 'equal_counts': gr == ir}
        count_reasons = [name for name, passed in tests.items() if not passed]
        time_reasons = timing_failures(prefix, category)
        for _ in range(clearances):
            checks.append(dict(clearance_number=len(checks) + 1,
                               clearance_utc=when.isoformat(),
                               gr_effective=gr, ir_effective=ir,
                               cancelled=int(counts[CG] > 0),
                               count_failure=int(bool(count_reasons)),
                               timing_failure=int(bool(time_reasons)),
                               matching_failure=int(bool(count_reasons or time_reasons)),
                               timing_failed_rules='|'.join(time_reasons),
                               failed_rules='|'.join(count_reasons + time_reasons)))
    return checks


def score(rows: list[dict[str, str]]) -> dict:
    """Select three-way clearance cases and retain separate observations.

    Args:
        rows: All original source events for one purchase-order item.
    Returns:
        Selection status, full-trace observations and, for cleared three-way
        cases, per-clearance checks and a case-level failure summary.
        Pending and consignment cases have no main matching-failure outcome.
    Raises:
        ValueError: If an in-year case lacks exactly one PO creation.
    Notes:
        Every original timestamp must fall in 2018 or 2019 UTC. Related
        postings after clearance are retained and flagged, never excluded.
        Consignment is an end-of-log observation, not evidence of closure.

    >>> steps = [(PO, 1), (GR, 2), (CG, 3), (GR, 4), (IR, 5), (CLEAR, 6)]
    >>> rows = [
    ...     {'case:Item Category': BEFORE, 'concept:name': activity,
    ...      'time:timestamp': f'2018-01-{day:02d}T00:00:00+00:00'}
    ...     for activity, day in steps
    ... ]
    >>> result = score(rows)
    >>> result['selection'], result['gr_effective'], result['ir_effective']
    ('included', 1, 1)
    >>> result['matching_failure'], result['count_failure']
    (0, 0)
    >>> score([row for row in rows if row['concept:name'] != CLEAR])['selection']
    'pending_clearance'
    >>> score(rows + [{**rows[0], 'concept:name': CG,
    ...                 'time:timestamp': '2018-01-07T00:00:00+00:00'}])['post_clearance_gr_cancellations']
    1
    """
    category = rows[0]['case:Item Category']
    if category not in CATEGORIES:
        return dict(selection='out_of_scope')
    events = [(row['concept:name'],
               datetime.fromisoformat(row['time:timestamp']).astimezone(timezone.utc))
              for row in rows]
    observed_reasons = timing_failures(events, category)
    observed = dict(observed_timing_failure=int(bool(observed_reasons)),
                    observed_timing_failed_rules='|'.join(observed_reasons))
    if any(when.year not in ANALYSIS_YEARS for _, when in events):
        return dict(selection='outside_year_range', **observed)
    counts = Counter(activity for activity, _ in events)
    if counts[PO] != 1:
        raise ValueError('Expected exactly one PO creation in the original case')
    observed.update(observation_end_utc=max(when for _, when in events).isoformat(),
                    gr_records_at_end=counts[GR], ir_records_at_end=counts[IR],
                    gr_effective_at_end=counts[GR] - counts[CG],
                    ir_effective_at_end=counts[IR] - counts[CI],
                    observed_cancelled=int(counts[CG] > 0))
    if category == CONSIGN:
        has_receipt = bool(counts[GR] or counts[CG])
        gr_issue = counts[GR] - counts[CG] <= 0
        status = ('no_receipt_posting' if not has_receipt else
                  'nonpositive_effective_gr' if gr_issue else 'positive_effective_gr')
        return dict(selection='consignment_observed', **observed,
                    gr_observation_status=status,
                    observed_gr_issue=int(gr_issue) if has_receipt else None,
                    observed_issue=int(gr_issue or bool(observed_reasons)) if has_receipt else None)
    checks = clearance_checks(events, category)
    if not checks:
        return dict(selection='pending_clearance', **observed)
    last = checks[-1]
    end = datetime.fromisoformat(last['clearance_utc'])
    all_reasons = list(dict.fromkeys(reason for check in checks
                                    for reason in check['failed_rules'].split('|') if reason))
    time_reasons = list(dict.fromkeys(reason for check in checks
                                     for reason in check['timing_failed_rules'].split('|') if reason))
    failed_checks = [check for check in checks if check['matching_failure']]
    return dict(selection='included', **observed,
                last_clearance_utc=end.isoformat(), clearance_count=len(checks),
                failed_clearances=len(failed_checks),
                first_failed_clearance_utc=failed_checks[0]['clearance_utc'] if failed_checks else '',
                cancelled=last['cancelled'],
                gr_effective=last['gr_effective'], ir_effective=last['ir_effective'],
                count_failure=int(any(check['count_failure'] for check in checks)),
                timing_failure=int(any(check['timing_failure'] for check in checks)),
                matching_failure=int(bool(failed_checks)),
                last_clearance_failure=last['matching_failure'],
                timing_failed_rules='|'.join(time_reasons), failed_rules='|'.join(all_reasons),
                post_clearance_postings=sum(activity in POSTINGS and when > end
                                            for activity, when in events),
                post_clearance_gr_cancellations=sum(activity == CG and when > end
                                                    for activity, when in events),
                post_clearance_changes=sum(activity in (PRICE, QTY) and when > end
                                           for activity, when in events),
                clearance_checks=checks)


