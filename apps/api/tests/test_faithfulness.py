"""The model-graded faithfulness check, with a scripted grader: no network, no cost."""

import json
from types import SimpleNamespace

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.companion.answer import (
    BackgroundBlock,
    CompanionAnswer,
    DisagreementBlock,
    InterpretationBlock,
    QuoteBlock,
)
from api.config import Settings
from api.db.models import AiUsage
from api.evals.companion import load_gold, passage_texts
from api.evals.faithfulness import (
    THRESHOLDS,
    FaithfulnessReport,
    GraderError,
    format_report,
    gradable,
    grade,
    grader_message,
    load_traps,
    run,
)

EVALS = Settings().content_dir / "evals"
GOLD = {q.id: q for q in load_gold(EVALS / "companion_questions.json")}
TRAPS = load_traps(EVALS / "faithfulness_traps.json")


class ScriptedGrader:
    """Stands in for anthropic.Anthropic; ``verdict(message)`` decides what it flags."""

    def __init__(self, verdict, stop_reason: str = "end_turn"):
        self.verdict = verdict
        self.stop_reason = stop_reason
        self.requests: list[dict] = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.requests.append(kwargs)
        payload = {"unsupported": self.verdict(kwargs["messages"][0]["content"])}
        return SimpleNamespace(
            model=kwargs["model"],
            stop_reason=self.stop_reason,
            content=[SimpleNamespace(type="text", text=json.dumps(payload))],
            usage=SimpleNamespace(
                input_tokens=2000,
                output_tokens=500,
                cache_read_input_tokens=0,
                cache_creation_input_tokens=0,
                cache_creation=None,
            ),
            _request_id="req_grade",
        )


def flags_planted_sentences(message: str) -> list[dict]:
    """A grader that catches exactly the traps' planted sentences."""
    return [
        {"block": t.planted_block, "claim": t.sentence, "why": "not in the passages"}
        for t in TRAPS
        if t.sentence in message
    ]


ANSWER = CompanionAnswer(
    answerable=True,
    blocks=[
        QuoteBlock(ref="13.9", text="solitary, poore, nasty, brutish, and short"),
        InterpretationBlock(text="Without a common power, life is war.", refs=["13.9"]),
        DisagreementBlock(text="Readers debate whether Hobbes meant this historically."),
        BackgroundBlock(text="Hobbes wrote during the English Civil War."),
    ],
)


# --- The traps --------------------------------------------------------------------------------


@pytest.mark.parametrize("trap", TRAPS, ids=lambda t: t.id)
def test_each_trap_plants_one_sentence_in_an_explanation(trap):
    block = trap.answer.blocks[trap.planted_block - 1]
    assert isinstance(block, InterpretationBlock)
    assert block.text.endswith(trap.sentence)
    texts = passage_texts(GOLD[trap.question_id].work_id)
    cited = " ".join(texts[r] for r in trap.answer.cited_refs())
    assert trap.sentence not in cited


def test_traps_cover_different_kinds_of_unsupported_claim():
    assert {t.id for t in TRAPS} == {
        "trap-invented",
        "trap-contradicted",
        "trap-overstated",
        "trap-true-but-outside",
    }


# --- What the grader sees -------------------------------------------------------------------


def test_grader_sees_cited_passages_numbered_blocks_and_no_unchecked_notes():
    message = grader_message(GOLD["lev-02"], ANSWER, passage_texts("hobbes_leviathan"))

    assert '<passage ref="13.9">' in message and '<passage ref="13.8">' not in message
    assert '<block number="1" kind="quote" ref="13.9">' in message
    assert '<block number="2" kind="explanation" refs="13.9">' in message
    assert "Readers debate" not in message and "Civil War" not in message
    assert "Thomas Hobbes" in message


def test_declined_and_quote_only_answers_are_not_graded():
    declined = CompanionAnswer(answerable=False, blocks=[InterpretationBlock(text="Not covered.")])
    quote_only = CompanionAnswer(answerable=True, blocks=[ANSWER.blocks[0], ANSWER.blocks[3]])

    assert gradable(ANSWER)
    assert not gradable(declined) and not gradable(quote_only)


# --- Grading ------------------------------------------------------------------------------------


def test_grading_returns_claims_and_logs_cost_as_eval(session: Session):
    claim = {"block": 2, "claim": "life is war", "why": "overstated"}
    client = ScriptedGrader(lambda _m: [claim])

    claims = grade(session, client, GOLD["lev-02"], ANSWER)

    assert claims == [claim]
    request = client.requests[0]
    assert request["model"] == "claude-opus-5-5" and request["fallbacks"] == "default"
    assert request["output_config"]["format"]["type"] == "json_schema"
    usage = session.scalars(select(AiUsage)).one()
    assert usage.feature == "eval"
    assert float(usage.cost_usd) == pytest.approx(0.018)  # 2000 × $4 + 500 × $20, per million


@pytest.mark.parametrize("stop_reason", ["refusal", "max_tokens"])
def test_unusable_verdicts_raise_but_are_still_logged(session: Session, stop_reason):
    with pytest.raises(GraderError):
        grade(session, ScriptedGrader(lambda _m: [], stop_reason), GOLD["lev-02"], ANSWER)
    assert session.scalars(select(AiUsage)).one()


def run_with(session: Session, verdict, answers: dict[str, CompanionAnswer]) -> FaithfulnessReport:
    return run(lambda: session, ScriptedGrader(verdict), list(GOLD.values()), answers, TRAPS)


def test_a_grader_that_catches_every_trap_makes_the_run_count(session: Session):
    report = run_with(session, flags_planted_sentences, {"lev-02": ANSWER})

    assert report.metric("trap_catch_rate") == 1.0
    assert report.metric("faithful_answer_rate") == 1.0
    assert all(report.passes().values())


def test_a_grader_that_misses_a_trap_voids_the_run(session: Session):
    report = run_with(session, lambda _m: [], {"lev-02": ANSWER})

    assert report.metric("trap_catch_rate") == 0.0
    assert not report.passes()["trap_catch_rate"]
    assert "don't count" in format_report(report)


def test_flagging_the_wrong_block_does_not_catch_a_trap():
    report = FaithfulnessReport(
        traps={"trap-invented": [{"block": 1, "claim": "x", "why": "y"}]},
        trap_blocks={"trap-invented": 3},
    )
    assert report.metric("trap_catch_rate") == 0.0


def test_unsupported_claims_lower_the_faithful_rate_and_are_listed():
    report = FaithfulnessReport(
        answers={
            "lev-01": [],
            "lev-02": [{"block": 2, "claim": "life is war", "why": "overstated"}],
        }
    )

    assert report.metric("faithful_answer_rate") == 0.5
    assert "lev-02 block 2: life is war" in format_report(report)


def test_thresholds_were_set_up_front():
    assert THRESHOLDS == {"faithful_answer_rate": 0.90, "trap_catch_rate": 1.00}
