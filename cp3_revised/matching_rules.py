"""Shared closure and matching rules for the two procurement hypotheses."""
import hashlib
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_SOURCE = Path('/Users/yidanhuang/PycharmProjects/ERP_Process_Mining/BPI_2019.csv')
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

# EN: Both hypotheses use the same source signature and the same item-level rule evaluation.
# 中文：两个假设使用同一源文件指纹方法及同一套逐项目规则判定。
def digest(path: Path) -> str:
    """Return a SHA-256 signature for the supplied file."""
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
AMBIGUOUS = {CG, CI, 'Cancel Subsequent Invoice'} | REOPEN
CHANGES = {'Change Price', 'Change Quantity', 'Change Currency'}

# EN: Evaluate closure and the applicable matching rules once per purchase item.
# 中文：每个采购行项目先判断能否确认日志结案，再判断适用的匹配规则。
def score(rows):
    category = rows[0]['case:Item Category']
    if category not in CATEGORIES:
        return dict(selection='out_of_scope')
    # EN: Use the last GR for consignment and the last clearance for three-way items as the candidate endpoint.
    # 中文：寄售取末次收货，三方匹配取末次清账，作为候选结案点。
    terminal = GR if category == CONSIGN else CLEAR
    events = [(r['concept:name'], datetime.fromisoformat(r['time:timestamp']), r['Cumulative net worth (EUR)'])
              for r in rows]
    end = max((when for act, when, _ in events if act == terminal), default=None)
    # EN: Exclude missing endpoints, relevant later postings and reversals or reopenings tied with the endpoint.
    # 中文：缺少结束活动、之后又有相关过账，或同刻存在冲销、删除或重启时，结案状态不明。
    if end is None:
        return dict(selection='missing_milestone')
    if any(act in POSTINGS and when > end for act, when, _ in events):
        return dict(selection='posting_after_milestone')
    if any(act in AMBIGUOUS and when == end for act, when, _ in events):
        return dict(selection='ambiguous_terminal_tie')
    # EN: Subtract cancellations from their corresponding receipt counts before checking the category rules.
    # 中文：从收货、收票登记次数中分别减去对应取消次数，再按类别判断有效次数。
    counts = Counter(act for act, when, _ in events if when <= end)
    gr = counts[GR] - counts[CG]
    ir = counts[IR] - counts[CI]
    tests = {'gr_positive': gr > 0}
    if category != CONSIGN:
        tests.update(ir_positive=ir > 0, cleared=counts[CLEAR] > 0, equal_counts=gr == ir)
    count_failure = not all(tests.values())
    # EN: For the amount screen, assume the value on a reversal offsets the corresponding type of posting.
    # 中文：金额筛查采用一项假定：冲销行上的金额抵减同类登记金额。
    values = Counter()
    for act, when, value in events:
        if when <= end and act in (PO, GR, IR, CG, CI):
            values[act] += Decimal(value)
    net_gr = values[GR] - values[CG]
    net_ir = values[IR] - values[CI]
    # EN: Use the creation amount as the PO value. Compare it with the applicable receipt amounts using effective counts.
    # 中文：以建单时的金额作订单行金额，结合有效次数，按类别核对收货或收票金额。
    if counts[PO] != 1:
        raise ValueError('Expected exactly one PO creation at or before closure')
    if category == CONSIGN:
        if gr > 0:
            tests['po_gr_value'] = values[PO] * gr == net_gr
    else:
        tests['gr_ir_value'] = net_gr == net_ir
        if ir > 0:
            tests['po_ir_value'] = values[PO] * ir == net_ir
    # EN: Keep all failed rule names for review but count each failed item only once.
    # 中文：保留所有失败规则供回查，汇总未通过项目时每个项目只计一次。
    reasons = [name for name, passed in tests.items() if not passed]
    # EN: In the conservative outcome, mark a complex item with passing counts as financially unresolved.
    # 中文：在保守口径中，复杂项目即使次数通过，金额仍标为待定。
    simple = counts[GR] == 1 and (category == CONSIGN or counts[IR] == 1)
    simple = simple and not any(counts[a] for a in {CG, CI} | SUB | CHANGES)
    guarded = 'fail' if count_failure or (simple and reasons) else 'pass' if simple else 'unknown'
    # EN: Flag the paper's extra completion conditions for a separate comparison.
    # 中文：标记是否满足论文额外的结案次数条件，供单独对照。
    paper_complete = (category == CONSIGN or (category == AFTER and ir >= gr)
                      or (category == BEFORE and ir == gr))
    return dict(selection='included', close_utc=end.isoformat(), cancelled=int(counts[CG] > 0),
                gr_effective=gr, ir_effective=ir, count_failure=int(count_failure),
                proxy_failure=int(bool(reasons)), guarded=guarded, failed_rules='|'.join(reasons),
                paper_complete=paper_complete)


