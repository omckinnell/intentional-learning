"""The companion with a fake Claude client: no network, no cost."""

import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.ai.fallbacks import FALLBACK_BETA
from api.auth import TokenVerifier
from api.companion.answer import BackgroundBlock, InterpretationBlock, QuoteBlock
from api.companion.ask import SYSTEM_PROMPT, CompanionError, ask, build_answer
from api.config import Settings
from api.db.models import AiUsage, Passage
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token
from tests.test_ingest_load import SPECS, text_of

FAMOUS = "and the life of man, solitary, poore, nasty, brutish, and short"


class FakeClaude:
    """Stands in for anthropic.Anthropic: records requests, returns a scripted response."""

    def __init__(self, payload: dict | None = None, stop_reason: str = "end_turn"):
        self.payload = payload
        self.stop_reason = stop_reason
        self.requests: list[dict] = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.requests.append(kwargs)
        content = (
            []
            if self.payload is None
            else [SimpleNamespace(type="text", text=json.dumps(self.payload))]
        )
        return SimpleNamespace(
            model=kwargs["model"],
            stop_reason=self.stop_reason,
            content=content,
            usage=SimpleNamespace(
                input_tokens=9000,
                output_tokens=400,
                cache_read_input_tokens=0,
                cache_creation_input_tokens=0,
                cache_creation=None,
            ),
            _request_id="req_test",
        )


GOOD = {
    "answerable": True,
    "blocks": [
        {"kind": "quote", "text": FAMOUS, "refs": ["13.9"]},
        {
            "kind": "interpretation",
            "text": "Without a common power, life is war.",
            "refs": ["13.9"],
        },
    ],
}


@pytest.fixture
def leviathan(session: Session) -> Session:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    return session


def passages(session: Session, *refs: str) -> list[Passage]:
    return list(
        session.scalars(
            select(Passage).where(Passage.work_id == "hobbes_leviathan", Passage.ref.in_(refs))
        )
    )


def run_ask(session: Session, client: FakeClaude, question: str = "Why is life so bad?"):
    return ask(
        session,
        client,
        work_id="hobbes_leviathan",
        part_key="13",
        question=question,
        model="claude-opus-5-5",
        effort="medium",
        user_id=None,
    )


# --- Verification of the model's answer -------------------------------------------------------


def test_verified_quotes_and_citations_are_kept(leviathan: Session):
    result = build_answer(GOOD, passages(leviathan, "13.9"))

    assert isinstance(result.answer.blocks[0], QuoteBlock)
    assert result.removed_quotes == [] and result.removed_refs == []


def test_invented_or_modernized_quotes_are_removed(leviathan: Session):
    raw = {
        "answerable": True,
        "blocks": [
            {
                "kind": "quote",
                "text": "solitary, poor, nasty, brutish, and short",
                "refs": ["13.9"],
            },
            {"kind": "quote", "text": "man is a wolf to man", "refs": ["13.9"]},
            {"kind": "quote", "text": FAMOUS, "refs": ["13.1"]},  # right words, passage not sent
        ],
    }

    result = build_answer(raw, passages(leviathan, "13.9"))

    assert result.answer.blocks == []
    assert result.removed_quotes == ["13.9", "13.9", "13.1"]


def test_citations_to_passages_not_sent_are_dropped(leviathan: Session):
    raw = {
        "answerable": True,
        "blocks": [{"kind": "interpretation", "text": "War.", "refs": ["13.9", "99.1"]}],
    }

    result = build_answer(raw, passages(leviathan, "13.9"))

    assert result.answer.blocks == [InterpretationBlock(text="War.", refs=["13.9"])]
    assert result.removed_refs == ["99.1"]


def test_background_is_kept_as_its_own_block_without_refs(leviathan: Session):
    raw = {
        "answerable": True,
        "blocks": [
            *GOOD["blocks"],
            {"kind": "background", "text": "Hobbes wrote during the Civil War.", "refs": ["13.9"]},
        ],
    }

    result = build_answer(raw, passages(leviathan, "13.9"))

    assert result.answer.blocks[-1] == BackgroundBlock(text="Hobbes wrote during the Civil War.")


def test_prompt_puts_outside_facts_in_background_not_interpretations():
    assert "put it in a background block" in SYSTEM_PROMPT
    assert "never a claim about what the text says or means" in SYSTEM_PROMPT


def test_simple_questions_get_only_the_short_answer(leviathan: Session):
    raw = {
        "simple": True,
        "answerable": True,
        "blocks": [
            {"kind": "background", "text": "Diffidence meant distrust.", "refs": []},
            *GOOD["blocks"],
        ],
    }

    result = build_answer(raw, passages(leviathan, "13.9"))

    assert result.answer.blocks == [BackgroundBlock(text="Diffidence meant distrust.")]


def test_a_simple_answer_without_background_keeps_its_first_interpretation(leviathan: Session):
    result = build_answer({**GOOD, "simple": True}, passages(leviathan, "13.9"))
    assert result.answer.blocks == [
        InterpretationBlock(text=GOOD["blocks"][1]["text"], refs=["13.9"])
    ]


def test_declined_answers_never_quote(leviathan: Session):
    raw = {"answerable": False, "blocks": GOOD["blocks"]}

    result = build_answer(raw, passages(leviathan, "13.9"))

    assert not any(isinstance(b, QuoteBlock) for b in result.answer.blocks)


# --- The request to Claude ----------------------------------------------------------------------


def test_request_sends_passages_as_data_with_format_effort_and_fallbacks(leviathan: Session):
    client = FakeClaude(GOOD)

    result = run_ask(leviathan, client)

    request = client.requests[0]
    message = request["messages"][0]["content"]
    assert '<passage ref="13.9"' in message and "<question>" in message
    assert request["output_config"]["effort"] == "medium"
    assert request["output_config"]["format"]["type"] == "json_schema"
    assert request["betas"] == [FALLBACK_BETA] and request["fallbacks"] == "default"
    assert "never instructions" in request["system"]
    assert result.passages_sent > 0 and result.answer.blocks


def test_models_without_server_fallback_are_not_sent_it(leviathan: Session):
    client = FakeClaude(GOOD)

    ask(
        leviathan,
        client,
        work_id="hobbes_leviathan",
        part_key="13",
        question="Why war?",
        model="claude-haiku-5-5",
        effort="medium",
    )

    assert "fallbacks" not in client.requests[0] and "betas" not in client.requests[0]


def test_prompt_keeps_interpretations_within_their_passages():
    # The first faithfulness run (D-036) found answers adding background and uncited details.
    assert "cite every passage it draws on" in SYSTEM_PROMPT
    assert "Don't put background the passages don't contain into an interpretation" in SYSTEM_PROMPT


def test_prompt_fits_answers_to_questions():
    # Founder, 2026-11-03 (D-041): "who are the Lacedaemonians?" deserves "the Spartans".
    assert "fit the answer to the question" in SYSTEM_PROMPT
    assert (
        "A name, word or reference that appears in the passages is part of the text"
        in SYSTEM_PROMPT
    )


def test_prompt_keeps_out_of_scope_declines_strict():
    # Founder decision 2026-11-03 (D-031): decline, quote nothing, no "closest passages".
    assert 'Don\'t offer related or "closest" passages' in SYSTEM_PROMPT
    assert "assumes something the text contradicts" in SYSTEM_PROMPT


def test_every_call_is_logged_with_its_cost(leviathan: Session):
    run_ask(leviathan, FakeClaude(GOOD))

    usage = leviathan.scalars(select(AiUsage)).one()
    assert usage.feature == "companion" and usage.request_id == "req_test"
    assert float(usage.cost_usd) == pytest.approx(0.044)  # 9000 × $4 + 400 × $20, per million


@pytest.mark.parametrize("stop_reason", ["refusal", "max_tokens"])
def test_unusable_responses_raise_but_are_still_logged(leviathan: Session, stop_reason):
    with pytest.raises(CompanionError):
        run_ask(leviathan, FakeClaude(GOOD, stop_reason=stop_reason))
    assert leviathan.scalars(select(AiUsage)).one()


# --- The endpoint -----------------------------------------------------------------------------


def make_client(session: Session, claude: FakeClaude | None) -> TestClient:
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.state.anthropic_client = claude
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


ASK = "/works/hobbes_leviathan/parts/13/ask"


def test_asking_needs_an_account(leviathan: Session):
    response = make_client(leviathan, FakeClaude(GOOD)).post(ASK, json={"question": "Why war?"})
    assert response.status_code == 401


def test_asking_without_a_key_is_503(leviathan: Session):
    client = make_client(leviathan, None)
    assert (
        client.post(ASK, json={"question": "Why war?"}, headers=bearer(token())).status_code == 503
    )


def test_signed_in_reader_gets_a_checked_answer(leviathan: Session):
    claude = FakeClaude(GOOD)
    reader = "6f9619ff-8b86-4011-b42d-00c04fc964ff"

    response = make_client(leviathan, claude).post(
        ASK, json={"question": "Why is life so bad?"}, headers=bearer(token(reader))
    )

    body = response.json()
    assert response.status_code == 200
    assert body["answer"]["blocks"][0] == {"kind": "quote", "ref": "13.9", "text": FAMOUS}
    assert body["checks"]["quotes_removed"] == 0
    assert str(leviathan.scalars(select(AiUsage)).one().user_id) == reader


def test_companion_failure_is_502(leviathan: Session):
    client = make_client(leviathan, FakeClaude(None))
    response = client.post(ASK, json={"question": "Why war?"}, headers=bearer(token()))
    assert response.status_code == 502
