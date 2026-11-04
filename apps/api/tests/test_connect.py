"""Connect two ideas (D-050): paths through the published graph, and a grounded explanation."""

import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.connections.connect import CONNECT_PROMPT
from api.connections.paths import Link, find_paths
from api.db.models import AiUsage
from api.deps import db_session
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token


def link(i, a, b, ai=False):
    return Link(f"E{i}", a, b, ai)


# --- Paths ------------------------------------------------------------------------------------


def test_paths_run_both_ways_shortest_first_and_curated_before_ai():
    links = [
        link(1, "a", "b"),
        link(2, "c", "b"),  # walked against its direction
        link(3, "a", "x", ai=True),
        link(4, "x", "c", ai=True),
        link(5, "a", "y"),
        link(6, "y", "c"),
    ]
    paths = find_paths(links, "a", "c")

    assert [[step.edge_id for step in p] for p in paths] == [
        ["E1", "E2"],
        ["E5", "E6"],
        ["E3", "E4"],
    ]


def test_no_path_within_three_steps_is_no_path():
    chain = [link(i, str(i), str(i + 1)) for i in range(5)]  # 0-1-2-3-4-5
    assert find_paths(chain, "0", "3") and not find_paths(chain, "0", "4")
    assert find_paths(chain, "0", "0") == []


def test_paths_never_revisit_an_idea():
    links = [link(1, "a", "b"), link(2, "b", "a"), link(3, "b", "c")]
    assert all(
        len({s.source_id for s in p} | {s.target_id for s in p}) == len(p) + 1
        for p in find_paths(links, "a", "c")
    )


# --- The endpoints ------------------------------------------------------------------------------


class ScriptedGuide:
    def __init__(self, payload: dict):
        self.payload = payload
        self.requests: list[dict] = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.requests.append(kwargs)
        return SimpleNamespace(
            model=kwargs["model"],
            stop_reason="end_turn",
            content=[SimpleNamespace(type="text", text=json.dumps(self.payload))],
            usage=SimpleNamespace(
                input_tokens=1500,
                output_tokens=300,
                cache_read_input_tokens=0,
                cache_creation_input_tokens=0,
                cache_creation=None,
            ),
            _request_id="req_connect",
        )


@pytest.fixture
def graph(session: Session) -> Session:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    return session


def client_for(session: Session, guide: ScriptedGuide | None) -> TestClient:
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.state.anthropic_client = guide
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_ideas_lists_only_connected_ones(graph: Session):
    ideas = {i["id"] for i in client_for(graph, None).get("/ideas").json()}
    assert {"hobbes_leviathan", "stoicism"} <= ideas


def test_connect_returns_paths_as_cards_in_order(graph: Session):
    body = (
        client_for(graph, None)
        .get("/connect", params={"start": "epictetus_enchiridion", "end": "cbt"})
        .json()
    )

    first = body["paths"][0]
    assert body["start"]["id"] == "epictetus_enchiridion" and len(first) == 1
    assert (first[0]["source"]["id"], first[0]["verb"], first[0]["target"]["id"]) == (
        "epictetus_enchiridion",
        "influenced",
        "cbt",
    )


def test_unconnected_ideas_are_explained_honestly_and_for_free(graph: Session):
    guide = ScriptedGuide({"explanation": "x", "uses": []})
    body = (
        client_for(graph, guide)
        .post(
            "/connect/explain",
            json={"start": "gettysburg_address", "end": "stoicism"},
            headers=bearer(token()),
        )
        .json()
    )

    assert body["paths"] == [] and body["explanation"] is None
    assert guide.requests == []  # no model call


def test_the_explanation_uses_only_connections_on_the_paths(graph: Session):
    guide = ScriptedGuide({"explanation": "Epictetus shaped CBT.", "uses": ["E80", "E999"]})
    client = client_for(graph, guide)

    body = client.post(
        "/connect/explain",
        json={"start": "epictetus_enchiridion", "end": "cbt"},
        headers=bearer(token()),
    ).json()

    assert body["explanation"] == "Epictetus shaped CBT."
    assert body["uses"] == ["E80"]  # E999 isn't on a path, so it's dropped
    message = guide.requests[0]["messages"][0]["content"]
    assert '<step id="E80">' in message and guide.requests[0]["system"] == CONNECT_PROMPT
    assert graph.scalars(select(AiUsage)).one().feature == "connections"


def test_explaining_needs_an_account_but_paths_dont(graph: Session):
    client = client_for(graph, ScriptedGuide({"explanation": "x", "uses": []}))
    pair = {"start": "epictetus_enchiridion", "end": "cbt"}
    assert client.post("/connect/explain", json=pair).status_code == 401
    assert client.get("/connect", params=pair).status_code == 200


def test_the_same_idea_twice_or_an_unknown_idea_is_refused(graph: Session):
    client = client_for(graph, None)
    assert client.get("/connect", params={"start": "cbt", "end": "cbt"}).status_code == 422
    assert client.get("/connect", params={"start": "cbt", "end": "nope"}).status_code == 404
