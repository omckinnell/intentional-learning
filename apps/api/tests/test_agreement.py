"""Judge-founder agreement (D-016, D-047)."""

import pytest
from sqlalchemy.orm import Session

from api.config import Settings
from api.connections.agreement import Agreement, format_agreement, is_human, measure
from api.db.models import Edge
from api.seed.paper_graph import seed_paper_graph


@pytest.fixture
def graph(session: Session) -> Session:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    return session


def decided(session: Session, n: int, judge: str, human: str, *, by="founder", confidence="high"):
    session.add(
        Edge(
            id=f"AI-{n}",
            source_id="hobbes_leviathan",
            target_id="stoicism" if n % 2 else "aristotle_ethics",
            type=[
                "critiques",
                "contrasts_with",
                "responds_to",
                "extends",
                "applies_to",
                "influenced",
            ][n % 6],
            explanation="x",
            evidence="y",
            confidence=confidence,
            provenance="ai",
            status="published" if human == "include" else "rejected",
            verdict=human,
            reviewed_by=by,
            judge_verdict=judge,
        )
    )
    session.flush()


def test_agreement_counts_each_kind_of_decision(graph: Session):
    decided(graph, 1, "include", "include")
    decided(graph, 2, "include", "reject")  # automation would have published this wrongly
    decided(graph, 3, "reject", "reject", confidence="low")
    decided(graph, 4, "reject", "include", confidence="low")

    a = measure(graph)

    assert (a.both_include, a.both_reject) == (1, 1)
    assert (a.judge_include_human_reject, a.judge_reject_human_include) == (1, 1)
    assert a.rate == 0.5 and a.confident_precision == 0.5 and not a.automation_ready


def test_claudes_delegated_verdicts_are_not_human_labels(graph: Session):
    decided(graph, 1, "include", "include", by="claude (fact-check, delegated by founder)")
    assert measure(graph).decisions == 0
    assert is_human("founder") and not is_human(None)
    assert not is_human("judge (claude-haiku-5-5)")


def test_automation_needs_enough_decisions_and_precision():
    nearly = Agreement(
        both_include=99,
        both_reject=0,
        judge_include_human_reject=0,
        judge_reject_human_include=0,
        confident_includes=99,
        confident_includes_rejected=0,
    )
    enough = Agreement(
        both_include=97,
        both_reject=0,
        judge_include_human_reject=3,
        judge_reject_human_include=0,
        confident_includes=100,
        confident_includes_rejected=3,
    )
    sloppy = Agreement(
        both_include=90,
        both_reject=0,
        judge_include_human_reject=10,
        judge_reject_human_include=0,
        confident_includes=100,
        confident_includes_rejected=10,
    )

    assert not nearly.automation_ready  # too few decisions
    assert enough.automation_ready
    assert not sloppy.automation_ready
    assert "not yet" in format_agreement(sloppy) and "ready" in format_agreement(enough)
