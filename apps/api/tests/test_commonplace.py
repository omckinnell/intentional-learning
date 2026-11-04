"""The commonplace book: keeping passages, ideas and notes, privately (D-007, D-055)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.db.models import CommonplaceEntry, Edge
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token
from tests.test_ingest_load import SPECS, text_of

READER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"
SOMEONE_ELSE = "0b7e7c39-3f2a-4b8e-9d55-6c1f8c2b1a10"


@pytest.fixture
def client(session: Session) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def keep(client: TestClient, who: str = READER, **entry):
    return client.post("/me/commonplace", json=entry, headers=bearer(token(who)))


def test_the_book_needs_an_account(client: TestClient):
    assert client.get("/me/commonplace").status_code == 401
    assert client.post("/me/commonplace", json={"kind": "note", "body": "x"}).status_code == 401


def test_keeping_a_highlight_with_a_note(client: TestClient):
    saved = keep(
        client,
        kind="passage",
        work_id="hobbes_leviathan",
        ref="13.9",
        highlight="  solitary,  poore, nasty,\nbrutish, and short",
        body=" The famous line ",
    )
    assert saved.status_code == 201
    entry = saved.json()
    assert entry["body"] == "The famous line"
    assert entry["passage"]["highlight"] == "solitary, poore, nasty, brutish, and short"
    assert entry["passage"]["modern_spelling"] is False
    assert entry["passage"]["part_key"] == "13"
    assert "Warre" in entry["passage"]["text"]  # the whole passage, as the source has it


def test_a_highlight_from_the_modern_spelling_view_is_labelled(client: TestClient):
    entry = keep(
        client, kind="passage", work_id="hobbes_leviathan", ref="13.9", highlight="of War, where"
    ).json()
    assert entry["passage"]["modern_spelling"] is True


def test_words_not_in_the_passage_are_refused(client: TestClient):
    response = keep(
        client, kind="passage", work_id="hobbes_leviathan", ref="13.9", highlight="life is good"
    )
    assert response.status_code == 422
    missing = keep(client, kind="passage", work_id="hobbes_leviathan", ref="99.1")
    assert missing.status_code == 404


def test_keeping_an_idea_twice_keeps_it_once(client: TestClient, session: Session):
    first = keep(client, kind="idea", node_id="stoicism")
    again = keep(client, kind="idea", node_id="stoicism")
    assert first.json()["id"] == again.json()["id"]
    assert first.json()["idea"]["label"]
    edge = session.scalars(select(Edge).where(Edge.status == "published")).first()
    connection = keep(client, kind="idea", edge_id=edge.id).json()["connection"]
    assert (connection["source"]["id"], connection["target"]["id"]) == (
        edge.source_id,
        edge.target_id,
    )
    assert len(session.scalars(select(CommonplaceEntry)).all()) == 2


@pytest.mark.parametrize(
    "entry",
    [
        {"kind": "note", "body": "   "},
        {"kind": "idea"},
        {"kind": "idea", "node_id": "stoicism", "edge_id": "x"},
        {"kind": "passage", "work_id": "hobbes_leviathan"},
        {"kind": "question", "body": "Why?"},
        {"kind": "note", "body": "x" * 2001},
    ],
)
def test_incomplete_entries_are_refused(client: TestClient, entry: dict):
    assert keep(client, **entry).status_code == 422


def test_each_reader_sees_and_deletes_only_their_own(client: TestClient):
    mine = keep(client, kind="note", body="Mine").json()
    keep(client, SOMEONE_ELSE, kind="note", body="Theirs")
    me, them = bearer(token(READER)), bearer(token(SOMEONE_ELSE))

    assert [e["body"] for e in client.get("/me/commonplace", headers=me).json()] == ["Mine"]
    assert client.delete(f"/me/commonplace/{mine['id']}", headers=them).status_code == 404
    assert client.delete(f"/me/commonplace/{mine['id']}", headers=me).status_code == 204
    assert client.get("/me/commonplace", headers=me).json() == []

    keep(client, kind="note", body="Again")
    assert client.delete("/me/commonplace", headers=me).status_code == 204
    assert client.get("/me/commonplace", headers=me).json() == []
    assert len(client.get("/me/commonplace", headers=them).json()) == 1


def test_export_is_markdown_with_citations(client: TestClient, session: Session):
    keep(client, kind="passage", work_id="hobbes_leviathan", ref="13.9", highlight="of War, where")
    # One transaction gives both entries the same time; date the note later, as it would be.
    session.execute(update(CommonplaceEntry).values(created_at="2026-01-01T00:00:00Z"))
    keep(client, kind="note", body="Ask about the state of nature.")
    response = client.get("/me/commonplace/export", headers=bearer(token(READER)))
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    assert "attachment" in response.headers["content-disposition"]
    text = response.text
    assert "> of War, where" in text and "13.9" in text and "modern spelling" in text
    assert text.index("of War, where") < text.index("state of nature")  # oldest first


def test_an_idea_to_carry_is_the_readers_words_alone(client: TestClient):
    carry = {"kind": "idea", "body": "Fear, more than greed, holds Hobbes's state together."}
    first, second = keep(client, **carry).json(), keep(client, **carry).json()
    assert first["id"] != second["id"]  # each session's idea is its own entry
    assert (first["idea"], first["connection"], first["passage"]) == (None, None, None)
