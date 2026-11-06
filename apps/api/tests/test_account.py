"""Your data: export everything, or delete the account (D-058, PRD §13)."""

import urllib.error
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api import accounts
from api.accounts import make_sign_in_remover
from api.auth import TokenVerifier
from api.config import Settings
from api.db.models import AiUsage, CommonplaceEntry, User, UserNodeState
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_auth import ISSUER, KEY, bearer, token
from tests.test_ingest_load import SPECS, text_of

READER = "6f9619ff-8b86-4011-b42d-00c04fc964ff"
SOMEONE_ELSE = "0b7e7c39-3f2a-4b8e-9d55-6c1f8c2b1a10"


@pytest.fixture
def client(session: Session) -> TestClient:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    app = create_app(Settings())
    app.state.token_verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _t: KEY.public_key())
    app.state.sign_in_remover = None
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def fill(client: TestClient, session: Session, who: str = READER) -> None:
    me = bearer(token(who))
    client.put(
        "/me/onboarding",
        json={"starting_points": [{"starting_point": "politics"}], "avoid": ["money"]},
        headers=me,
    )
    client.post("/me/reading", json={"work_id": "hobbes_leviathan", "part_key": "13"}, headers=me)
    client.post("/me/explored", json={"node_id": "stoicism"}, headers=me)
    client.post("/me/commonplace", json={"kind": "note", "body": "Mine"}, headers=me)
    session.add(
        AiUsage(user_id=who, feature="companion", model="m", output_tokens=5, cost_usd=Decimal(1))
    )
    session.flush()


def test_your_data_needs_an_account(client: TestClient):
    assert client.get("/me/export").status_code == 401
    assert client.delete("/me").status_code == 401


def test_the_export_holds_everything_about_the_reader_only(client: TestClient, session: Session):
    fill(client, session)
    fill(client, session, SOMEONE_ELSE)
    response = client.get("/me/export", headers=bearer(token(READER)))
    assert response.status_code == 200
    assert "attachment" in response.headers["content-disposition"]
    data = response.json()
    assert data["account"]["id"] == READER
    assert data["starting_points"] == [{"starting_point": "politics", "level": "beginner"}]
    assert data["avoid"] == ["money"]
    assert {i["idea"] for i in data["ideas"]} == {"hobbes_leviathan", "stoicism"}
    assert data["reading_positions"][0]["part"] == "13"
    assert [e["body"] for e in data["commonplace_book"]] == ["Mine"]
    assert len(data["ai_usage"]) == 1 and data["ai_usage"][0]["output_tokens"] == 5
    assert len(data["reading_days"]) == 1  # the day of the activity above (D-066)
    assert "email" not in response.text.lower().replace("sign-in email", "")


def test_deleting_removes_everything_but_anonymous_cost_totals(
    client: TestClient, session: Session
):
    fill(client, session)
    fill(client, session, SOMEONE_ELSE)
    response = client.delete("/me", headers=bearer(token(READER)))
    assert response.json() == {"sign_in_removed": False}  # no service-role key in tests

    session.expire_all()
    assert session.get(User, READER) is None
    for model in (UserNodeState, CommonplaceEntry):
        owners = set(session.scalars(select(model.user_id)))
        assert str(READER) not in {str(o) for o in owners} and len(owners) == 1
    usage = session.scalars(select(AiUsage.user_id)).all()
    assert len(usage) == 2 and sum(u is None for u in usage) == 1  # kept, unlinked
    assert session.scalar(select(func.count()).select_from(User)) == 1


def test_deleting_also_removes_the_sign_in_when_it_can(client: TestClient, session: Session):
    removed = []
    client.app.state.sign_in_remover = lambda user_id: removed.append(user_id) or True
    response = client.delete("/me", headers=bearer(token(READER)))
    assert response.json() == {"sign_in_removed": True} and removed == [READER]


class FakeResponse:
    status = 204

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def test_the_sign_in_remover_calls_supabase_admin(monkeypatch):
    assert make_sign_in_remover(Settings(supabase_url="https://x.supabase.co")) is None
    settings = Settings(
        supabase_url="https://x.supabase.co/",
        supabase_service_role_key=SecretStr("service-key"),
    )
    calls = []

    def fake_urlopen(request, timeout, context):
        calls.append(request)
        return FakeResponse()

    monkeypatch.setattr(accounts.urllib.request, "urlopen", fake_urlopen)
    assert make_sign_in_remover(settings)(READER) is True
    assert calls[0].full_url == f"https://x.supabase.co/auth/v1/admin/users/{READER}"
    assert calls[0].get_method() == "DELETE"
    assert calls[0].get_header("Authorization") == "Bearer service-key"

    def gone(request, timeout, context):
        raise urllib.error.HTTPError(request.full_url, 404, "not found", {}, None)

    monkeypatch.setattr(accounts.urllib.request, "urlopen", gone)
    assert make_sign_in_remover(settings)(READER) is True

    def down(request, timeout, context):
        raise urllib.error.URLError("no route")

    monkeypatch.setattr(accounts.urllib.request, "urlopen", down)
    assert make_sign_in_remover(settings)(READER) is False
