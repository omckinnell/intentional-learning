"""Reading positions: Today's "continue reading" card (Phase 5b)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.db.models import UserNodeState, UserReadingPosition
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
    load_work(session, SPECS["marcus_meditations"], text_of("marcus_meditations"))
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_reading_positions_are_private_to_a_signed_in_reader(client: TestClient):
    assert client.get("/me/continue").status_code == 401
    body = {"work_id": "hobbes_leviathan", "part_key": "13"}
    assert client.post("/me/reading", json=body).status_code == 401


def test_nothing_to_continue_before_reading(client: TestClient):
    response = client.get("/me/continue", headers=bearer(token(READER)))
    assert response.status_code == 200
    assert response.json() is None


def test_continue_is_the_part_opened_most_recently(client: TestClient, session: Session):
    me = bearer(token(READER))

    def read(work: str, part: str):
        return client.post("/me/reading", json={"work_id": work, "part_key": part}, headers=me)

    assert read("hobbes_leviathan", "13").status_code == 204
    # Make the Hobbes visit older, so the next one is clearly the latest.
    session.execute(update(UserReadingPosition).values(updated_at="2026-01-01T00:00:00Z"))
    read("marcus_meditations", "4")
    assert client.get("/me/continue", headers=me).json() == {
        "work_id": "marcus_meditations",
        "work_title": "Marcus Aurelius' Meditations",
        "part_key": "4",
        "part_label": "Book IV",
        "starting_point": "philosophy",
    }

    # Going back to Hobbes, a later chapter, moves its one position forward.
    read("hobbes_leviathan", "14")
    latest = client.get("/me/continue", headers=me).json()
    assert (latest["work_id"], latest["part_key"]) == ("hobbes_leviathan", "14")
    assert len(session.scalars(select(UserReadingPosition)).all()) == 2


def test_opening_a_part_reads_the_work(client: TestClient, session: Session):
    me = bearer(token(READER))
    client.post("/me/reading", json={"work_id": "hobbes_leviathan", "part_key": "13"}, headers=me)
    state = session.scalars(select(UserNodeState)).one()
    assert (state.node_id, state.read_at is not None) == ("hobbes_leviathan", True)


@pytest.mark.parametrize(
    "body",
    [{"work_id": "hobbes_leviathan", "part_key": "99"}, {"work_id": "nope", "part_key": "1"}],
)
def test_unknown_parts_are_refused(client: TestClient, body: dict):
    assert client.post("/me/reading", json=body, headers=bearer(token(READER))).status_code == 404


def test_progress_through_each_work_for_its_cover(client: TestClient):
    me = bearer(token(READER))
    assert client.get("/me/reading").status_code == 401
    assert client.get("/me/reading", headers=me).json() == []
    client.post("/me/reading", json={"work_id": "hobbes_leviathan", "part_key": "13"}, headers=me)
    [hobbes] = client.get("/me/reading", headers=me).json()
    assert hobbes["work_id"] == "hobbes_leviathan" and hobbes["part_key"] == "13"
    assert 0 < hobbes["part_index"] < hobbes["parts_total"]
