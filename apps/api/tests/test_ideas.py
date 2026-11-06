"""Idea pages and the reader's explored ideas, for the local map (D-005, D-051)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.db.models import UserNodeState
from api.db.vocab import STARTING_POINTS
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token
from tests.test_ingest_load import SPECS, text_of

READER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"


@pytest.fixture
def client(session: Session) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_an_idea_comes_with_every_published_connection(client: TestClient):
    body = client.get("/ideas/stoicism").json()

    assert body["idea"]["label"] == "Stoicism" and body["idea"]["readable"] is False
    others = {
        c["source"]["id"] if c["target"]["id"] == "stoicism" else c["target"]["id"]
        for c in body["connections"]
    }
    assert {"epictetus_enchiridion", "cbt"} <= others
    assert client.get("/ideas/hobbes_leviathan").json()["idea"]["readable"] is True


def test_an_unknown_idea_is_404(client: TestClient):
    assert client.get("/ideas/nope").status_code == 404


def test_explored_ideas_are_private_to_a_signed_in_reader(client: TestClient):
    assert client.get("/me/explored").status_code == 401
    assert client.post("/me/explored", json={"node_id": "stoicism"}).status_code == 401


def test_exploring_records_the_first_visit_only(client: TestClient, session: Session):
    me = bearer(token(READER))

    assert client.post("/me/explored", json={"node_id": "stoicism"}, headers=me).status_code == 200
    first = session.scalars(select(UserNodeState)).one().seen_at
    client.post("/me/explored", json={"node_id": "stoicism"}, headers=me)
    client.post("/me/explored", json={"node_id": "hobbes_leviathan", "how": "read"}, headers=me)

    session.expire_all()
    assert (
        session.scalars(select(UserNodeState).where(UserNodeState.node_id == "stoicism"))
        .one()
        .seen_at
        == first
    )
    assert client.get("/me/explored", headers=me).json() == {
        "ids": ["hobbes_leviathan", "stoicism"]
    }
    assert client.post("/me/explored", json={"node_id": "nope"}, headers=me).status_code == 404


def test_the_map_centres_on_the_latest_idea_and_shows_the_frontier(
    client: TestClient, session: Session
):
    me = bearer(token(READER))
    assert client.get("/me/map").status_code == 401
    assert client.get("/me/map", headers=me).json() == {
        "centre": None,
        "explored": [],
        "frontier": [],
    }
    client.post("/me/explored", json={"node_id": "stoicism"}, headers=me)
    session.execute(update(UserNodeState).values(seen_at="2026-01-01T00:00:00Z"))
    client.post("/me/explored", json={"node_id": "hobbes_leviathan"}, headers=me)

    body = client.get("/me/map", headers=me).json()
    assert body["centre"] == "hobbes_leviathan"
    assert {i["id"] for i in body["explored"]} == {"stoicism", "hobbes_leviathan"}
    frontier = {i["id"] for i in body["frontier"]}
    assert "thucydides_history" in frontier and "marcus_meditations" in frontier
    assert not frontier & {"stoicism", "hobbes_leviathan"}


def test_the_whole_map_holds_every_published_idea_and_connection(client: TestClient):
    body = client.get("/graph").json()
    published = {e["id"] for e in body["edges"]}
    assert published and all(e["review"] == "curated" for e in body["edges"])
    ids = {n["id"] for n in body["nodes"]}
    assert all(e["source"] in ids and e["target"] in ids for e in body["edges"])
    assert all(0 <= n["x"] <= 1000 and 0 <= n["y"] <= 1000 for n in body["nodes"])
    leviathan = next(n for n in body["nodes"] if n["id"] == "hobbes_leviathan")
    assert leviathan["degree"] == sum(
        "hobbes_leviathan" in (e["source"], e["target"]) for e in body["edges"]
    )
    assert [r["starting_point"] for r in body["regions"]] == list(STARTING_POINTS)
    assert client.get("/graph").json() == body  # the same layout every visit
