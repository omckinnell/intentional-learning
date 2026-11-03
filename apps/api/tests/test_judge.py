"""The connection judge, with a scripted model: no network, no cost."""

import json
from types import SimpleNamespace

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config import Settings
from api.connections.judge import (
    JUDGE_PROMPT,
    TYPE_MEANINGS,
    JudgeError,
    Node,
    Proposal,
    judge,
    judge_message,
)
from api.db.models import AiUsage
from api.db.vocab import EDGE_TYPES
from api.evals.connections import load_items


class ScriptedJudge:
    def __init__(self, payload: dict, stop_reason: str = "end_turn"):
        self.payload = payload
        self.stop_reason = stop_reason
        self.requests: list[dict] = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.requests.append(kwargs)
        return SimpleNamespace(
            model=kwargs["model"],
            stop_reason=self.stop_reason,
            content=[SimpleNamespace(type="text", text=json.dumps(self.payload))],
            usage=SimpleNamespace(
                input_tokens=1200,
                output_tokens=300,
                cache_read_input_tokens=0,
                cache_creation_input_tokens=0,
                cache_creation=None,
            ),
            _request_id="req_judge",
        )


PROPOSAL = Proposal(
    source=Node("Epictetus' Enchiridion", "Work", "A Stoic handbook."),
    type="applies_to",
    target=Node("Being stoic (everyday sense)", "Concept", "Enduring pain without complaint."),
    explanation="The Enchiridion teaches people to bottle up their emotions.",
    evidence="Enchiridion 5",
)

REJECT = {
    "rationale": "Shared word only.",
    "verdict": "reject",
    "reason": "keyword-only",
    "contested": False,
    "confidence": "high",
}


def run(session: Session, payload: dict, model: str = "claude-haiku-5-5", **kwargs):
    client = ScriptedJudge(payload, **kwargs)
    return judge(session, client, PROPOSAL, model=model, effort="medium"), client


def test_a_rejection_keeps_its_reason_and_is_logged(session: Session):
    verdict, client = run(session, REJECT)

    assert verdict.verdict == "reject" and verdict.reason == "keyword-only"
    request = client.requests[0]
    assert request["system"] == JUDGE_PROMPT and "fallbacks" not in request
    assert request["output_config"]["format"]["schema"]["required"][0] == "rationale"
    usage = session.scalars(select(AiUsage)).one()
    assert usage.feature == "connection_judge" and usage.request_id == "req_judge"


def test_an_include_has_no_reason_and_an_unknown_reason_becomes_other(session: Session):
    included, _ = run(session, {**REJECT, "verdict": "include", "reason": "none"})
    vague, _ = run(session, {**REJECT, "reason": "none"})

    assert included.verdict == "include" and included.reason is None
    assert vague.reason == "other"


@pytest.mark.parametrize("stop_reason", ["refusal", "max_tokens"])
def test_unusable_verdicts_raise_but_are_still_logged(session: Session, stop_reason):
    with pytest.raises(JudgeError):
        run(session, REJECT, stop_reason=stop_reason)
    assert session.scalars(select(AiUsage)).one()


def test_the_judge_sees_the_connection_but_never_the_answer():
    items = load_items(Settings().content_dir / "evals" / "connection_judge.json")
    item = next(i for i in items if i.id == "ff-stoic")
    message = judge_message(
        Proposal(
            Node(item.source.label, item.source.type, item.source.summary),
            item.type,
            Node(item.target.label, item.target.type, item.target.summary),
            item.explanation,
            item.evidence,
        )
    )
    assert "Being stoic (everyday sense)" in message and "<type>applies_to</type>" in message
    for leak in ("false_friend", item.note, "expected"):
        assert leak not in message


def test_every_connection_type_is_defined_for_the_judge():
    assert set(TYPE_MEANINGS) == set(EDGE_TYPES)
    assert all(f'"{t}"' in JUDGE_PROMPT for t in EDGE_TYPES)
