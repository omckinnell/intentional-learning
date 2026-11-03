from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from api import __version__
from api.config import Settings
from api.deps import app_settings

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str


@router.get("/health", response_model=HealthResponse)
def health(settings: Annotated[Settings, Depends(app_settings)]) -> HealthResponse:
    """Liveness check for local development, CI and hosting."""
    return HealthResponse(status="ok", version=__version__, environment=settings.environment)
