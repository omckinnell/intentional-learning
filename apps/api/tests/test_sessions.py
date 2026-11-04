"""Session summaries: what the reader did since a session began (D-057)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import update
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.db.models import CommonplaceEntry, UserNodeState, UserReadingPosition
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token
from tests.test_ingest_load import SPECS, text_of

READER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"
BEFORE = "2026-01-01T00:00:00Z"
SINCE = "2026-06-01T00:00:00Z"


@pytest.fixture
def client(session: Session) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    load_work(session, SPECS["marcus_meditations"], text_of("marcus_meditations"))
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_a_summary_needs_an_account_and_a_start(client: TestClient):
    assert client.get("/me/session", params={"since": SINCE}).status_code == 401
    me = bearer(token(READER))
    assert client.get("/me/session", headers=me).status_code == 422
    assert client.get("/me/session", params={"since": "2026-06-01"}, headers=me).status_code == 422


def test_only_what_happened_since_the_start_counts(client: TestClient, session: Session):
    me = bearer(token(READER))
    # Before the session: Meditations read, Stoicism seen, a note kept.
    client.post("/me/reading", json={"work_id": "marcus_meditations", "part_key": "4"}, headers=me)
    client.post("/me/explored", json={"node_id": "stoicism"}, headers=me)
    client.post("/me/commonplace", json={"kind": "note", "body": "Old"}, headers=me)
    session.execute(update(UserReadingPosition).values(updated_at=BEFORE))
    session.execute(update(UserNodeState).values(seen_at=BEFORE, read_at=BEFORE))
    session.execute(update(CommonplaceEntry).values(created_at=BEFORE))

    # During it: Leviathan ch. 13, Social contract theory, Stoicism again, one passage kept.
    client.post("/me/reading", json={"work_id": "hobbes_leviathan", "part_key": "13"}, headers=me)
    client.post("/me/explored", json={"node_id": "social_contract"}, headers=me)
    client.post("/me/explored", json={"node_id": "stoicism"}, headers=me)
    client.post(
        "/me/commonplace",
        json={"kind": "passage", "work_id": "hobbes_leviathan", "ref": "13.9"},
        headers=me,
    )

    summary = client.get("/me/session", params={"since": SINCE}, headers=me).json()
    assert [(p["work_id"], p["part_key"]) for p in summary["parts"]] == [("hobbes_leviathan", "13")]
    assert summary["parts"][0]["part_label"].startswith("Chapter XIII")
    explored = {e["id"] for e in summary["explored"]}
    assert explored == {"hobbes_leviathan", "social_contract"}  # Stoicism was already explored
    assert summary["kept"] == 1
