"""Shared closure and matching rules for the two procurement hypotheses."""
import hashlib
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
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
# 两个假设使用同一源文件指纹方法及同一套逐项目规则判定。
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
CHANGES = {'Change Price', 'Change Quantity', 'Change Currency'}

# Only strict reversals fail. A simultaneous prerequisite counts as already recorded.
# 只标记明确倒序，同刻的前置记录视为已经出现。较早的清账违规不会被后续补录抹掉。
def timing_failures(events: list, category: str) -> list[str]:
    """Identify strict project-level reversals of the required activity order.
    
    Args:
        events: Tuples of activity name, parsed datetime and recorded amount.
        category: Purchasing category determining applicable precedence rules.
    Returns:
        Failed T1-T5 rule names, in rule order. Missing activities are left
        to count checks. Equal timestamps pass.
    Notes:
        First occurrences establish prerequisite presence for every clearance.
        Later corrections cannot erase an earlier observed timing failure.
    
    >>> early = datetime.fromisoformat('2018-01-01T00:00:00+00:00')
    >>> later = datetime.fromisoformat('2018-01-02T00:00:00+00:00')
    >>> timing_failures([(PO, early, '100'), (GR, early, '100'), (IR, early, '100'), (CLEAR, early, '100')], AFTER)
    []
    >>> events = [(PO, early, '100'), (IR, early, '100'), (CLEAR, early, '100'), (GR, later, '100'), (CLEAR, later, '100')]
    >>> timing_failures(events, BEFORE)
    ['T3_clear_before_gr']
    >>> timing_failures([(PO, early, '100'), (IR, early, '100'), (GR, later, '100')], AFTER)
    ['T5_ir_before_gr']
    """
    first = {}
    for activity, when, amount in events:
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
# 每个采购行项目先判断能否确认日志结案，再判断适用的匹配规则。
def score(rows: list[dict[str, str]]) -> dict:
    """Determine observable closure and apply an item's matching rules.
    
    Args:
        rows: Complete source events for one item, with category, activity,
            timestamp and Cumulative net worth (EUR) fields.
    Returns:
        A selection reason and any observed timing failures. Included items
        also receive effective counts, failure flags, monetary status,
        failed rule names and the closure time.
    Raises:
        ValueError: If an included item lacks exactly one PO creation.
    Notes:
        Every original event must fall in ANALYSIS_YEARS in UTC. An event
        outside that range excludes the whole case without trimming events.
        Closure is a separate inclusion requirement.
        One reversal offsets one posting. Monetary checks use the declared
        creation-value/netting convention. Complex monetary cases can remain
        unknown even when the full logged-value screen passes.
    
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
    >>> result['proxy_failure'], result['guarded']
    (0, 'unknown')
    >>> score([row for row in rows if row['time:timestamp'] != '2018-01-04T00:00:00+00:00'])['count_failure']
    1
    """
    category = rows[0]['case:Item Category']
    if category not in CATEGORIES:
        return dict(selection='out_of_scope')
    # Use the last GR for consignment and the last clearance for three-way items as the candidate endpoint.
    # 寄售取末次收货，三方匹配取末次清账，作为候选结案点。
    terminal = GR if category == CONSIGN else CLEAR
    events = [(r['concept:name'], datetime.fromisoformat(r['time:timestamp']).astimezone(timezone.utc), r['Cumulative net worth (EUR)'])
              for r in rows]
    time_reasons = timing_failures(events, category)
    timing = dict(timing_failure=int(bool(time_reasons)), timing_failed_rules='|'.join(time_reasons))
    # EN: Check every source event, including activities after the candidate closure; never trim the case.
    # 中文：检查原始项目的全部事件，包括候选结案之后的活动；不截断项目轨迹。
    if any(when.year not in ANALYSIS_YEARS for _, when, _ in events):
        return dict(selection='outside_year_range', **timing)
    end = max((when for act, when, _ in events if act == terminal), default=None)
    #  Keep observed timing failures even when a trace cannot enter the closed-case comparison.
    #结案不明的项目仍保留已观察到的倒序，另列出来，不把它们混入已结案分母。
    if end is None:
        return dict(selection='missing_milestone', **timing)
    if any(act in POSTINGS and when > end for act, when, _ in events):
        return dict(selection='posting_after_milestone', **timing)
    #  Subtract cancellations from their corresponding receipt counts before checking the category rules.
    # 从收货、收票登记次数中分别减去对应取消次数，再按类别判断有效次数。
    counts = Counter(act for act, when, _ in events if when <= end)
    gr = counts[GR] - counts[CG]
    ir = counts[IR] - counts[CI]
    tests = {'gr_positive': gr > 0}
    if category != CONSIGN:
        tests.update(ir_positive=ir > 0, cleared=counts[CLEAR] > 0, equal_counts=gr == ir)
    count_failure = not all(tests.values())
    # For the amount screen, assume the value on a reversal offsets the corresponding type of posting.
    # 金额筛查采用一项假定：冲销行上的金额抵减同类登记金额。
    values = Counter()
    for act, when, value in events:
        if when <= end and act in (PO, GR, IR, CG, CI):
            values[act] += Decimal(value)
    net_gr = values[GR] - values[CG]
    net_ir = values[IR] - values[CI]
    #  Use the creation amount as the PO value. Compare it with the applicable receipt amounts using effective counts.
    # 以建单时的金额作订单行金额，结合有效次数，按类别核对收货或收票金额。
    if counts[PO] != 1:
        raise ValueError('Expected exactly one PO creation at or before closure')
    if category == CONSIGN:
        if gr > 0:
            tests['po_gr_value'] = values[PO] * gr == net_gr
    else:
        tests['gr_ir_value'] = net_gr == net_ir
        if ir > 0:
            tests['po_ir_value'] = values[PO] * ir == net_ir
    # Keep all failed rule names for review but count each failed item only once.
    # 保留所有失败规则供回查，汇总未通过项目时每个项目只计一次。
    reasons = [name for name, passed in tests.items() if not passed] + time_reasons
    non_monetary_failure = count_failure or bool(time_reasons)
    # In the conservative outcome, mark a complex item with passing counts as financially unresolved.
    # 在保守口径中，复杂项目即使次数通过，金额仍标为待定。
    simple = counts[GR] == 1 and (category == CONSIGN or counts[IR] == 1)
    simple = simple and not any(counts[a] for a in {CG, CI} | SUB | CHANGES)
    guarded = 'fail' if non_monetary_failure or (simple and reasons) else 'pass' if simple else 'unknown'
    # Flag the paper's extra completion conditions for a separate comparison.
    # 标记是否满足论文额外的结案次数条件，供单独对照。
    paper_complete = (category == CONSIGN or (category == AFTER and ir >= gr)
                      or (category == BEFORE and ir == gr))
    return dict(selection='included', close_utc=end.isoformat(), cancelled=int(counts[CG] > 0), **timing,
                gr_effective=gr, ir_effective=ir, count_failure=int(count_failure), non_monetary_failure=int(non_monetary_failure),
                proxy_failure=int(bool(reasons)), guarded=guarded, failed_rules='|'.join(reasons),
                paper_complete=paper_complete)


