"""Personal progress: map, milestones and streak, never compared with anyone (D-066)."""

from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.db.models import UserActivityDay
from api.deps import db_session
from api.main import create_app
from api.progress import milestones, streak
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token

READER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"
TODAY = date(2026, 11, 6)


def days(*ago: int) -> list[date]:
    return [TODAY - timedelta(days=n) for n in ago]


def test_a_streak_counts_consecutive_days_and_never_drops_mid_day():
    assert streak(days(0, 1, 2), TODAY).current == 3
    yesterday = streak(days(1, 2), TODAY)
    assert (yesterday.current, yesterday.today) == (2, False)  # today isn't over yet
    assert streak(days(2, 3), TODAY).current == 0  # a full day missed: a new run starts
    assert streak(days(0, 5, 6, 7, 8), TODAY).best == 4
    assert streak([], TODAY) == streak([], TODAY) and streak([], TODAY).best == 0


POINTS = {
    "a": "politics",
    "b": "politics",
    "c": "war",
    "d": "money",
    "e": "philosophy",
    "f": "revolutions",
}
LINKS = [("a", "b"), ("b", "c"), ("d", "e")]


def got(explored, **extra) -> dict[str, bool]:
    args = dict(
        explored=explored,
        starting_point=POINTS,
        links=LINKS,
        threads=[["a", "b", "c"]],
        total_ideas=len(POINTS),
        kept=0,
        reflections=0,
        best_streak=0,
    )
    return {m.id: m.earned for m in milestones(**{**args, **extra})}


def test_milestones_reward_exploring_widely():
    assert not any(got(set()).values())
    first = got({"a"})
    assert first["first_light"] and not first["bridge_crosser"]
    assert got({"b", "c"})["bridge_crosser"]  # politics to war, both ends explored
    assert not got({"a", "b"})["bridge_crosser"]  # same starting point
    assert got({"a", "b", "c"})["thread_walker"]
    assert got(set(POINTS))["five_doors"]
    assert got(set(POINTS))["mapmaker"]  # tiers cap at the size of the map (6 here)
    assert got(set(), kept=10, reflections=1, best_streak=7)["keeper"]
    assert got(set(), reflections=1)["second_thoughts"]
    assert got(set(), best_streak=7)["week_of_reading"]


@pytest.fixture
def client(session: Session) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_exploring_says_whether_the_idea_is_new_on_your_map(client: TestClient):
    me = bearer(token(READER))
    first = client.post("/me/explored", json={"node_id": "stoicism"}, headers=me).json()
    assert first["new"] is True and first["explored"] == 1 and first["total"] > 10
    again = client.post("/me/explored", json={"node_id": "stoicism"}, headers=me).json()
    assert again["new"] is False and again["explored"] == 1


def test_progress_is_private_and_counts_your_map(client: TestClient, session: Session):
    assert client.get("/me/progress").status_code == 401
    me = bearer(token(READER))
    for idea in ("hobbes_leviathan", "thucydides_history"):
        client.post("/me/explored", json={"node_id": idea}, headers=me)
    body = client.get("/me/progress", headers=me).json()
    assert body["explored"] == 2
    regions = {r["starting_point"]: r["explored"] for r in body["regions"]}
    assert (regions["politics"], regions["war"]) == (1, 1)
    earned = {m["id"] for m in body["milestones"] if m["earned"]}
    assert {"first_light", "bridge_crosser"} <= earned  # Thucydides influenced Hobbes
    assert body["streak"]["current"] == 1 and body["streak"]["today"] is True
    assert len(session.scalars(select(UserActivityDay)).all()) == 1  # once a day is enough

    session.execute(update(UserActivityDay).values(day=date(2020, 1, 1)))
    assert client.get("/me/progress", headers=me).json()["streak"]["current"] == 0
