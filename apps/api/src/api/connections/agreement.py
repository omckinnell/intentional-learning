"""How often the judge agrees with human reviewers: the basis for automation (D-016, D-047).

    .venv/bin/python -m api.connections.agreement

Counts AI-proposed connections that a person has included or rejected and the judge had a
verdict on. Verdicts made by Claude on the founder's behalf don't count as human labels
(D-022). Review is blind (D-046), so these are honest comparisons.

Automation (auto-publishing the judge's high-confidence includes) needs both:
- enough decisions to trust the number, and
- the judge's high-confidence includes almost never rejected by the founder.
"""

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from api.db.models import Edge

AUTOMATION_MIN_DECISIONS = 100
AUTOMATION_MIN_PRECISION = 0.95  # D-016's ≥95%, applied to what would be auto-published


@dataclass(frozen=True)
class Agreement:
    both_include: int
    both_reject: int
    judge_include_human_reject: int  # what automation would wrongly publish
    judge_reject_human_include: int  # good connections the judge would hold back
    confident_includes: int  # judge included with high confidence
    confident_includes_rejected: int

    @property
    def decisions(self) -> int:
        return (
            self.both_include
            + self.both_reject
            + self.judge_include_human_reject
            + self.judge_reject_human_include
        )

    @property
    def rate(self) -> float | None:
        if not self.decisions:
            return None
        return (self.both_include + self.both_reject) / self.decisions

    @property
    def confident_precision(self) -> float | None:
        """Of the judge's high-confidence includes, the share the reviewer also included."""
        if not self.confident_includes:
            return None
        return 1 - self.confident_includes_rejected / self.confident_includes

    @property
    def automation_ready(self) -> bool:
        return (
            self.decisions >= AUTOMATION_MIN_DECISIONS
            and self.confident_precision is not None
            and self.confident_precision >= AUTOMATION_MIN_PRECISION
        )


def is_human(reviewed_by: str | None) -> bool:
    """Claude's delegated checks (D-022) and the judge deciding alone (D-048) aren't people."""
    lowered = (reviewed_by or "").lower()
    return bool(lowered) and "claude" not in lowered and not lowered.startswith("judge")


def measure(session: Session) -> Agreement:
    rows = session.execute(
        select(Edge.verdict, Edge.judge_verdict, Edge.confidence, Edge.reviewed_by).where(
            Edge.provenance == "ai",
            Edge.verdict.in_(("include", "reject")),
            Edge.judge_verdict.is_not(None),
        )
    ).all()
    counts = {"ii": 0, "rr": 0, "ir": 0, "ri": 0, "ci": 0, "cir": 0}
    for human, judge, confidence, reviewed_by in rows:
        if not is_human(reviewed_by):
            continue
        counts[judge[0] + human[0]] += 1
        if judge == "include" and confidence == "high":
            counts["ci"] += 1
            counts["cir"] += human == "reject"
    return Agreement(
        counts["ii"], counts["rr"], counts["ir"], counts["ri"], counts["ci"], counts["cir"]
    )


def format_agreement(a: Agreement) -> str:
    if not a.decisions:
        return "No human review decisions on judged connections yet."
    lines = [
        f"Judge-founder agreement: {a.rate:.0%} of {a.decisions} decisions",
        f"  both included {a.both_include} · both rejected {a.both_reject}",
        f"  judge included, you rejected {a.judge_include_human_reject}"
        " (what automation would wrongly publish)",
        f"  judge rejected, you included {a.judge_reject_human_include}",
    ]
    if a.confident_precision is not None:
        lines.append(
            f"  high-confidence includes you kept: {a.confident_precision:.0%}"
            f" of {a.confident_includes} (automation needs {AUTOMATION_MIN_PRECISION:.0%})"
        )
    lines.append(
        "  automation: ready"
        if a.automation_ready
        else f"  automation: not yet (needs {AUTOMATION_MIN_DECISIONS}+ decisions"
        f" and {AUTOMATION_MIN_PRECISION:.0%} on high-confidence includes)"
    )
    return "\n".join(lines)


def main() -> None:
    from api.config import Settings
    from api.db.session import make_engine, make_sessionmaker

    engine = make_engine(Settings())
    try:
        with make_sessionmaker(engine)() as session:
            print(format_agreement(measure(session)))
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
