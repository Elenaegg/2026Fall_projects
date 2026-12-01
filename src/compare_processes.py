"""Build a two-log process overview and case coverage from weighted activity variants."""
import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/reference"
BPI = "BPI 2019"
FLUX = "Fluxicon"
# EN: Each stage counts an item once if any listed event occurs, regardless of repetitions.
# 中文：一个 Case 只要出现列出的任一活动就计入该环节一次。
STAGES = {
    "Requisition creation": (["Create Purchase Requisition Item"], ["Create Purchase Requisition"]),
    "Quotation and selection": ([], ["Create Request for Quotation", "Analyze Request for Quotation",
        "Amend Request for Quotation", "Send Request for Quotation to Supplier", "Create Quotation comparison Map",
        "Analyze Quotation Comparison Map", "Choose best option", "Settle Conditions With Supplier"]),
    "Purchase order creation": (["Create Purchase Order Item"], ["Create Purchase Order"]),
    "Goods or services": (["Record Goods Receipt"], ["Deliver Goods Services"]),
    "Invoice issued or sent": (["Vendor creates invoice"], ["Send Invoice"]),
    "Internal invoice receipt": (["Record Invoice Receipt"], []),
    "Settlement milestone": (["Clear Invoice"], ["Pay Invoice"]),
    "Goods receipt cancellation": (["Cancel Goods Receipt"], []),
    "Supplier dispute": ([], ["Settle Dispute With Supplier"]),
}


def read_variants(dataset: str) -> Counter:
    """Load a dataset's complete sequences and their case frequencies.
    
    Args:
        dataset: BPI or FLUX, as defined by this module.
    Returns:
        A counter mapping activity tuples to their total case frequencies.
    Notes:
        Reads the existing variant table; matching BPI sequences from
        different purchasing categories are combined for this overview.
    """
    path = ROOT / "results/discovery/variant_summary.csv" if dataset == BPI else OUT / "variant_summary.csv"
    counts = Counter()
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            counts[tuple(json.loads(row["sequence_json"]))] += int(row["cases"])
    return counts


def draw() -> None:
    """Save the side-by-side purchasing overview.
    
    Returns:
        None. Writes bpi_fluxicon_overview.png under visualizations/process_models.
    Notes:
        Labels are authored summaries of leading observed traces.
        Optional events are listed separately from the displayed route.
    """
    # EN: Show the order of selected milestones on the leading traces; footnotes describe other observed paths.
    # 中文：展示最常见轨迹的里程碑顺序，下面单列其他项目中可出现的活动。
    panels = [
        ("BPI 2019", "Leading trace in both three-way categories", "#145979",
         ["Create purchase order item", "Vendor creates invoice", "Record goods receipt",
          "Record invoice receipt", "Clear invoice"],
         "Other observed activities\nCreate purchase requisition item\nChange price or quantity\nCancel goods receipt"),
        ("Fluxicon", "Leading full trace, grouped into milestones", "#28644f",
         ["Create and analyze requisition", "Request and compare quotations", "Choose supplier and settle terms",
          "Create and confirm purchase order", "Deliver goods or services", "Release order and approve it for payment",
          "Send and release invoice", "Authorize payment and pay invoice"],
         "Optional activity\nSettle dispute with supplier, observed\naround order release or before authorization"),
    ]
    figure, axes = plt.subplots(1, 2, figsize=(11, 8))
    for axis, (title, subtitle, color, stages, extra) in zip(axes, panels):
        axis.set(xlim=(0, 1), ylim=(0, 1))
        axis.axis("off")
        axis.text(.02, .98, title, fontsize=21, color=color, weight="bold", va="top")
        axis.text(.02, .91, subtitle, fontsize=10, va="top")
        for i, label in enumerate(stages):
            y = .81 - i * .076
            axis.text(.08, y, label, fontsize=12, va="center", color="#182d36",
                      bbox=dict(boxstyle="round,pad=.35", fc="#f0f5f5", ec="none"))
            if i + 1 < len(stages):
                axis.annotate("", xy=(.04, y-.065), xytext=(.04, y-.01),
                              arrowprops=dict(arrowstyle="->", color=color))
        axis.text(.02, .17, extra, fontsize=11, va="top", linespacing=1.5, color=color)
    figure.tight_layout()
    figure.savefig(ROOT / "visualizations/process_models/bpi_fluxicon_overview.png", dpi=170,
                   bbox_inches="tight", facecolor="white")
    plt.close(figure)


def main() -> None:
    """Calculate mapped activity coverage and draw the two-log overview.
    
    Returns:
        None. Writes stage_coverage.csv and the overview image.
    Raises:
        ValueError: If a mapped activity is absent from its source vocabulary.
    Notes:
        Each case counts once per mapped stage. Each dataset uses its own
        denominator, and an unmapped stage is left blank.
    """
    rows = []
    for i, dataset in enumerate((BPI, FLUX)):
        variants = read_variants(dataset)
        total = sum(variants.values())
        assert total == (251734, 608)[i]
        vocab = {activity for trace in variants for activity in trace}
        for stage, mapping in STAGES.items():
            activities = set(mapping[i])
            if not activities <= vocab:
                raise ValueError(f"Unknown source activity for {dataset}: {activities - vocab}")
            covered = sum(n for trace, n in variants.items() if not activities.isdisjoint(trace))
            rows.append(dict(dataset=dataset, stage=stage, source_activities=" | ".join(mapping[i]),
                             all_cases=total, cases_with_event=covered if activities else None,
                             fraction=covered/total if activities else None))
    with (OUT / "stage_coverage.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    draw()


if __name__ == "__main__":
    main()
