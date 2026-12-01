"""Stream XES/CSV reconciliation."""
import argparse
import csv
import hashlib
import json
import platform
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Mapping, Optional, Sequence
import xml.etree.ElementTree as ET

CORE = ['Create Purchase Order Item', 'Record Goods Receipt', 'Record Invoice Receipt', 'Clear Invoice']
# EN: Convert timestamps to UTC so the same instant compares equal across time zones.
# 中文：把时间换算为 UTC，确保跨时区记录的同一时刻能对上。
def stamp(value: str) -> datetime:
    """Convert an ISO timestamp to a timezone-aware UTC datetime.
    
    Args:
        value: Timestamp containing a UTC offset or a trailing Z.
    Returns:
        The same instant expressed in UTC.
    Raises:
        ValueError: If the text is invalid or has no timezone.
    
    >>> stamp('2018-01-01T00:00:00Z').isoformat()
    '2018-01-01T00:00:00+00:00'
    >>> stamp('2017-12-31T18:00:00-06:00') == stamp('2018-01-01T00:00:00Z')
    True
    >>> stamp('2018-01-01T00:00:00')
    Traceback (most recent call last):
        ...
    ValueError: Timestamp lacks timezone
    """
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('Timestamp lacks timezone')
    return result.astimezone(timezone.utc)

# EN: Compare amounts as decimals and flags as booleans while keeping identifiers exact.
# 中文：金额按十进制数比较，布尔标志忽略大小写，编号则按原文比较以保留前导零。
def equivalent(key: str, left: str, right: str) -> bool:
    """Compare two source values using the field's data type.
    
    Args:
        key: Original XES/CSV field name.
        left: Value from one source.
        right: Value from the other source.
    Returns:
        Whether the values agree after field-specific normalization.
        Identifiers and other text are compared exactly.
    
    >>> equivalent('Cumulative net worth (EUR)', '100', '100.0')
    True
    >>> equivalent('Cumulative net worth (EUR)', '100', '101')
    False
    >>> equivalent('case:Goods Receipt', 'true', 'True')
    True
    >>> equivalent('case:Item', '00001', '1')
    False
    >>> equivalent('time:timestamp', '2018-01-01T00:00:00Z', '2017-12-31T18:00:00-06:00')
    True
    """
    if key == 'time:timestamp':
        return stamp(left) == stamp(right)
    if key == 'Cumulative net worth (EUR)':
        return Decimal(left) == Decimal(right)
    if key in ('case:Goods Receipt', 'case:GR-Based Inv. Verif.'):
        return left.lower() == right.lower()
    return left == right

# EN: Write a header once, using the supplied columns or the first record's keys.
# 中文：表头只写一次，列名取自指定字段或首条记录。
def write_csv(path: Path, records: Iterable[Mapping[str, object]], fields: Optional[Sequence[str]] = None) -> None:
    """Write records to a UTF-8 CSV, including a header.
    
    Args:
        path: Destination file in an existing directory.
        records: Records to write; the input may be an iterator.
        fields: Column order. If omitted, use the first record's keys.
    Returns:
        None. Creates or replaces the destination file.
    """
    records = iter(records)
    first = next(records, None)
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields or list(first or {}))
        writer.writeheader()
        if first is not None:
            writer.writerow(first)
        writer.writerows(records)

def run(source: Path, output: Path) -> None:
    """Reconcile XES events with CSV rows and summarize each purchase item.
    
    Args:
        source: Directory containing BPI_2019.csv and BPI_Challenge_2019.xes.
        output: Directory for source signatures, fields, cases and metrics.
    Returns:
        None. Writes CSV/JSON outputs and prints reconciliation counts.
    Raises:
        SystemExit: If any final reconciliation check fails.
    Notes:
        Reads both sources in their existing event order and retains all events.
    """
    output.mkdir(parents=True, exist_ok=True)
    # EN: Hash both source files so later analyses can identify the exact inputs.
    # 中文：记录 CSV 和 XES 的文件指纹，供后续分析核对输入版本。
    inventory = []
    for path in (source / 'BPI_2019.csv', source / 'BPI_Challenge_2019.xes'):
        if path.is_file():
            digest = hashlib.sha256()
            with path.open('rb') as handle:
                for block in iter(lambda: handle.read(4 * 1024 * 1024), b''):
                    digest.update(block)
            inventory.append({'file': path.name, 'bytes': path.stat().st_size, 'sha256': digest.hexdigest()})
    write_csv(output / 'source_manifest.csv', inventory)
    metrics = Counter()
    activities, categories, itemtypes, missing, uniques = Counter(), Counter(), Counter(), Counter(), {}
    seen_cases, documents = set(), set()
    examples, rows = [], []
    earliest = latest = None
    with (source / 'BPI_2019.csv').open(newline='', encoding='utf-8') as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames
        uniques = {f: set() for f in fields}
        # EN: Read one purchase-item trace at a time and align its events with consecutive CSV rows.
        # 中文：每次读取一个采购行项目的 XES 轨迹，并与连续的 CSV 行逐条对照。
        parser = ET.iterparse(source / 'BPI_Challenge_2019.xes', events=('start', 'end'))
        _, root = next(parser)
        for event, node in parser:
            if event != 'end' or node.tag != 'trace':
                continue
            # EN: Check that each case ID is unique and equals the document number plus the item number.
            # 中文：检查项目编号是否唯一，以及它是否由采购订单号和行号组成。
            attrs = {'case:' + child.attrib['key']: child.attrib.get('value', '') for child in node if child.tag != 'event'}
            cid = attrs['case:concept:name']
            metrics['duplicate_trace_ids'] += cid in seen_cases
            seen_cases.add(cid)
            documents.add(attrs['case:Purchasing Document'])
            metrics['case_id_composition_errors'] += cid != attrs['case:Purchasing Document'] + '_' + attrs['case:Item']
            category = attrs['case:Item Category']
            categories[category] += 1
            itemtypes[attrs['case:Item Type']] += 1
            first, counts, values, timestamps, fingerprints = {}, Counter(), set(), Counter(), set()
            start_row = metrics['events'] + 2
            prev = None
            case_bad_time = 0
            for child in node:
                if child.tag != 'event':
                    continue
                # EN: Combine item and event fields, then compare them with the next CSV row.
                # 中文：把项目字段和事件字段合成一行，与 CSV 的下一行逐字段核对。
                record = {**attrs, **{a.attrib['key']: a.attrib.get('value', '') for a in child}}
                row = next(reader, None)
                metrics['events'] += 1
                if row is None:
                    metrics['missing_csv_rows'] += 1
                else:
                    metrics['csv_rows_compared'] += 1
                    differing = [k for k in fields if not equivalent(k, record.get(k, ''), row.get(k, ''))]
                    metrics['mismatched_rows'] += bool(differing)
                    metrics['unmapped_xes_fields'] += len(set(record) - set(fields))
                    if differing and len(examples) < 20:
                        examples.append({'case_id': cid, 'csv_row': metrics['events'] + 1, 'fields': differing})
                    for k in fields:
                        value = row.get(k, '')
                        missing[k] += value == ''
                        uniques[k].add(value)
                # EN: Track activity counts, first timestamps and distinct amounts within this item.
                # 中文：在当前项目内统计活动次数、首次出现时间和不同金额。
                act = record['concept:name']
                when = stamp(record['time:timestamp'])
                first[act] = min(when, first.get(act, when))
                counts[act] += 1
                activities[act] += 1
                values.add(Decimal(record['Cumulative net worth (EUR)']))
                metrics['negative_amount_events'] += Decimal(record['Cumulative net worth (EUR)']) < 0
                metrics['zero_amount_events'] += Decimal(record['Cumulative net worth (EUR)']) == 0
                case_bad_time += when.year < 2018
                metrics['decreasing_adjacent_timestamps'] += prev is not None and when < prev
                prev = when
                earliest = when if earliest is None else min(earliest, when)
                latest = when if latest is None else max(latest, when)
                timestamps[when] += 1
                # EN: Count each full event row seen again within this item, keeping the first occurrence out of the duplicate count.
                # 中文：同一项目内，所有字段都相同且再次出现才计为重复，首次出现不计入重复数。
                fingerprint = tuple(sorted(record.items()))
                metrics['exact_duplicate_event_rows_excess'] += fingerprint in fingerprints
                fingerprints.add(fingerprint)
            metrics['cases'] += 1
            metrics['events_before_2018'] += case_bad_time
            metrics['cases_with_pre2018_events'] += bool(case_bad_time)
            metrics['cases_with_timestamp_ties'] += any(v > 1 for v in timestamps.values())
            metrics['cases_with_constant_amount'] += len(values) == 1
            metrics['cases_with_clear_invoice'] += counts['Clear Invoice'] > 0
            metrics['cases_with_all_four_core_events'] += all(counts[a] > 0 for a in CORE)
            # EN: Keep one summary per item with its source row range and first milestone times.
            # 中文：每个项目保存一行，列出原 CSV 行号范围及各核心活动首次发生的时间。
            summary = {'case_id': cid, 'item_category': category, 'item_type': attrs['case:Item Type'], 'company': attrs['case:Company'], 'vendor': attrs['case:Vendor'], 'event_count': sum(counts.values()), 'csv_first_row': start_row, 'csv_last_row': metrics['events'] + 1, 'amount_distinct_count': len(values), 'pre2018_event_count': case_bad_time, 'has_timestamp_ties': any(v > 1 for v in timestamps.values()), 'has_clear_invoice': counts['Clear Invoice'] > 0}
            summary.update({a + '_count': counts[a] for a in CORE})
            summary.update({a + '_first_utc': first[a].isoformat() if a in first else '' for a in CORE})
            rows.append(summary)
            node.clear()
            root.clear()
            if metrics['cases'] % 50000 == 0:
                print(f"Validated {metrics['cases']:,} cases", flush=True)
        metrics['extra_csv_rows'] = sum(1 for _ in reader)
    write_csv(output / 'case_summary.csv', rows)
    write_csv(output / 'field_profile.csv', [{'field': f, 'scope': 'case' if f.startswith('case:') else 'event', 'blank_events': missing[f], 'distinct_values_including_blank': len(uniques[f])} for f in fields])
    # EN: Check the source comparison and verify that item event counts add up to the log total.
    # 中文：核对源文件差异，并确认各项目事件数之和等于全日志事件数。
    checks = {k: metrics[k] == 0 for k in ('duplicate_trace_ids', 'case_id_composition_errors', 'missing_csv_rows', 'extra_csv_rows', 'mismatched_rows', 'unmapped_xes_fields')}
    checks['case_event_conservation'] = sum(r['event_count'] for r in rows) == metrics['events']
    result = {'metrics': dict(metrics), 'documents': len(documents), 'date_min': earliest.isoformat(), 'date_max': latest.isoformat(), 'categories': dict(categories), 'item_types': dict(itemtypes), 'activities': dict(activities), 'checks': checks, 'mismatch_examples': examples, 'python_version': platform.python_version(), 'excluded_events': 0, 'excluded_cases': 0}
    (output / 'validation_metrics.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))
    if not all(checks.values()):
        raise SystemExit('Reconciliation checks failed; inspect metrics before continuing.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.source, args.output)
