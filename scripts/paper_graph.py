"""Validate the Phase 1 paper graph and render its review sheet.

Usage:
    python3 scripts/paper_graph.py check    # validate nodes.csv and edges.csv
    python3 scripts/paper_graph.py render   # validate, then write REVIEW.md

Standard library only. The CSV files are the source of truth; REVIEW.md is
generated from them and should not be edited by hand.
"""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

GRAPH_DIR = Path(__file__).resolve().parent.parent / "content" / "paper-graph"
NODES_CSV = GRAPH_DIR / "nodes.csv"
EDGES_CSV = GRAPH_DIR / "edges.csv"
REVIEW_MD = GRAPH_DIR / "REVIEW.md"

STARTING_POINTS = {
    "philosophy": "Philosophy & the Good Life",
    "politics": "Politics & Power",
    "war": "War & Conflict",
    "money": "Money & Markets",
    "revolutions": "Revolutions & Industry",
}
NODE_TYPES = {
    "Concept", "Person", "Work", "Passage", "Event", "Era",
    "School", "Institution", "Debate", "StandingQuestion",
}
EDGE_TYPES = {
    "influenced": "influenced",
    "responds_to": "responds to",
    "critiques": "critiques",
    "extends": "extends",
    "shares_premise_with": "shares a premise with",
    "contrasts_with": "contrasts with",
    "contributed_to": "contributed to",
    "applies_to": "applies to",
    "instance_of": "is an instance of",
    "authored": "authored",
    "part_of": "is part of",
}
CONFIDENCE = {"high", "medium", "low"}
VERDICTS = {"", "include", "reject", "skip"}
REJECT_REASONS = {"", "keyword-only", "wrong type", "factually wrong", "too obvious", "other"}


def load(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def active(edges: list[dict[str, str]]) -> list[dict[str, str]]:
    """Connections still in the graph. Rejected ones stay in the CSV as a record."""
    return [e for e in edges if e["verdict"].lower() != "reject"]


def validate(nodes: list[dict[str, str]], edges: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Errors make the graph unusable; warnings are worth a look."""
    errors: list[str] = []
    warnings: list[str] = []
    live = active(edges)

    node_ids = Counter(n["id"] for n in nodes)
    errors += [f"duplicate node id: {i}" for i, c in node_ids.items() if c > 1]
    for n in nodes:
        if n["type"] not in NODE_TYPES:
            errors.append(f"{n['id']}: unknown node type {n['type']!r}")
        if n["starting_point"] not in STARTING_POINTS:
            errors.append(f"{n['id']}: unknown starting point {n['starting_point']!r}")
        if n["type"] == "Work" and not n["text_source"]:
            warnings.append(f"{n['id']}: Work with no text_source")

    edge_ids = Counter(e["id"] for e in edges)
    errors += [f"duplicate edge id: {i}" for i, c in edge_ids.items() if c > 1]
    triples = Counter((e["source"], e["type"], e["target"]) for e in live)
    errors += [f"duplicate connection: {s} {t} {d}" for (s, t, d), c in triples.items() if c > 1]

    for e in edges:
        eid = e["id"]
        for end in ("source", "target"):
            if e[end] not in node_ids:
                errors.append(f"{eid}: unknown {end} node {e[end]!r}")
        if e["source"] == e["target"]:
            errors.append(f"{eid}: connects a node to itself")
        if e["type"] not in EDGE_TYPES:
            errors.append(f"{eid}: unknown edge type {e['type']!r}")
        if not e["explanation"]:
            errors.append(f"{eid}: missing explanation")
        if not e["evidence"]:
            errors.append(f"{eid}: missing evidence")
        if e["debated"] not in {"yes", "no"}:
            errors.append(f"{eid}: debated must be yes or no")
        elif e["debated"] == "yes" and not e["debate_note"]:
            errors.append(f"{eid}: debated connection needs a debate_note")
        if e["confidence"] not in CONFIDENCE:
            errors.append(f"{eid}: confidence must be one of {sorted(CONFIDENCE)}")
        if e["verdict"].lower() not in VERDICTS:
            errors.append(f"{eid}: verdict must be include, reject, skip or blank")
        if e["reject_reason"].lower() not in REJECT_REASONS:
            errors.append(f"{eid}: unknown reject_reason {e['reject_reason']!r}")
        if e["reject_reason"] and e["verdict"].lower() != "reject":
            warnings.append(f"{eid}: reject_reason set but verdict is not reject")
        if e["verdict"] and not e["reviewed_by"]:
            warnings.append(f"{eid}: verdict recorded without reviewed_by")

    # Exploration, not paths: an idea with one connection is a dead end.
    degree = degrees(live)
    for n in nodes:
        if degree[n["id"]] == 0:
            warnings.append(f"{n['id']}: not connected to anything")
        elif degree[n["id"]] == 1:
            warnings.append(f"{n['id']}: dead end (only one connection)")

    sp = {n["id"]: n["starting_point"] for n in nodes}
    covered = {frozenset((sp.get(e["source"]), sp.get(e["target"]))) for e in live}
    for a, b in combinations(STARTING_POINTS, 2):
        if frozenset((a, b)) not in covered:
            errors.append(f"no bridge between {STARTING_POINTS[a]} and {STARTING_POINTS[b]}")

    return errors, warnings


def degrees(edges: list[dict[str, str]]) -> Counter:
    degree: Counter = Counter()
    for e in edges:
        degree[e["source"]] += 1
        degree[e["target"]] += 1
    return degree


def render(nodes: list[dict[str, str]], edges: list[dict[str, str]]) -> str:
    by_id = {n["id"]: n for n in nodes}
    order = list(STARTING_POINTS)

    def sp(node_id: str) -> str:
        return by_id[node_id]["starting_point"]

    def pair_key(e: dict[str, str]) -> tuple[int, int]:
        a, b = sorted((order.index(sp(e["source"])), order.index(sp(e["target"]))))
        return a, b

    live = active(edges)
    rejected = [e for e in edges if e not in live]
    bridges: dict[tuple[int, int], list[dict[str, str]]] = defaultdict(list)
    within: dict[int, list[dict[str, str]]] = defaultdict(list)
    for e in live:
        a, b = pair_key(e)
        (within[a] if a == b else bridges[(a, b)]).append(e)

    verdicts = Counter(e["verdict"].lower() or "pending" for e in edges)
    degree = degrees(live)
    branching = sum(1 for n in nodes if degree[n["id"]] >= 3)
    dead_ends = [by_id[i]["label"] for i in by_id if degree[i] == 1]
    lines = [
        "# Paper Graph — Review Sheet",
        "",
        "_Generated by `scripts/paper_graph.py render` from `nodes.csv` and `edges.csv`. Don't edit by hand._",
        "",
        f"**{len(nodes)} nodes · {len(live)} connections · "
        f"{sum(len(v) for v in bridges.values())} bridges between starting points · "
        f"{sum(1 for e in live if e['open_question'])} open questions**",
        "",
        f"Verdicts: {verdicts['include']} included · {verdicts['reject']} rejected · "
        f"{verdicts['skip']} skipped · {verdicts['pending']} pending",
        "",
        f"Branching: {branching} of {len(nodes)} ideas offer three or more ways onward. "
        + (f"Dead ends: {', '.join(dead_ends)}." if dead_ends else "No dead ends."),
        "",
        "## Bridges per pair of starting points",
        "",
        "| | " + " | ".join(STARTING_POINTS[k] for k in order) + " |",
        "|---" * (len(order) + 1) + "|",
    ]
    for i, row in enumerate(order):
        cells = []
        for j in range(len(order)):
            if j == i:
                cells.append(f"_{len(within[i])} within_")
            else:
                cells.append(str(len(bridges[tuple(sorted((i, j)))])))
        lines.append(f"| **{STARTING_POINTS[row]}** | " + " | ".join(cells) + " |")
    lines.append("")

    def entry(e: dict[str, str]) -> list[str]:
        src, dst = by_id[e["source"]], by_id[e["target"]]
        verdict = e["verdict"].lower()
        status = {
            "include": "✅ Included",
            "reject": f"❌ Rejected{' (' + e['reject_reason'] + ')' if e['reject_reason'] else ''}",
            "skip": "⏭ Skipped",
        }.get(verdict, "⬜ Pending")
        out = [
            f"#### {e['id']} · {src['label']} → _{EDGE_TYPES[e['type']]}_ → {dst['label']}",
            "",
            e["explanation"],
            "",
            f"- **Evidence:** {e['evidence']}",
            f"- **Confidence:** {e['confidence']}",
        ]
        if e["debated"] == "yes":
            out.append(f"- **Debated:** {e['debate_note']}")
        elif e["debate_note"]:
            out.append(f"- **Note:** {e['debate_note']}")
        if e["open_question"]:
            out.append(f"- **Open question:** _{e['open_question']}_")
        reviewer = f" — {e['reviewed_by']}" if e["reviewed_by"] else ""
        out.append(f"- **Verdict:** {status}{reviewer}")
        if e["review_note"]:
            out.append(f"- **Review note:** {e['review_note']}")
        out.append("")
        return out

    lines += ["## Bridges between starting points", ""]
    for (a, b), group in sorted(bridges.items()):
        lines += [f"### {STARTING_POINTS[order[a]]} ↔ {STARTING_POINTS[order[b]]}", ""]
        for e in group:
            lines += entry(e)

    lines += ["## Within a starting point", ""]
    for i in sorted(within):
        lines += [f"### {STARTING_POINTS[order[i]]}", ""]
        for e in within[i]:
            lines += entry(e)

    if rejected:
        lines += ["## Rejected (kept as a record)", ""]
        for e in rejected:
            lines += entry(e)

    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else "check"
    if command not in {"check", "render"}:
        print(__doc__)
        return 2

    nodes, edges = load(NODES_CSV), load(EDGES_CSV)
    errors, warnings = validate(nodes, edges)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    if errors:
        return 1
    print(f"ok: {len(nodes)} nodes, {len(active(edges))} active connections, all starting-point pairs bridged")

    if command == "render":
        REVIEW_MD.write_text(render(nodes, edges), encoding="utf-8")
        print(f"wrote {REVIEW_MD.relative_to(GRAPH_DIR.parent.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
