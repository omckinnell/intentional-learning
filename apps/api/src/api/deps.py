"""Shared FastAPI dependencies."""

from fastapi import Request

from api.config import Settings


def app_settings(request: Request) -> Settings:
    """The settings this app instance was created with (lets tests inject their own)."""
    return request.app.state.settings
