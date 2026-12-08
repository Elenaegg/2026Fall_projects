"""Shared closure and matching rules for the two procurement hypotheses."""
import hashlib
from collections import Counter
from datetime import datetime, timezone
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


#  Evaluate closure and the applicable matching rules once per purchase item.
def score(rows: list[dict[str, str]]) -> dict:
    """Determine observable closure and apply an item's matching rules.
    
    Args:
        rows: Complete source events for one item, with category, activity
            and timestamp fields.
    Returns:
        A selection reason and any observed timing failures. Included items
        also receive effective counts, count/timing failure flags,
        failed rule names and the closure time.
    Raises:
        ValueError: If an included item lacks exactly one PO creation.
    Notes:
        Every original event must fall in ANALYSIS_YEARS in UTC. An event
        outside that range excludes the whole case without trimming events.
        Closure is a separate inclusion requirement.
        One reversal offsets one corresponding receipt event. A case fails
        if any applicable effective-count or timing rule fails.
    
    >>> steps = [(PO, 1), (GR, 2), (CG, 3), (GR, 4), (IR, 5), (CLEAR, 6)]
    >>> rows = [
    ...     {'case:Item Category': BEFORE,
    ...      'concept:name': activity,
    ...      'time:timestamp': f'2018-01-{day:02d}T00:00:00+00:00',
    ...      'Cumulative net worth (EUR)': '100'}
    ...     for activity, day in steps
    ... ]
    >>> result = score(rows)
    >>> result['selection'], result['gr_effective'], result['ir_effective']
    ('included', 1, 1)
    >>> result['matching_failure'], result['count_failure']
    (0, 0)
    >>> score([row for row in rows if row['time:timestamp'] != '2018-01-04T00:00:00+00:00'])['count_failure']
    1
    """
    category = rows[0]['case:Item Category']
    if category not in CATEGORIES:
        return dict(selection='out_of_scope')
    # Use the last GR for consignment and the last clearance for three-way items as the candidate endpoint.
    terminal = GR if category == CONSIGN else CLEAR
    events = [(r['concept:name'], datetime.fromisoformat(r['time:timestamp']).astimezone(timezone.utc))
              for r in rows]
    time_reasons = timing_failures(events, category)
    timing = dict(timing_failure=int(bool(time_reasons)), timing_failed_rules='|'.join(time_reasons))
    # Check every source event, including activities after the candidate closure; never trim the case.
    if any(when.year not in ANALYSIS_YEARS for _, when in events):
        return dict(selection='outside_year_range', **timing)
    end = max((when for act, when in events if act == terminal), default=None)
    # Keep observed timing failures even when a trace cannot enter the closed-case comparison.
    if end is None:
        return dict(selection='missing_milestone', **timing)
    if any(act in POSTINGS and when > end for act, when in events):
        return dict(selection='posting_after_milestone', **timing)
    # Subtract cancellations from their corresponding receipt counts before checking the category rules.
    counts = Counter(act for act, when in events if when <= end)
    gr = counts[GR] - counts[CG]
    ir = counts[IR] - counts[CI]
    tests = {'gr_positive': gr > 0}
    if category != CONSIGN:
        tests.update(ir_positive=ir > 0, cleared=counts[CLEAR] > 0, equal_counts=gr == ir)
    count_failure = not all(tests.values())
    if counts[PO] != 1:
        raise ValueError('Expected exactly one PO creation at or before closure')
    # Keep all failed rule names for review but count each failed item only once.
    reasons = [name for name, passed in tests.items() if not passed] + time_reasons
    return dict(selection='included', close_utc=end.isoformat(), cancelled=int(counts[CG] > 0), **timing,
                gr_effective=gr, ir_effective=ir, count_failure=int(count_failure),
                matching_failure=int(bool(reasons)), failed_rules='|'.join(reasons))


