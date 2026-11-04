"""Threads and bridges: short routes through reviewed connections (D-056)."""

from itertools import combinations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.connections.threads import Step, Thread, check, featured, load_threads
from api.db.models import Edge, Node
from api.db.vocab import STARTING_POINTS
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.routes.threads import graph_steps, threads_path
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token
from tests.test_ingest_load import SPECS, text_of

READER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"
THREADS = load_threads(threads_path(Settings()))


@pytest.fixture
def seeded(session: Session) -> Session:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    return session


def test_every_written_thread_walks_curated_connections(seeded: Session):
    assert check(THREADS, graph_steps(seeded)) == []


def test_there_is_a_bridge_between_every_pair_of_starting_points(seeded: Session):
    point = {n.id: n.starting_point for n in seeded.scalars(select(Node))}
    bridged = {frozenset((point[t.stops[0]], point[t.stops[-1]])) for t in THREADS}
    missing = [p for p in combinations(STARTING_POINTS, 2) if frozenset(p) not in bridged]
    assert missing == []  # PRD §8: at least one bridge between every pair


def test_check_finds_broken_threads():
    steps = [Step("e1", "a", "b", True), Step("e2", "c", "b", False)]
    threads = [
        Thread("short", "", "", ("a", "b")),
        Thread("gap", "", "", ("a", "b", "d")),
        Thread("ai", "", "", ("a", "b", "c")),
        Thread("loop", "", "", ("a", "b", "a")),
        Thread("ai", "", "", ("c", "b", "a")),
    ]
    problems = "\n".join(check(threads, steps))
    for expected in ["repeat", "short: 2 stops", "between b and d", "AI-reviewed", "loop: a stop"]:
        assert expected in problems
    assert check([Thread("ok", "", "", ("c", "b", "a"))], steps, curated_only=False) == []


POINTS = {"a": "politics", "b": "politics", "c": "war", "d": "money", "e": "war"}
SAMPLE = [
    Thread("within", "", "", ("a", "b", "a2")),
    Thread("to_money", "", "", ("a", "b", "d")),
    Thread("to_war", "", "", ("b", "a", "c")),
    Thread("from_war", "", "", ("c", "e", "a")),
]
POINTS["a2"] = "politics"


def pick(**reader) -> str | None:
    args = {"explored": set(), "chosen": set(), "avoid": set(), **reader}
    thread = featured(SAMPLE, POINTS, **args)
    return thread.id if thread else None


def test_the_featured_bridge_leads_somewhere_new():
    assert pick() == "to_money"  # any bridge, in written order
    assert pick(chosen={"politics"}) == "to_money"
    assert pick(chosen={"war"}) == "from_war"  # starts inside, ends outside
    assert pick(chosen={"politics"}, avoid={"money"}) == "to_war"
    assert pick(chosen={"politics"}, explored={"b"}) == "to_war"  # starts where you've been
    assert pick(chosen={"politics"}, explored={"a", "b", "d", "c"}) is None  # all walked
    assert pick(chosen={"politics", "war", "money"}) is None


@pytest.fixture
def client(seeded: Session) -> TestClient:
    load_work(seeded, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: seeded
    return TestClient(app)


def test_a_thread_comes_with_a_connection_between_each_stop(client: TestClient):
    assert len(client.get("/threads").json()) == len(THREADS)
    thread = client.get("/threads/where_hobbes_learned_fear").json()
    assert thread["bridge"] and (thread["from_point"], thread["to_point"]) == ("politics", "war")
    ids = [s["id"] for s in thread["stops"]]
    assert ids == ["hobbes_leviathan", "thucydides_history", "melian_dialogue"]
    assert thread["stops"][0]["readable"] is True
    for i, step in enumerate(thread["steps"]):
        assert {step["source"]["id"], step["target"]["id"]} == {ids[i], ids[i + 1]}
        assert step["review"] == "curated" and step["explanation"]
    assert client.get("/threads/nope").status_code == 404


def test_a_thread_with_a_withdrawn_connection_is_left_out(client: TestClient, seeded: Session):
    seeded.execute(update(Edge).where(Edge.id == "E16").values(status="rejected"))  # Thuc. → Hobbes
    assert client.get("/threads/where_hobbes_learned_fear").status_code == 404
    assert len(client.get("/threads").json()) == len(THREADS) - 1


def test_explore_features_a_bridge_out_of_the_readers_starting_points(client: TestClient):
    me = bearer(token(READER))
    client.put(
        "/me/onboarding",
        json={"starting_points": [{"starting_point": "war"}], "avoid": ["money"]},
        headers=me,
    )
    bridge = client.get("/me/explore", headers=me).json()["featured"]
    assert bridge["from_point"] == "war" and bridge["to_point"] not in ("war", "money")
    assert all(s["starting_point"] != "money" for s in bridge["stops"])
    assert client.get("/explore").json()["featured"]["bridge"] is True
