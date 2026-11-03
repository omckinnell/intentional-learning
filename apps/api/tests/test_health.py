from fastapi.testclient import TestClient

from api import __version__
from api.config import Settings
from api.main import create_app


def test_health_reports_ok_and_version():
    client = TestClient(create_app(Settings(environment="test")))

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": __version__, "environment": "test"}


def test_openapi_schema_includes_health():
    # The generated TypeScript client for web and mobile is built from this schema (D-009).
    schema = TestClient(create_app()).get("/openapi.json").json()

    assert "/health" in schema["paths"]
