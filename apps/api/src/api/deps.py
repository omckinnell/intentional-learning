"""Shared FastAPI dependencies."""

from collections.abc import Iterator

from fastapi import Request
from sqlalchemy.orm import Session

from api.config import Settings


def app_settings(request: Request) -> Settings:
    """The settings this app instance was created with (lets tests inject their own)."""
    return request.app.state.settings


def db_session(request: Request) -> Iterator[Session]:
    """A database session for one request, closed afterwards. Reads only, for now."""
    with request.app.state.sessionmaker() as session:
        yield session
