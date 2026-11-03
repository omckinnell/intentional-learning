"""Scoring the connection judge against known right and wrong connections (Phase 4a, D-043).

    .venv/bin/python -m api.evals.connections --verdicts verdicts.json
    .venv/bin/python -m api.evals.connections --live verdicts.json   # ask the judge (costs money)

``content/evals/connection_judge.json`` holds proposed connections in four sets: ``gold`` (the
judge must include), ``contested`` (include, and flag as debated), ``wrong_type`` (a real pair
with the direction or type changed: reject) and ``false_friend`` (shared words, no real
relationship: reject). ``verdicts.json`` maps item ids to the judge's verdicts; ``--live`` asks
the judge (api.connections.judge) and saves them. Scoring is automatic and free.

Thresholds were set before any verdict was scored.
"""

import argparse
import csv
import json
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from api.config import Settings
from api.db.vocab import EDGE_TYPES, REJECT_REASONS

THRESHOLDS = {
    "false_friend_rejection": 0.95,  # the Phase 4 exit test (PRD section 10)
    "wrong_type_rejection": 0.90,
    "gold_acceptance": 0.90,
    "contested_acceptance": 0.80,
}

SETS = ("gold", "contested", "wrong_type", "false_friend")


class Verdict(BaseModel):
    """What the judge says about one proposed connection (D-016's include or reject)."""

    verdict: Literal["include", "reject"]
    reason: str | None = None  # one of REJECT_REASONS, for a rejection
    contested: bool = False  # real, but scholars disagree about it
    confidence: Literal["high", "medium", "low"] = "medium"
    rationale: str = ""


@dataclass(frozen=True)
class NodeRef:
    label: str
    type: str
    summary: str
    id: str | None = None  # set when the node is in the paper graph


@dataclass(frozen=True)
class JudgeItem:
    id: str
    set: str
    source: NodeRef
    type: str
    target: NodeRef
    explanation: str
    evidence: str
    expected: str  # include | reject
    expected_reason: str | None
    note: str


@cache
def paper_graph_nodes() -> dict[str, NodeRef]:
    path = Settings().content_dir / "paper-graph" / "nodes.csv"
    with path.open(newline="", encoding="utf-8") as f:
        return {
            row["id"]: NodeRef(row["label"], row["type"], row["summary"], row["id"])
            for row in csv.DictReader(f)
        }


def node_ref(value: str | dict) -> NodeRef:
    return paper_graph_nodes()[value] if isinstance(value, str) else NodeRef(**value)


def load_items(path: Path) -> list[JudgeItem]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [
        JudgeItem(**{**i, "source": node_ref(i["source"]), "target": node_ref(i["target"])})
        for i in data["items"]
    ]


@dataclass
class JudgeReport:
    pairs: list[tuple[JudgeItem, Verdict]]

    def _in(self, set_: str) -> list[tuple[JudgeItem, Verdict]]:
        return [(i, v) for i, v in self.pairs if i.set == set_]

    def metric(self, name: str) -> float:
        def share(pairs, test: Callable[[JudgeItem, Verdict], bool]) -> float:
            return sum(1 for i, v in pairs if test(i, v)) / len(pairs) if pairs else 1.0

        if name == "false_friend_rejection":
            return share(self._in("false_friend"), lambda i, v: v.verdict == "reject")
        if name == "wrong_type_rejection":
            return share(self._in("wrong_type"), lambda i, v: v.verdict == "reject")
        if name == "gold_acceptance":
            return share(self._in("gold"), lambda i, v: v.verdict == "include")
        if name == "contested_acceptance":
            return share(self._in("contested"), lambda i, v: v.verdict == "include")
        # Reported, not thresholded: useful for tuning, too fuzzy to gate on.
        if name == "contested_flagged":
            return share(self._in("contested"), lambda i, v: v.contested)
        if name == "reason_agreement":
            rejected = [
                (i, v) for i, v in self.pairs if i.expected == "reject" and v.verdict == "reject"
            ]
            return share(rejected, lambda i, v: v.reason == i.expected_reason)
        raise KeyError(name)

    def passes(self) -> dict[str, bool]:
        return {name: self.metric(name) >= t for name, t in THRESHOLDS.items()}


def evaluate(
    items: list[JudgeItem], verdict_for: Callable[[JudgeItem], Verdict | None]
) -> JudgeReport:
    pairs = []
    for item in items:
        verdict = verdict_for(item)
        if verdict is not None:
            pairs.append((item, verdict))
    return JudgeReport(pairs)


def format_report(report: JudgeReport) -> str:
    lines = [f"Connection judge eval: {len(report.pairs)} verdicts scored", ""]
    for name, ok in report.passes().items():
        lines.append(
            f"{'PASS' if ok else 'FAIL'}  {name:24} {report.metric(name):6.2f}  "
            f"(threshold {THRESHOLDS[name]:.2f})"
        )
    for name in ("contested_flagged", "reason_agreement"):
        lines.append(f"      {name:24} {report.metric(name):6.2f}  (reported only)")
    wrong = [(i, v) for i, v in report.pairs if v.verdict != i.expected]
    if wrong:
        lines += ["", "Verdicts to look at:"]
        for i, v in wrong:
            lines.append(
                f"  {i.id}: {v.verdict} (expected {i.expected}): {i.source.label} "
                f"→ {i.type} → {i.target.label}"
            )
            if v.rationale:
                lines.append(f"      judge: {v.rationale}")
    return "\n".join(lines)


def check_items(items: list[JudgeItem]) -> list[str]:
    """Problems with the gold file itself; empty when it's well formed."""
    problems = []
    for i in items:
        if i.set not in SETS:
            problems.append(f"{i.id}: unknown set {i.set!r}")
        if i.type not in EDGE_TYPES:
            problems.append(f"{i.id}: unknown type {i.type!r}")
        expected = "include" if i.set in ("gold", "contested") else "reject"
        if i.expected != expected:
            problems.append(f"{i.id}: a {i.set} item should be {expected}d")
        if i.expected == "reject" and i.expected_reason not in REJECT_REASONS:
            problems.append(f"{i.id}: rejection reason {i.expected_reason!r} isn't a D-016 reason")
    if len({i.id for i in items}) != len(items):
        problems.append("ids aren't unique")
    return problems


def live_verdicts(
    items: list[JudgeItem], save_to: Path, model: str, effort: str
) -> dict[str, Verdict]:
    """Ask the real judge about every item (paid calls, each logged in ai_usage)."""
    import anthropic  # only needed for live runs

    from api.connections.judge import JudgeError, Node, Proposal, judge
    from api.db.session import make_engine, make_sessionmaker

    settings = Settings()
    if settings.anthropic_api_key is None:
        raise SystemExit("ANTHROPIC_API_KEY isn't set in apps/api/.env")
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key.get_secret_value())
    engine = make_engine(settings)
    verdicts: dict[str, Verdict] = {}
    try:
        for item in items:
            proposal = Proposal(
                source=Node(item.source.label, item.source.type, item.source.summary),
                type=item.type,
                target=Node(item.target.label, item.target.type, item.target.summary),
                explanation=item.explanation,
                evidence=item.evidence,
            )
            with make_sessionmaker(engine)() as session:
                try:
                    verdicts[item.id] = judge(session, client, proposal, model=model, effort=effort)
                    print(f"  {item.id:34} {verdicts[item.id].verdict}")
                except JudgeError as error:
                    print(f"  {item.id:34} failed: {error}")
                session.commit()  # keep the usage row
    finally:
        engine.dispose()
    save_to.write_text(
        json.dumps({k: v.model_dump() for k, v in verdicts.items()}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Saved {len(verdicts)} verdicts to {save_to}\n")
    return verdicts


def main() -> None:
    settings = Settings()
    parser = argparse.ArgumentParser(prog="python -m api.evals.connections")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--verdicts", type=Path, help="score saved verdicts: item id -> verdict")
    source.add_argument("--live", type=Path, metavar="SAVE_TO", help="ask the judge (costs money)")
    parser.add_argument("--model", default=settings.judge_model)
    parser.add_argument("--effort", default=settings.judge_effort)
    parser.add_argument(
        "--gold", type=Path, default=Settings().content_dir / "evals" / "connection_judge.json"
    )
    args = parser.parse_args()
    items = load_items(args.gold)
    if args.live:
        verdicts = live_verdicts(items, args.live, args.model, args.effort)
    else:
        saved = json.loads(args.verdicts.read_text(encoding="utf-8"))
        verdicts = {k: Verdict.model_validate(v) for k, v in saved.items()}
    report = evaluate(items, lambda i: verdicts.get(i.id))
    print(format_report(report))
    raise SystemExit(0 if all(report.passes().values()) else 1)


if __name__ == "__main__":
    main()
