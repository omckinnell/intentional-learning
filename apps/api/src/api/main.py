"""Application factory.

Run locally with ``uvicorn api.main:app --reload`` from ``apps/api``.
"""

import anthropic
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import __version__
from api.auth import make_verifier
from api.config import Settings, get_settings
from api.db.session import make_engine, make_sessionmaker
from api.routes import (
    commonplace,
    companion,
    connect,
    connections,
    explore,
    health,
    ideas,
    me,
    onboarding,
    review,
    sessions,
    threads,
    works,
)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="Intentional Learning API", version=__version__)
    app.state.settings = settings
    # Creating the engine doesn't connect; the first query does.
    app.state.sessionmaker = make_sessionmaker(make_engine(settings))
    app.state.token_verifier = make_verifier(settings)  # None until Supabase is configured
    app.state.anthropic_client = (  # None until a Claude API key is configured
        anthropic.Anthropic(api_key=settings.anthropic_api_key.get_secret_value())
        if settings.anthropic_api_key
        else None
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(works.router)
    app.include_router(me.router)
    app.include_router(onboarding.router)
    app.include_router(companion.router)
    app.include_router(review.router)
    app.include_router(connections.router)
    app.include_router(connect.router)
    app.include_router(ideas.router)
    app.include_router(explore.router)
    app.include_router(commonplace.router)
    app.include_router(threads.router)
    app.include_router(sessions.router)
    return app


app = create_app()
