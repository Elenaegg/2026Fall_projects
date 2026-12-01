"""Discover observed directly-follows graphs from original activity sequences."""
import csv
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR'] = str(ROOT / '_internal_qa/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import networkx as nx
import pm4py
from pm4py.objects.log.obj import Event, Trace, EventLog
from validate_data import write_csv

CATEGORIES = {'3-way match, invoice after GR': 'after_gr', '3-way match, invoice before GR': 'before_gr', '2-way match': 'two_way', 'Consignment': 'consignment'}
SOURCE = Path('/Users/yidanhuang/PycharmProjects/ERP_Process_Mining/BPI_2019.csv')

# EN: Weight each sequence by its case count. Each consecutive activity pair contributes one directed edge occurrence.
# 中文：每种序列按项目数加权，每两个相邻活动贡献一次有方向的衔接。
def graph_counts(variants: Counter) -> tuple[Counter, Counter, Counter, Counter]:
    """Count activities, adjacent pairs and endpoints from weighted sequences.
    
    Args:
        variants: Nonempty activity tuples mapped to their case frequencies.
    Returns:
        Four counters for activities, directed adjacent pairs, starts and ends.
    
    >>> nodes, edges, starts, ends = graph_counts(Counter({('A', 'B', 'A'): 2, ('A',): 3}))
    >>> nodes['A'], nodes['B']
    (7, 2)
    >>> edges[('A', 'B')], edges[('B', 'A')], sum(edges.values())
    (2, 2, 4)
    >>> starts['A'], ends['A']
    (5, 5)
    """
    nodes, edges, starts, ends = Counter(), Counter(), Counter(), Counter()
    for seq, count in variants.items():
        nodes.update({a: n * count for a, n in Counter(seq).items()})
        edges.update({pair: n * count for pair, n in Counter(zip(seq, seq[1:])).items()})
        starts[seq[0]] += count
        ends[seq[-1]] += count
    return nodes, edges, starts, ends

def plot_graph(category: str, nodes: Counter, edges: Counter, cases: int, folder: Path) -> None:
    """Draw a category's frequent activities and their frequent adjacent links.
    
    Args:
        category: Source Item Category, present in CATEGORIES.
        nodes: Activity occurrence counts.
        edges: Adjacent-pair occurrence counts with a positive total.
        cases: Number of items represented by the complete graph.
        folder: Existing directory for the PNG and SVG files.
    Returns:
        None. Saves a map showing up to eight activities and twelve links.
    Notes:
        The coverage label refers to edge occurrences, not complete cases.
    """
    # EN: Display up to eight frequent activities and twelve frequent links between them to keep the map readable.
    # 中文：为方便读图，展示最多八个高频活动，以及这些活动之间最多十二条高频衔接。
    labels = [a for a, _ in nodes.most_common(8)]
    selected = [(a, b, n) for (a, b), n in edges.most_common() if a in labels and b in labels][:12]
    graph = nx.DiGraph()
    graph.add_nodes_from(labels)
    graph.add_weighted_edges_from(selected)
    pos = nx.circular_layout(graph)
    font = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
    fig, ax = plt.subplots(figsize=(13, 8), facecolor='#f7f9fc')
    ax.set_facecolor('#f7f9fc')
    nx.draw_networkx_nodes(graph, pos, ax=ax, node_size=1700, node_color='#145a78', edgecolors='white', linewidths=2)
    # EN: Use short labels in the graph and show the activity names in its legend.
    # 中文：图中用短编号标记活动，在旁边的图例列出完整名称。
    ids = {a: f'A{i+1}' for i, a in enumerate(labels)}
    nx.draw_networkx_labels(graph, pos, labels=ids, ax=ax, font_color='white', font_size=15)
    nx.draw_networkx_edges(graph, pos, ax=ax, arrowsize=20, node_size=1700, edge_color='#7d8f9e', connectionstyle='arc3,rad=0.14', width=1.7)
    nx.draw_networkx_edge_labels(graph, pos, ax=ax, edge_labels={(a,b): f'{n:,}' for a,b,n in selected if a != b}, font_size=8, rotate=False, label_pos=.35)
    for a, b, n in selected:
        if a == b:
            x, y = pos[a]
            ax.text(x, y + (.30 if y > .3 else -.30), f'loop: {n:,}', ha='center', fontsize=9)
    ax.set_xlim(-1.55, 2.8)
    ax.set_ylim(-1.45, 1.5)
    for i, a in enumerate(labels):
        ax.text(1.45, 1.15-i*.27, f'{ids[a]}  {a}\n       {nodes[a]:,} events', fontsize=9, va='top')
    # EN: Measure coverage against all edge occurrences, including links omitted from the figure.
    # 中文：用图中衔接的出现次数除以全部衔接出现次数，得到图的覆盖率。
    shown = sum(n for _,_,n in selected)
    total = sum(edges.values())
    fig.suptitle(f'{category}\nObserved directly-follows view / 观测直接相继关系', fontproperties=font, fontsize=19, x=.08, ha='left')
    fig.text(.07,.045,f'{cases:,} cases retained / 保留全部Case · Top 8 activities, top 12 eligible edges / 展示高频节点与边\nEdge occurrence coverage / 边出现次数覆盖率: {shown/total:.1%}. Arrows show adjacency, not causality / 箭头不代表因果。', fontproperties=font,fontsize=11)
    ax.axis('off')
    fig.subplots_adjust(top=.83,bottom=.14,left=.03,right=.98)
    slug = CATEGORIES[category]
    fig.savefig(folder / f'{slug}_dfg.svg')
    fig.savefig(folder / f'{slug}_dfg.png', dpi=150)
    plt.close(fig)

def run() -> None:
    """Discover original BPI activity sequences and draw four category maps.
    
    Returns:
        None. Writes category, variant and edge tables, four PNG/SVG maps,
        run metadata and internal count checks.
    Notes:
        SOURCE must group each item's rows together in validated time order.
        Timestamp ties retain source order. PM4Py independently checks counts.
    """
    out, figs = ROOT/'results/discovery', ROOT/'visualizations/process_models'
    out.mkdir(parents=True,exist_ok=True)
    figs.mkdir(parents=True,exist_ok=True)
    variants = defaultdict(Counter)
    sample_ids = {}
    # EN: Read complete items in source order, keeping one example case per sequence.
    # 中文：按原始顺序读取完整项目，每种活动序列保留一个示例项目。
    with SOURCE.open(newline='') as source:
        for cid, group in groupby(csv.DictReader(source), key=lambda row: row['case:concept:name']):
            rows = list(group)
            category = rows[0]['case:Item Category']
            sequence = tuple(row['concept:name'] for row in rows)
            variants[category][sequence] += 1
            sample_ids.setdefault((category, sequence), cid)

    summaries, variant_rows, edge_rows = [], [], []
    checks = {}
    for category in CATEGORIES:
        sequences = variants[category]
        nodes, edges, starts, ends = graph_counts(sequences)
        ranked = sequences.most_common()
        cases = sum(sequences.values())
        events = sum(nodes.values())
        summaries.append(dict(category=category, cases=cases, events=events,
                              variants=len(ranked), top1_case_share=ranked[0][1] / cases))
        cumulative = 0
        for rank, (sequence, count) in enumerate(ranked, 1):
            cumulative += count
            encoded = json.dumps(sequence)
            variant_rows.append(dict(category=category, rank=rank,
                                     variant_id=hashlib.sha256(encoded.encode()).hexdigest()[:16],
                                     cases=count, case_share=count / cases,
                                     cumulative_case_share=cumulative / cases,
                                     example_case_id=sample_ids[category, sequence], sequence_json=encoded))
        for (first, second), count in edges.most_common():
            edge_rows.append(dict(category=category, from_activity=first, to_activity=second,
                                  occurrences=count))

        # EN: Check adjacency and endpoints against PM4Py before drawing the raw graph.
        # 中文：绘图前用 PM4Py 核对各相邻活动以及轨迹起点和终点的次数。
        checks[f'{category}:conservation'] = (sum(edges.values()) == events - cases
                                              and sum(starts.values()) == sum(ends.values()) == cases)
        activity_events = {a: Event({'concept:name': a}) for a in nodes}
        log = EventLog()
        for sequence, count in ranked:
            trace = Trace([activity_events[a] for a in sequence])
            for _ in range(count):
                log.append(trace)
        dfg, pm_starts, pm_ends = pm4py.discover_dfg(log)
        checks[f'{category}:pm4py_independent_counts'] = (dict(edges) == dfg and
                                                          dict(starts) == pm_starts and dict(ends) == pm_ends)
        plot_graph(category, nodes, edges, cases, figs)
    write_csv(out/'group_summary.csv', summaries)
    write_csv(out/'variant_summary.csv', variant_rows)
    write_csv(out/'dfg_edges.csv', edge_rows)
    checks['all_cases_retained'] = sum(r['cases'] for r in summaries) == 251734
    checks['all_events_retained'] = sum(r['events'] for r in summaries) == 1595923
    (ROOT/'_internal_qa/discovery_checks.json').write_text(json.dumps(checks,indent=2))
    (out/'run_metadata.json').write_text(json.dumps({'pm4py':pm4py.__version__,'python':sys.version,'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'ordering':'UTC ascending; original source order for ties','random_seed':None,'models':'observed directly-follows graph','baseline_case_filter':'none'},indent=2))
    assert all(checks.values()), checks
    print(json.dumps(summaries,indent=2))

if __name__ == '__main__':
    run()
