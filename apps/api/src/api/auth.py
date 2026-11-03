"""Checking who a request comes from (D-029).

Readers sign in with Supabase Auth in the web app, which sends their access token as
``Authorization: Bearer <token>``. We verify its signature against the project's public keys
(JWKS), its issuer, audience and expiry, and use only its ``sub`` (the Supabase user id).
Supabase keeps the email; our database keeps the id.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Any

import jwt
from fastapi import Depends, Header, HTTPException, Request, status

from api.config import Settings

ALGORITHMS = ["ES256", "RS256"]  # Supabase's asymmetric signing keys
AUDIENCE = "authenticated"


class InvalidToken(Exception):
    pass


@dataclass(frozen=True)
class TokenVerifier:
    """Verifies Supabase access tokens. ``signing_key`` finds the public key for a token."""

    issuer: str
    signing_key: Callable[[str], Any]

    def subject(self, token: str) -> str:
        try:
            claims = jwt.decode(
                token,
                self.signing_key(token),
                algorithms=ALGORITHMS,
                audience=AUDIENCE,
                issuer=self.issuer,
                options={"require": ["exp", "sub"]},
            )
        except jwt.PyJWTError as error:
            raise InvalidToken(str(error)) from error
        return claims["sub"]


def supabase_verifier(supabase_url: str) -> TokenVerifier:
    base = supabase_url.rstrip("/")
    jwks = jwt.PyJWKClient(f"{base}/auth/v1/.well-known/jwks.json", cache_keys=True)
    return TokenVerifier(
        issuer=f"{base}/auth/v1",
        signing_key=lambda token: jwks.get_signing_key_from_jwt(token).key,
    )


def make_verifier(settings: Settings) -> TokenVerifier | None:
    return supabase_verifier(settings.supabase_url) if settings.supabase_url else None


def current_user_id(request: Request, authorization: Annotated[str | None, Header()] = None) -> str:
    """The signed-in reader's id, or 401. Use on endpoints that need an account."""
    verifier: TokenVerifier | None = request.app.state.token_verifier
    if verifier is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Sign-in isn't configured")
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in to do this")
    try:
        return verifier.subject(token)
    except InvalidToken:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Your session has expired") from None


CurrentUserId = Annotated[str, Depends(current_user_id)]
