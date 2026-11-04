"""Connection cards for the reader (D-049)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from api.config import Settings
from api.connections.candidates import Candidate, WorkCandidates, load_candidates, save
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_ingest_load import SPECS, text_of

JUDGED = {
    "verdict": "include",
    "reason": None,
    "rationale": "Explicit.",
    "contested": False,
    "confidence": "high",
}
STOIC = Candidate(
    "hobbes_leviathan",
    "critiques",
    "stoicism",
    "Hobbes rejects the Stoic view.",
    "27.21",
    "as the Stoicks of old time maintained",
    judge=JUDGED,
)
MEAN = Candidate(
    "hobbes_leviathan",
    "critiques",
    "aristotle_ethics",
    "Hobbes rejects the mean.",
    "15.41",
    "place them in a mediocrity of passions",
    judge={**JUDGED, "verdict": "reject", "reason": "other"},
)


@pytest.fixture
def client(session: Session, tmp_path) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    for work in ("hobbes_leviathan", "thucydides_history"):
        load_work(session, SPECS[work], text_of(work))
    save(
        tmp_path,
        WorkCandidates("hobbes_leviathan", "m", "claude-haiku-5-5", "2026-11-03", 1, [STOIC, MEAN]),
    )
    load_candidates(session, tmp_path, trust_judge=True)
    app = create_app(Settings())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def cards(client: TestClient, part: str | None = None) -> list[dict]:
    params = {"part": part} if part else {}
    return client.get("/works/hobbes_leviathan/connections", params=params).json()


def test_cards_show_published_connections_in_both_directions(client: TestClient):
    found = {(c["source"]["id"], c["verb"], c["target"]["id"]) for c in cards(client)}

    assert ("thucydides_history", "influenced", "hobbes_leviathan") in found  # curated, incoming
    assert ("hobbes_leviathan", "critiques", "stoicism") in found  # judge-published
    assert ("hobbes_leviathan", "critiques", "aristotle_ethics") not in found  # judge-rejected


def test_each_card_says_how_it_was_reviewed(client: TestClient):
    by_target = {c["target"]["id"]: c for c in cards(client)}
    assert by_target["stoicism"]["review"] == "ai_reviewed"
    assert by_target["aristotle_politics"]["review"] == "curated"


def test_evidence_in_the_part_being_read_comes_first_with_a_link(client: TestClient):
    first = cards(client, part="27")[0]

    assert first["target"]["id"] == "stoicism" and first["in_this_part"] is True
    assert first["evidence_link"] == {
        "work_id": "hobbes_leviathan",
        "part_key": "27",
        "ref": "27.21",
    }
    assert not any(c["in_this_part"] for c in cards(client, part="13"))


def test_readable_works_are_marked_so_cards_can_link_to_them(client: TestClient):
    nodes = {c["source"]["id"]: c["source"] for c in cards(client)}
    nodes |= {c["target"]["id"]: c["target"] for c in cards(client)}
    assert nodes["thucydides_history"]["readable"] is True
    assert nodes["stoicism"]["readable"] is False


def test_an_unknown_work_is_404(client: TestClient):
    assert client.get("/works/nope/connections").status_code == 404
