"""Onboarding: starting points with a level each, and an avoid-list (D-015, D-052)."""

from typing import get_args

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.db.vocab import LEVELS, STARTING_POINTS
from api.deps import db_session
from api.main import create_app
from api.routes.onboarding import Level, StartingPointId
from tests.test_auth import ISSUER, KEY, bearer, token

READER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"


@pytest.fixture
def client(session: Session) -> TestClient:
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_the_choices_match_the_vocabulary():
    assert get_args(StartingPointId) == STARTING_POINTS
    assert get_args(Level) == LEVELS


def test_onboarding_needs_an_account(client: TestClient):
    assert client.get("/me/onboarding").status_code == 401
    assert client.put("/me/onboarding", json={"starting_points": []}).status_code == 401


def test_a_new_reader_has_not_onboarded(client: TestClient):
    assert client.get("/me/onboarding", headers=bearer(token(READER))).json() == {
        "done": False,
        "starting_points": [],
        "avoid": [],
    }


def test_saving_replaces_every_answer(client: TestClient):
    me = bearer(token(READER))
    first = {
        "starting_points": [
            {"starting_point": "war", "level": "intermediate"},
            {"starting_point": "politics"},
        ],
        "avoid": ["money"],
    }
    saved = client.put("/me/onboarding", json=first, headers=me)
    assert saved.status_code == 200
    assert saved.json()["done"] is True

    second = {"starting_points": [{"starting_point": "philosophy", "level": "advanced"}]}
    client.put("/me/onboarding", json=second, headers=me)
    assert client.get("/me/onboarding", headers=me).json() == {
        "done": True,
        "starting_points": [{"starting_point": "philosophy", "level": "advanced"}],
        "avoid": [],
    }


@pytest.mark.parametrize(
    "body",
    [
        {"starting_points": []},
        {"starting_points": [{"starting_point": "war"}, {"starting_point": "war"}]},
        {"starting_points": [{"starting_point": "war"}], "avoid": ["war"]},
        {"starting_points": [{"starting_point": "astrology"}]},
        {"starting_points": [{"starting_point": "war", "level": "expert"}]},
    ],
)
def test_impossible_answers_are_refused(client: TestClient, body: dict):
    response = client.put("/me/onboarding", json=body, headers=bearer(token(READER)))
    assert response.status_code == 422
