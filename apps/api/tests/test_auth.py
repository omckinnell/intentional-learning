"""Sign-in: tokens are signed locally with a throwaway key standing in for Supabase's."""

import time
import uuid

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient
from sqlalchemy import func, inspect, select
from sqlalchemy.orm import Session

from api.auth import TokenVerifier
from api.config import Settings
from api.db.models import User
from api.deps import db_session
from api.main import create_app

ISSUER = "https://test-project.supabase.co/auth/v1"
KEY = ec.generate_private_key(ec.SECP256R1())
OTHER_KEY = ec.generate_private_key(ec.SECP256R1())


def token(sub: str | None = None, *, key=KEY, **overrides) -> str:
    now = int(time.time())
    claims = {
        "sub": sub or str(uuid.uuid4()),
        "aud": "authenticated",
        "iss": ISSUER,
        "iat": now,
        "exp": now + 3600,
        "email": "reader@example.org",  # Supabase includes it; we must not store it
    } | overrides
    return jwt.encode(claims, key, algorithm="ES256")


def make_client(session: Session, verifier: TokenVerifier | None) -> TestClient:
    app = create_app(Settings())
    app.state.token_verifier = verifier
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


@pytest.fixture
def client(session: Session) -> TestClient:
    verifier = TokenVerifier(issuer=ISSUER, signing_key=lambda _token: KEY.public_key())
    return make_client(session, verifier)


def bearer(value: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {value}"}


def test_first_sign_in_creates_the_account_once(client: TestClient, session: Session):
    user_id = str(uuid.uuid4())

    first = client.get("/me", headers=bearer(token(user_id)))
    second = client.get("/me", headers=bearer(token(user_id)))

    assert first.status_code == second.status_code == 200
    assert first.json()["id"] == second.json()["id"] == user_id
    count = session.scalar(
        select(func.count()).select_from(User).where(User.id == uuid.UUID(user_id))
    )
    assert count == 1


def test_no_email_is_stored(session: Session):
    columns = {c["name"] for c in inspect(session.connection()).get_columns("users")}
    assert not any("email" in name for name in columns)


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Basic abc"},
        bearer("not-a-jwt"),
        bearer(token(exp=int(time.time()) - 10)),  # expired
        bearer(token(aud="someone-else")),
        bearer(token(iss="https://evil.example/auth/v1")),
        bearer(token(key=OTHER_KEY)),  # signed by a key that isn't the project's
    ],
    ids=["missing", "wrong-scheme", "garbage", "expired", "audience", "issuer", "signature"],
)
def test_bad_or_missing_tokens_are_rejected(client: TestClient, headers: dict):
    assert client.get("/me", headers=headers).status_code == 401


def test_unreachable_keys_are_503_not_an_expired_session(session: Session):
    def unreachable(_token: str):
        raise jwt.PyJWKClientConnectionError("certificate verify failed")

    client = make_client(session, TokenVerifier(issuer=ISSUER, signing_key=unreachable))

    response = client.get("/me", headers=bearer(token()))

    assert response.status_code == 503
    assert "expired" not in response.json()["detail"]


def test_sign_in_not_configured_is_503(session: Session):
    client = make_client(session, verifier=None)
    assert client.get("/me", headers=bearer(token())).status_code == 503


def test_reading_needs_no_account(client: TestClient):
    # The library is open to everyone; only saving things will need sign-in.
    assert client.get("/works").status_code == 200
