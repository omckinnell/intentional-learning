"""Levelled summaries (orientations), with a scripted model: no network, no cost."""

import json
import typing
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.ai.fallbacks import FALLBACK_BETA
from api.companion.answer import BackgroundBlock
from api.config import Settings
from api.db.models import AiUsage, LevelledSummary, Work
from api.db.vocab import LEVELS
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.routes.works import Level
from api.seed.paper_graph import seed_paper_graph
from api.summaries import review
from api.summaries.generate import (
    MAX_WORDS,
    SUMMARY_PROMPT,
    SummaryError,
    build_levels,
    generate_part,
    part_keys,
    part_passages,
)
from api.summaries.load import load_summaries
from api.summaries.store import from_json, load_all, new_work, save, to_json
from tests.test_ingest_load import SPECS, text_of

FAMOUS = "and the life of man, solitary, poore, nasty, brutish, and short"


def level(
    quote: str = FAMOUS, ref: str = "13.9", words: int = 40, background: bool = False
) -> dict:
    blocks = [
        {"kind": "quote", "text": quote, "refs": [ref]},
        {"kind": "interpretation", "text": " ".join(["war"] * words), "refs": [ref, "99.1"]},
    ]
    if background:
        blocks.append({"kind": "background", "text": "Hobbes wrote in exile.", "refs": []})
    return {"blocks": blocks}


GOOD = {lvl: level(background=lvl == "beginner") for lvl in LEVELS}


class ScriptedModel:
    def __init__(self, payload: dict | None, stop_reason: str = "end_turn"):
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
                input_tokens=20000,
                output_tokens=1500,
                cache_read_input_tokens=0,
                cache_creation_input_tokens=0,
                cache_creation=None,
            ),
            _request_id="req_summary",
        )


@pytest.fixture
def leviathan(session: Session) -> Session:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    return session


def generate(session: Session, client: ScriptedModel, model: str = "claude-haiku-5-5"):
    work = session.get(Work, "hobbes_leviathan")
    return generate_part(session, client, work, "13", model=model, effort="medium")


# --- Generating and checking -------------------------------------------------------------------


def test_one_call_writes_all_three_levels_from_the_whole_part(leviathan: Session):
    client = ScriptedModel(GOOD)

    part = generate(leviathan, client)

    request = client.requests[0]
    assert request["messages"][0]["content"].count("<passage ref=") == len(
        part_passages(leviathan, "hobbes_leviathan", "13")
    )
    assert set(request["output_config"]["format"]["schema"]["required"]) == set(LEVELS)
    assert "fallbacks" not in request  # Haiku has no server-side fallback
    assert part.part_label and set(part.levels) == set(LEVELS)
    assert isinstance(part.levels["beginner"].answer.blocks[-1], BackgroundBlock)


def test_orientations_are_checked_like_companion_answers(leviathan: Session):
    raw = {**GOOD, "advanced": level(quote="solitary, poor, nasty")}  # modernized: not verbatim

    levels = build_levels(raw, part_passages(leviathan, "hobbes_leviathan", "13"))

    assert levels["advanced"].removed_quotes == ["13.9"]
    assert levels["advanced"].flags("advanced") == ["no_quote"]
    assert levels["beginner"].removed_refs == ["99.1"]  # not a passage of this part
    assert levels["beginner"].flags("beginner") == []


def test_overlong_orientations_are_flagged(leviathan: Session):
    raw = {**GOOD, "beginner": level(words=MAX_WORDS["beginner"] + 1)}

    levels = build_levels(raw, part_passages(leviathan, "hobbes_leviathan", "13"))

    assert levels["beginner"].flags("beginner") == ["too_long"]


def test_generation_is_logged_and_failures_raise(leviathan: Session):
    generate(leviathan, ScriptedModel(GOOD), model="claude-opus-5-5")
    with pytest.raises(SummaryError):
        generate(leviathan, ScriptedModel(GOOD, stop_reason="max_tokens"))

    rows = leviathan.scalars(select(AiUsage)).all()
    assert [r.feature for r in rows] == ["companion", "companion"]
    assert float(rows[0].cost_usd) == pytest.approx(0.11)  # 20000 × $4 + 1500 × $20, per million


def test_opus_requests_keep_the_refusal_fallback(leviathan: Session):
    client = ScriptedModel(GOOD)
    generate(leviathan, client, model="claude-opus-5-5")
    assert client.requests[0]["betas"] == [FALLBACK_BETA]


def test_prompt_orients_rather_than_replaces_reading():
    assert "helps them read the part, not skip it" in SUMMARY_PROMPT
    assert "Don't put outside facts into interpretations" in SUMMARY_PROMPT


def test_parts_come_in_reading_order(leviathan: Session):
    keys = part_keys(leviathan, "hobbes_leviathan")
    assert keys[0] == "intro" and keys[13] == "13" and keys[-1] == "review"


# --- Review -----------------------------------------------------------------------------------


def summaries_for(session: Session, parts: int = 12):
    """A work's orientations for the first ``parts`` parts, all from the scripted model."""
    work = new_work("hobbes_leviathan", "claude-haiku-5-5", "medium")
    for key in part_keys(session, "hobbes_leviathan")[:parts]:
        passages = part_passages(session, "hobbes_leviathan", key)
        first = passages[0]
        raw = {lvl: level(quote=first.body[:40], ref=first.ref) for lvl in LEVELS}
        if key == "2":
            raw["advanced"] = level(quote="words that are not in the text", ref=first.ref)
        part = SimpleNamespace(
            part_key=key, part_label=passages[0].part_label, levels=build_levels(raw, passages)
        )
        work.add(part)
    work.draw_sample()
    return work


def test_sample_is_about_a_tenth_at_least_three_and_stable(leviathan: Session):
    work = summaries_for(leviathan)  # 36 orientations

    assert len(work.sample) == 4
    assert work.sample == summaries_for(leviathan).sample
    assert len(summaries_for(leviathan, parts=1).sample) == 3


def test_a_work_is_shown_only_when_every_sampled_orientation_is_a_yes(leviathan: Session):
    work = summaries_for(leviathan)
    assert work.review_status == "pending" and work.shown() == []

    work.verdicts = {i: "yes" for i in work.sample}
    assert work.review_status == "approved"
    shown = {o.id for o in work.shown()}
    assert len(shown) == 35 and "2/advanced" not in shown  # its quote failed the check

    work.verdicts[work.sample[0]] = "no"
    assert work.review_status == "rejected" and work.shown() == []


def test_files_round_trip_and_reject_unknown_verdicts(leviathan: Session, tmp_path):
    work = summaries_for(leviathan, parts=2)
    save(tmp_path, work)

    again = load_all(tmp_path)[0]
    assert to_json(again) == to_json(work)
    data = to_json(work)
    data["review"]["verdicts"] = {work.sample[0]: "maybe"}
    with pytest.raises(ValueError, match="yes or no"):
        from_json(data)


def test_review_sheet_shows_status_samples_and_labelled_background(leviathan: Session):
    work = summaries_for(leviathan, parts=3)  # intro, 1 and 2; 2/advanced fails its check
    work.orientations[work.sample[0]].answer.blocks.append(BackgroundBlock(text="In exile."))

    sheet = review.render([work], {"hobbes_leviathan": {}})

    assert "| hobbes_leviathan | 9 | 1 | 0 of 3 reviewed | **pending** |" in sheet
    assert f"### `{work.sample[0]}`" in sheet
    assert "**Background (not from the text):** In exile." in sheet


# --- Loading and reading ------------------------------------------------------------------------


@pytest.fixture
def client(leviathan: Session) -> TestClient:
    app = create_app(Settings())
    app.dependency_overrides[db_session] = lambda: leviathan
    return TestClient(app)


SUMMARY = "/works/hobbes_leviathan/parts/13/summary"


def test_unreviewed_summaries_are_not_shown(leviathan: Session, client: TestClient, tmp_path):
    save(tmp_path, summaries_for(leviathan, parts=14))

    assert load_summaries(leviathan, tmp_path) == {"hobbes_leviathan": 0}
    assert client.get(SUMMARY).status_code == 404


def test_reviewed_summaries_are_served_by_level(leviathan: Session, client: TestClient, tmp_path):
    work = summaries_for(leviathan, parts=14)
    work.verdicts = {i: "yes" for i in work.sample}
    save(tmp_path, work)
    load_summaries(leviathan, tmp_path)

    body = client.get(SUMMARY, params={"level": "advanced"}).json()

    assert body["level"] == "advanced" and body["part"]["key"] == "13"
    assert body["levels_available"] == ["beginner", "intermediate", "advanced"]
    assert body["blocks"][0]["kind"] == "quote"
    assert client.get(SUMMARY).json()["level"] == "beginner"
    assert client.get(SUMMARY, params={"level": "expert"}).status_code == 422
    assert client.get("/works/hobbes_leviathan/parts/99/summary").status_code == 404


def test_a_later_no_takes_a_work_off_the_reader(leviathan: Session, tmp_path):
    work = summaries_for(leviathan, parts=3)
    work.verdicts = {i: "yes" for i in work.sample}
    save(tmp_path, work)
    load_summaries(leviathan, tmp_path)
    work.verdicts[work.sample[0]] = "no"
    save(tmp_path, work)

    load_summaries(leviathan, tmp_path)

    assert leviathan.scalars(select(LevelledSummary)).all() == []


def test_endpoint_levels_match_the_vocabulary():
    assert typing.get_args(Level) == LEVELS
