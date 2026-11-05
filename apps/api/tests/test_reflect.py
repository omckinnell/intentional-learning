"""Reflect: one passage and one question a day, from the reader's own reading (D-059)."""

from datetime import UTC, date, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.companion.verify import quote_is_verbatim
from api.config import Settings
from api.connections.reflect import Carried, Prompt, choose, load_prompts
from api.db.models import CommonplaceEntry, Edge
from api.deps import db_session
from api.ingest.load import load_work
from api.ingest.parse import parse_text
from api.main import create_app
from api.routes import reflect as reflect_route
from api.routes.reflect import prompts_path
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token
from tests.test_ingest_load import SPECS, text_of

READER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"
PROMPTS = load_prompts(prompts_path(Settings()))


def test_every_prompt_quotes_its_passage_exactly():
    for prompt in PROMPTS:
        passages = {p.ref: p for p in parse_text(text_of(prompt.work_id), SPECS[prompt.work_id])}
        assert prompt.ref in passages, prompt.id
        assert quote_is_verbatim(prompt.excerpt, passages[prompt.ref].body), prompt.id


def test_every_question_is_a_curated_open_question_near_its_work(session: Session):
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    edges = {e.id: e for e in session.scalars(select(Edge).where(Edge.status == "published"))}
    for prompt in PROMPTS:
        edge = edges[prompt.connection]
        assert edge.open_question and edge.provenance != "ai", prompt.id
        # The question is about the work, or something one connection from it.
        near = {prompt.work_id} | {
            e.target_id if e.source_id == prompt.work_id else e.source_id
            for e in edges.values()
            if prompt.work_id in (e.source_id, e.target_id)
        }
        assert {edge.source_id, edge.target_id} & near, prompt.id
    assert len({p.id for p in PROMPTS}) == len(PROMPTS)


SAMPLE = [
    Prompt("a", "hobbes", "1", "x", "E1"),
    Prompt("b", "locke", "1", "x", "E2"),
    Prompt("c", "plato", "1", "x", "E3"),
]
EVEN, ODD = date(2026, 11, 4), date(2026, 11, 5)
assert EVEN.toordinal() % 2 == 0 and ODD.toordinal() % 2 == 1


def test_the_days_prompt_is_stable_and_drawn_from_the_readers_own_works():
    first = choose(SAMPLE, today=EVEN, seed="r")
    assert first == choose(SAMPLE, today=EVEN, seed="r") and first.why == "today"
    read = choose(SAMPLE, today=EVEN, seed="r", read_works={"locke"})
    assert (read.why, read.prompt.id) == ("read", "b")
    kept = choose(SAMPLE, today=EVEN, seed="r", read_works={"locke"}, kept_works={"plato"})
    assert (kept.why, kept.prompt.id) == ("kept", "c")
    picks = {choose(SAMPLE, today=date(2026, 11, d), seed="r").prompt.id for d in range(1, 29)}
    assert len(picks) > 1  # it changes from day to day
    assert choose([], today=EVEN, seed="r") is None


def test_an_idea_to_carry_comes_back_on_alternate_days_once_it_has_settled():
    fresh = Carried("1", "Fear holds the state together.", datetime(2026, 11, 3, tzinfo=UTC))
    settled = Carried("2", "Words change in a crisis.", datetime(2026, 11, 1, tzinfo=UTC))
    assert choose(SAMPLE, today=EVEN, seed="r", carried=[fresh]).why == "today"
    back = choose(SAMPLE, today=EVEN, seed="r", carried=[fresh, settled])
    assert (back.why, back.carried.entry_id) == ("carried", "2")
    assert choose(SAMPLE, today=ODD, seed="r", carried=[settled]).why == "today"


@pytest.fixture
def client(session: Session) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    load_work(session, SPECS["locke_second_treatise"], text_of("locke_second_treatise"))
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_reflect_shows_a_loaded_passage_and_its_open_question(client: TestClient):
    body = client.get("/reflect").json()
    assert body["kind"] == "passage"
    assert body["passage"]["work_id"] in ("hobbes_leviathan", "locke_second_treatise")
    assert body["question"].endswith("?") and body["connection"]["id"]
    assert body["connection"]["source_id"] and body["connection"]["target_id"]


def test_a_reflection_can_be_kept_with_its_question(client: TestClient, session: Session):
    me = bearer(token(READER))
    prompt = next(p for p in PROMPTS if p.work_id == "hobbes_leviathan")
    kept = client.post(
        "/me/commonplace",
        json={
            "kind": "question",
            "edge_id": prompt.connection,
            "work_id": prompt.work_id,
            "ref": prompt.ref,
            "highlight": prompt.excerpt,
            "body": "Locke's, because people do cooperate.",
        },
        headers=me,
    )
    assert kept.status_code == 201
    entry = kept.json()
    assert entry["question"].startswith("Whose state of nature")
    assert entry["passage"]["highlight"].endswith("brutish, and short.")
    no_question = {"kind": "question", "edge_id": "E01"}  # E01 has no open question
    assert client.post("/me/commonplace", json=no_question, headers=me).status_code == 422

    # Kept from Hobbes, so Reflect now draws from Hobbes.
    mine = client.get("/me/reflect", headers=me).json()
    assert (mine["why"], mine["passage"]["work_id"]) == ("kept", "hobbes_leviathan")


def test_a_carried_idea_comes_back_with_questions(
    client: TestClient, session: Session, monkeypatch
):
    me = bearer(token(READER))
    client.post("/me/commonplace", json={"kind": "idea", "body": "Fear builds states."}, headers=me)
    session.execute(update(CommonplaceEntry).values(created_at="2026-10-01T00:00:00Z"))
    monkeypatch.setattr(reflect_route, "today", lambda: datetime(2026, 11, 4, 9, tzinfo=UTC))
    body = client.get("/me/reflect", headers=me).json()
    assert (body["kind"], body["carried"]) == ("carried", "Fear builds states.")
    assert len(body["questions"]) == 2 and body["passage"] is None
