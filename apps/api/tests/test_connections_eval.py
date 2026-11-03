"""The connection judge's eval harness (Phase 4a): the gold file and the scoring."""

import csv

import pytest

from api.config import Settings
from api.evals.connections import (
    THRESHOLDS,
    Verdict,
    check_items,
    evaluate,
    format_report,
    load_items,
)

ITEMS = load_items(Settings().content_dir / "evals" / "connection_judge.json")
PG = Settings().content_dir / "paper-graph"


def paper_graph_edges() -> dict[tuple[str, str, str], str]:
    with (PG / "edges.csv").open(newline="", encoding="utf-8") as f:
        return {(r["source"], r["type"], r["target"]): r["verdict"] for r in csv.DictReader(f)}


def perfect(item) -> Verdict:
    if item.expected == "include":
        return Verdict(verdict="include", contested=item.set == "contested")
    return Verdict(verdict="reject", reason=item.expected_reason)


# --- The gold file --------------------------------------------------------------------------


def test_gold_file_is_well_formed():
    assert check_items(ITEMS) == []
    counts = {
        s: sum(1 for i in ITEMS if i.set == s)
        for s in ("gold", "contested", "wrong_type", "false_friend")
    }
    assert counts == {"gold": 20, "contested": 5, "wrong_type": 6, "false_friend": 13}


@pytest.mark.parametrize("item", [i for i in ITEMS if i.expected == "include"], ids=lambda i: i.id)
def test_included_items_are_reviewed_paper_graph_connections(item):
    key = (item.source.id, item.type, item.target.id)
    assert paper_graph_edges().get(key) == "include", key


@pytest.mark.parametrize("item", [i for i in ITEMS if i.set == "wrong_type"], ids=lambda i: i.id)
def test_wrong_type_items_are_not_in_the_graph_as_written(item):
    # A real pair with its direction or type changed, so it must not match an included edge.
    assert paper_graph_edges().get((item.source.id, item.type, item.target.id)) != "include"


def test_false_friends_include_the_founders_own_rejections():
    rejected = {(s, t, g) for (s, t, g), v in paper_graph_edges().items() if v == "reject"}
    in_set = {(i.source.id, i.type, i.target.id) for i in ITEMS if i.set == "false_friend"}
    assert rejected <= in_set


# --- Scoring ------------------------------------------------------------------------------


def test_a_perfect_judge_passes_every_threshold():
    report = evaluate(ITEMS, perfect)
    assert all(report.passes().values()), format_report(report)
    assert report.metric("contested_flagged") == 1.0 and report.metric("reason_agreement") == 1.0


def test_a_judge_that_includes_everything_fails_on_false_friends():
    report = evaluate(ITEMS, lambda i: Verdict(verdict="include"))
    assert report.metric("false_friend_rejection") == 0.0
    assert (
        not report.passes()["false_friend_rejection"]
        and not report.passes()["wrong_type_rejection"]
    )


def test_a_judge_that_rejects_everything_fails_on_gold():
    report = evaluate(ITEMS, lambda i: Verdict(verdict="reject", reason="other"))
    assert report.metric("gold_acceptance") == 0.0 and not report.passes()["gold_acceptance"]


def test_wrong_verdicts_are_listed_with_the_judges_reasoning():
    item = next(i for i in ITEMS if i.id == "ff-stoic")
    report = evaluate([item], lambda i: Verdict(verdict="include", rationale="Same word."))
    text = format_report(report)
    assert "ff-stoic: include (expected reject)" in text and "judge: Same word." in text


def test_thresholds_were_set_up_front():
    assert THRESHOLDS == {
        "false_friend_rejection": 0.95,
        "wrong_type_rejection": 0.90,
        "gold_acceptance": 0.90,
        "contested_acceptance": 0.80,
    }
