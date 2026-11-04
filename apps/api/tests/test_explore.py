"""Explore's suggestions: the frontier, "why this", bridges and a visible end (D-054)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.connections.suggest import Idea, Link, suggest
from api.db.models import UserNodeState
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token
from tests.test_ingest_load import SPECS, text_of

READER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"

IDEAS = {
    i.id: i
    for i in [
        Idea("hobbes", "Hobbes", "Work", "politics"),
        Idea("locke", "Locke", "Work", "politics"),
        Idea("contract", "Social contract", "Concept", "politics"),
        Idea("thucydides", "Thucydides", "Work", "war"),
        Idea("smith", "Smith", "Work", "money"),
        Idea("melos", "A passage", "Passage", "war"),
        Idea("aristotle", "Aristotle", "Work", "philosophy"),
    ]
}
LINKS = [
    Link("e1", "locke", "hobbes", "curated"),
    Link("e2", "hobbes", "contract", "ai_reviewed"),
    Link("e3", "thucydides", "hobbes", "curated"),
    Link("e4", "hobbes", "melos", "curated"),
    Link("e5", "hobbes", "aristotle", "human_reviewed"),
    Link("e6", "locke", "smith", "curated"),
]


def ids(suggestions) -> list[str]:
    return [s.idea_id for s in suggestions]


def test_suggestions_come_from_the_frontier_with_a_bridge_first():
    picked = suggest(IDEAS, LINKS, explored={"hobbes"}, chosen={"politics"}, avoid=set())
    # Thucydides is outside the reader's starting points, reached from Hobbes: the bridge.
    assert ids(picked) == ["thucydides", "locke", "aristotle"]
    assert picked[0].bridge and not picked[1].bridge
    assert picked[0].link.edge_id == "e3" and picked[0].via_id == "hobbes"


def test_never_suggested_explored_avoided_hidden_or_passages():
    picked = suggest(
        IDEAS,
        LINKS,
        explored={"hobbes"},
        chosen={"politics"},
        avoid={"war"},
        hidden=frozenset({"locke"}),
    )
    assert ids(picked) == ["aristotle", "contract"]  # and that's the end: fewer than three
    assert "melos" not in ids(picked)


def test_the_three_reasons_differ_where_they_can():
    picked = suggest(IDEAS, LINKS, explored={"hobbes", "locke"}, chosen={"politics"}, avoid=set())
    assert {s.via_id for s in picked} == {"hobbes", "locke"}
    assert "smith" in ids(picked)


def test_before_exploring_one_way_into_each_starting_point():
    picked = suggest(IDEAS, LINKS, explored=set(), chosen=set(), avoid=set())
    # Best-connected first, one per starting point: Locke waits behind Hobbes.
    assert ids(picked) == ["hobbes", "aristotle", "smith"]
    assert all(s.link is None for s in picked)
    only_war = suggest(IDEAS, LINKS, explored=set(), chosen={"war"}, avoid=set())
    assert ids(only_war) == ["thucydides"]


def test_the_same_reading_gives_the_same_three():
    args = dict(explored={"hobbes"}, chosen={"politics"}, avoid=set())
    assert suggest(IDEAS, LINKS, **args) == suggest(IDEAS, list(reversed(LINKS)), **args)


@pytest.fixture
def client(session: Session) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_signed_out_readers_get_ways_in(client: TestClient):
    body = client.get("/explore").json()
    assert len(body["suggestions"]) == 3 and body["explored"] == 0
    assert all(s["reason"] is None for s in body["suggestions"])
    leviathan = next(s for s in body["suggestions"] if s["idea"]["id"] == "hobbes_leviathan")
    assert leviathan["first_part"] == "intro" and leviathan["first_part_minutes"] >= 1


def test_a_reader_is_led_on_from_what_they_explored(client: TestClient, session: Session):
    me = bearer(token(READER))
    assert client.get("/me/explore").status_code == 401
    client.put(
        "/me/onboarding",
        json={"starting_points": [{"starting_point": "politics"}], "avoid": ["philosophy"]},
        headers=me,
    )
    client.post("/me/explored", json={"node_id": "hobbes_leviathan"}, headers=me)

    body = client.get("/me/explore", headers=me).json()
    assert body["explored"] == 1
    for s in body["suggestions"]:
        assert s["via"]["id"] == "hobbes_leviathan"
        assert "Hobbes's Leviathan" in (s["reason"]["source"], s["reason"]["target"])
        assert s["idea"]["starting_point"] != "philosophy"  # avoided

    # Hiding an idea takes it out of the suggestions.
    first = body["suggestions"][0]["idea"]["id"]
    session.add(UserNodeState(user_id=READER, node_id=first, hidden=True))
    session.flush()
    again = client.get("/me/explore", headers=me).json()
    assert first not in [s["idea"]["id"] for s in again["suggestions"]]
