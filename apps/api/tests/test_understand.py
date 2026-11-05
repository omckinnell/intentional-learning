"""Understand: standing questions, every claim labelled and cited (D-060, Phase 6 exit test)."""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import Node
from api.deps import db_session
from api.ingest.load import load_work
from api.ingest.parse import parse_text
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from api.understand import PART_IDS, StandingQuestion, load_questions, problems
from tests.test_ingest_load import SPECS, text_of

QUESTIONS = load_questions(Settings().content_dir / "understand")


def test_every_written_question_follows_the_seven_parts():
    assert QUESTIONS
    for q in QUESTIONS:
        assert problems(q) == [], q.id


def test_every_claim_is_labelled_and_cited():
    for q in QUESTIONS:
        for part in q.parts:
            for claim in part.claims:
                assert claim.label in ("fact", "disputed", "interpretation", "speculation")
                assert claim.sources and all(s.url.scheme == "https" for s in claim.sources)


def test_library_links_point_at_real_passages():
    for q in QUESTIONS:
        for part in q.parts:
            for link in part.library:
                assert link.work_id in SPECS, (q.id, link.work_id)
                if link.ref:
                    refs = {p.ref for p in parse_text(text_of(link.work_id), SPECS[link.work_id])}
                    assert link.ref in refs, (q.id, link.ref)


def minimal(**changes) -> dict:
    source = {
        "title": "t",
        "publisher": "p",
        "date": "2026",
        "url": "https://example.gov/x",
        "category": "primary",
    }
    claim = {"text": "x", "label": "fact", "sources": [source]}
    experts = {"text": "y", "label": "disputed", "sources": [source]}
    parts = [{"part": p, "claims": [experts if p == "experts" else claim]} for p in PART_IDS]
    return {
        "id": "q",
        "title": "Q?",
        "starting_point": "money",
        "as_of": "2026-11-04",
        "review_by": "2026-12-01",
        "summary": "s",
        "parts": parts,
        **changes,
    }


def test_the_checks_catch_a_broken_explainer():
    assert problems(StandingQuestion.model_validate(minimal())) == []
    shuffled = minimal()
    shuffled["parts"] = list(reversed(shuffled["parts"]))
    assert "in order" in problems(StandingQuestion.model_validate(shuffled))[0]
    no_debate = minimal()
    no_debate["parts"][4]["claims"][0]["label"] = "fact"
    assert "disagreement" in problems(StandingQuestion.model_validate(no_debate))[0]
    uncited = minimal()
    uncited["parts"][0]["claims"][0]["sources"] = []
    with pytest.raises(ValidationError):
        StandingQuestion.model_validate(uncited)
    stale = minimal(review_by="2026-11-04")
    assert "review_by" in problems(StandingQuestion.model_validate(stale))[0]
    unlabelled = minimal()
    unlabelled["parts"][0]["claims"][0]["label"] = "probably"
    with pytest.raises(ValidationError):
        StandingQuestion.model_validate(unlabelled)


@pytest.fixture
def client(session: Session) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["keynes_ecp"], text_of("keynes_ecp"))
    app = create_app(Settings())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_a_question_comes_with_headings_and_library_links(client: TestClient):
    listed = client.get("/understand").json()
    assert {q["id"] for q in listed} == {q.id for q in QUESTIONS}
    detail = client.get("/understand/interest_rates").json()
    assert [p["part"] for p in detail["parts"]] == list(PART_IDS)
    assert detail["parts"][0]["heading"] == "What happened?"
    links = [link for p in detail["parts"] for link in p["library"]]
    assert links and all(link["work_title"] for link in links)
    assert any(link["part_key"] == "6" for link in links)
    assert [i["id"] for i in detail["ideas"]][:1] == ["federal_reserve"]
    assert client.get("/understand/nope").status_code == 404


def test_every_related_idea_is_in_the_graph(session: Session):
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    known = set(session.scalars(select(Node.id)))
    for q in QUESTIONS:
        assert q.ideas, q.id  # every explainer leads into the graph (PRD §7)
        assert set(q.ideas) <= known, (q.id, set(q.ideas) - known)
