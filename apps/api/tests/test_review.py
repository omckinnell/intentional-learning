"""The review tool's API (D-016, D-046)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.connections.candidates import Candidate, WorkCandidates, load_candidates, save
from api.db.models import Edge
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token
from tests.test_ingest_load import SPECS, text_of

FOUNDER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"
STRANGER = "00000000-0000-4000-8000-000000000001"

STOIC = Candidate(
    "hobbes_leviathan",
    "critiques",
    "stoicism",
    "Hobbes rejects the Stoic view.",
    "27.21",
    "as the Stoicks of old time maintained",
    judge={
        "verdict": "include",
        "reason": None,
        "rationale": "Explicit.",
        "contested": False,
        "confidence": "high",
    },
)
MEAN = Candidate(
    "hobbes_leviathan",
    "critiques",
    "aristotle_ethics",
    "Hobbes rejects the mean.",
    "15.41",
    "place them in a mediocrity of passions",
    judge={
        "verdict": "reject",
        "reason": "other",
        "rationale": "Unsure.",
        "contested": False,
        "confidence": "low",
    },
)


@pytest.fixture
def queue(session: Session, tmp_path) -> Session:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    save(
        tmp_path,
        WorkCandidates("hobbes_leviathan", "m", "claude-haiku-5-5", "2026-11-03", 1, [STOIC, MEAN]),
    )
    load_candidates(session, tmp_path)
    return session


@pytest.fixture
def client(queue: Session) -> TestClient:
    app = create_app(Settings(reviewers={FOUNDER: "founder"}))
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: queue
    return TestClient(app)


AS_FOUNDER = bearer(token(FOUNDER))


def test_only_reviewers_can_review(client: TestClient):
    assert client.get("/review/next").status_code == 401
    assert client.get("/review/next", headers=bearer(token(STRANGER))).status_code == 403


def test_the_next_item_is_blind_and_links_to_its_passage(client: TestClient):
    body = client.get("/review/next", headers=AS_FOUNDER).json()

    item = body["item"]
    assert body["remaining"] == 2 and body["reviewed"] == 0
    assert item["source"]["label"] and item["target"]["id"] in ("stoicism", "aristotle_ethics")
    assert item["type_meaning"].startswith("the source argues against")
    assert item["evidence_link"]["work_id"] == "hobbes_leviathan"
    assert item["evidence_link"]["part_key"] in ("15", "27")
    assert "judge" not in str(item).lower()  # the judge's view stays hidden until after deciding


def test_including_publishes_and_reveals_the_judge(client: TestClient, queue: Session):
    first = client.get("/review/next", headers=AS_FOUNDER).json()["item"]

    result = client.post(f"/review/{first['id']}", json={"verdict": "include"}, headers=AS_FOUNDER)

    assert result.status_code == 200 and result.json()["judge_verdict"] in ("include", "reject")
    edge = queue.get(Edge, first["id"])
    assert (
        edge.status == "published" and edge.verdict == "include" and edge.reviewed_by == "founder"
    )
    assert client.get("/review/next", headers=AS_FOUNDER).json()["remaining"] == 1


def test_rejecting_records_the_reason_and_leaves_the_queue(client: TestClient, queue: Session):
    first = client.get("/review/next", headers=AS_FOUNDER).json()["item"]

    client.post(
        f"/review/{first['id']}",
        json={"verdict": "reject", "reason": "too obvious"},
        headers=AS_FOUNDER,
    )

    edge = queue.get(Edge, first["id"])
    assert edge.status == "rejected" and edge.reject_reason == "too obvious"
    again = client.post(f"/review/{first['id']}", json={"verdict": "include"}, headers=AS_FOUNDER)
    assert again.status_code == 404  # decided connections aren't re-opened here


def test_skipped_items_come_back_after_the_rest(client: TestClient, queue: Session):
    first = client.get("/review/next", headers=AS_FOUNDER).json()["item"]
    client.post(f"/review/{first['id']}", json={"verdict": "skip"}, headers=AS_FOUNDER)

    after = client.get("/review/next", headers=AS_FOUNDER).json()
    assert after["item"]["id"] != first["id"] and after["remaining"] == 2
    assert queue.get(Edge, first["id"]).status == "proposed"


def test_an_unknown_reason_is_refused(client: TestClient):
    first = client.get("/review/next", headers=AS_FOUNDER).json()["item"]
    response = client.post(
        f"/review/{first['id']}", json={"verdict": "reject", "reason": "boring"}, headers=AS_FOUNDER
    )
    assert response.status_code == 422


def test_an_empty_queue_says_so(client: TestClient, queue: Session):
    for edge in queue.scalars(select(Edge).where(Edge.provenance == "ai")):
        client.post(f"/review/{edge.id}", json={"verdict": "include"}, headers=AS_FOUNDER)
    body = client.get("/review/next", headers=AS_FOUNDER).json()
    assert {k: body[k] for k in ("item", "remaining", "reviewed")} == {
        "item": None,
        "remaining": 0,
        "reviewed": 2,
    }
    # The judge included STOIC and rejected MEAN; the founder included both.
    assert body["agreement"] == {
        "decisions": 2,
        "rate": 0.5,
        "judge_include_human_reject": 0,
        "automation_ready": False,
    }
