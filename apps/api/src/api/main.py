"""Application factory.

Run locally with ``uvicorn api.main:app --reload`` from ``apps/api``.
"""

import anthropic
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import __version__
from api.accounts import make_sign_in_remover
from api.auth import make_verifier
from api.config import Settings, get_settings
from api.db.session import make_engine, make_sessionmaker
from api.routes import (
    account,
    commonplace,
    companion,
    connect,
    connections,
    explore,
    health,
    ideas,
    me,
    onboarding,
    progress,
    reflect,
    review,
    sessions,
    threads,
    understand,
    works,
)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="Intentional Learning API", version=__version__)
    app.state.settings = settings
    # Creating the engine doesn't connect; the first query does.
    app.state.sessionmaker = make_sessionmaker(make_engine(settings))
    app.state.token_verifier = make_verifier(settings)  # None until Supabase is configured
    # None until the service-role key is set; then deleting an account also removes the sign-in.
    app.state.sign_in_remover = make_sign_in_remover(settings)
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
    app.include_router(account.router)
    app.include_router(reflect.router)
    app.include_router(progress.router)
    app.include_router(understand.router)
    return app


app = create_app()
