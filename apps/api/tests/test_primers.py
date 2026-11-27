"""Idea primers (D-069): what an idea is, before what it connects to, every claim cited."""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import Node
from api.deps import app_settings, db_session
from api.ingest.load import load_work
from api.ingest.parse import parse_text
from api.main import create_app
from api.primers import MAX_WORDS, Primer, load_primers, problems
from api.seed.paper_graph import seed_paper_graph
from api.understand import load_questions
from tests.test_ingest_load import SPECS, text_of

DIRECTORY = Settings().content_dir / "primers"
PRIMERS = load_primers(DIRECTORY)


def test_every_written_primer_is_sound():
    assert PRIMERS
    for path in sorted(DIRECTORY.glob("*.json")):
        primer = Primer.model_validate_json(path.read_text())
        assert problems(primer, path.stem) == [], primer.id


def test_every_claim_is_labelled_and_cited_over_https():
    for primer in PRIMERS:
        for part in primer.parts:
            for claim in part.claims:
                assert claim.sources and all(s.url.scheme == "https" for s in claim.sources)


def test_every_primer_belongs_to_an_idea_on_the_map(session: Session):
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    known = set(session.scalars(select(Node.id)))
    assert {p.id for p in PRIMERS} <= known


def test_library_links_point_at_real_passages():
    for primer in PRIMERS:
        for link in primer.library:
            assert link.work_id in SPECS, (primer.id, link.work_id)
            if link.ref:
                refs = {p.ref for p in parse_text(text_of(link.work_id), SPECS[link.work_id])}
                assert link.ref in refs, (primer.id, link.ref)


def minimal(**changes) -> dict:
    source = {
        "title": "t",
        "publisher": "p",
        "date": "2026",
        "url": "https://example.gov/x",
        "category": "secondary",
    }
    claim = {"text": "x", "label": "fact", "sources": [source]}
    return {
        "id": "p",
        "as_of": "2026-11-06",
        "review_by": "2027-11-06",
        "parts": [{"part": p, "claims": [claim]} for p in ("what", "story", "mattered")],
        **changes,
    }


def test_the_checks_catch_a_broken_primer():
    assert problems(Primer.model_validate(minimal())) == []
    assert "file is named" in problems(Primer.model_validate(minimal()), "q")[0]
    shuffled = minimal()
    shuffled["parts"].reverse()
    assert "parts must be" in problems(Primer.model_validate(shuffled))[0]
    missing = minimal()
    missing["parts"].pop()
    assert "parts must be" in problems(Primer.model_validate(missing))[0]
    long = minimal()
    long["parts"][0]["claims"][0]["text"] = "word " * (MAX_WORDS + 1)
    assert "words" in problems(Primer.model_validate(long))[0]
    no_debate = minimal()
    no_debate["parts"].append({"part": "debate", "claims": [no_debate["parts"][0]["claims"][0]]})
    assert "disagreement" in problems(Primer.model_validate(no_debate))[0]
    uncited = minimal()
    uncited["parts"][0]["claims"][0] = {"text": "x", "label": "fact", "sources": []}
    with pytest.raises(ValidationError):
        Primer.model_validate(uncited)
    assert "review_by" in problems(Primer.model_validate(minimal(review_by="2026-11-06")))[0]


@pytest.fixture
def client(session: Session) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["keynes_ecp"], text_of("keynes_ecp"))
    app = create_app(Settings())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_an_idea_comes_with_its_primer(client: TestClient):
    idea = client.get("/ideas/treaty_versailles").json()["idea"]
    primer = idea["primer"]
    assert [p["heading"] for p in primer["parts"]][:3] == [
        "In brief",
        "What happened",
        "Why it mattered",
    ]
    assert all(c["sources"] for p in primer["parts"] for c in p["claims"])
    # Keynes's book is loaded here, so its link resolves into the reader.
    assert [link["work_id"] for link in primer["library"]] == ["keynes_ecp"]
    assert primer["library"][0]["part_key"]


def test_a_person_gets_their_own_headings(client: TestClient):
    primer = client.get("/ideas/keynes").json()["idea"]["primer"]
    assert primer["parts"][1]["heading"] == "Life and work"


def test_library_links_to_works_not_loaded_are_left_out(client: TestClient):
    # The Meditations aren't loaded in this test database, so the link is dropped.
    primer = client.get("/ideas/marcomannic_wars").json()["idea"]["primer"]
    assert primer["library"] == []


def test_an_idea_without_a_primer_still_opens(client: TestClient, tmp_path):
    # Every idea has one now, so point the app at a content folder with none.
    (tmp_path / "primers").mkdir()
    (tmp_path / "understand").mkdir()
    client.app.dependency_overrides[app_settings] = lambda: Settings(content_dir=tmp_path)
    idea = client.get("/ideas/hobbes_leviathan").json()["idea"]
    assert idea["primer"] is None
    assert idea["explainer_id"] is None


def test_every_idea_on_the_map_has_a_primer_or_an_explainer(session: Session):
    """Connections only mean something once the reader knows both ends (D-069)."""
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    nodes = session.execute(select(Node.id, Node.type)).all()
    primers = {p.id for p in PRIMERS}
    explained = {
        q.node_id for q in load_questions(Settings().content_dir / "understand") if q.node_id
    }
    missing = [
        node_id
        for node_id, node_type in nodes
        if node_id not in (explained if node_type == "StandingQuestion" else primers)
    ]
    assert missing == []


def test_a_standing_question_points_at_its_explainer(client: TestClient):
    idea = client.get("/ideas/rate_question").json()["idea"]
    assert idea["primer"] is None
    assert idea["explainer_id"] == "interest_rates"
