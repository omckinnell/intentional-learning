import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from api.config import Settings
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from tests.test_ingest_load import SPECS, text_of

LOADED = ("hobbes_leviathan", "burke_reflections", "gettysburg_address")


@pytest.fixture
def client(session: Session) -> TestClient:
    settings = Settings()
    seed_paper_graph(session, settings.content_dir / "paper-graph")
    for work_id in LOADED:
        load_work(session, SPECS[work_id], text_of(work_id))

    app = create_app(settings)
    app.dependency_overrides[db_session] = lambda: session  # share the rolled-back test session
    return TestClient(app)


def test_list_works_shows_only_works_with_text(client: TestClient):
    works = {w["id"]: w for w in client.get("/works").json()}

    assert set(works) == set(LOADED)
    assert works["hobbes_leviathan"]["passage_count"] == 1371
    assert works["hobbes_leviathan"]["modern_spelling_available"] is True
    assert works["burke_reflections"]["modern_spelling_available"] is False


def test_work_detail_lists_parts_in_reading_order(client: TestClient):
    work = client.get("/works/hobbes_leviathan").json()

    keys = [p["key"] for p in work["parts"]]
    assert keys[0] == "intro" and keys[-1] == "review" and keys[13] == "13"
    assert work["rights"] == "public_domain"
    assert "Chapter.paragraph" in work["citation_scheme"]


def test_part_page_has_passages_and_neighbours(client: TestClient):
    page = client.get("/works/hobbes_leviathan/parts/13").json()

    assert page["total"] == len(page["passages"]) == 14
    assert page["previous_part"]["key"] == "12" and page["next_part"]["key"] == "14"
    line = next(p for p in page["passages"] if p["ref"] == "13.9")
    assert "poore, nasty, brutish" in line["body"]
    assert "poor, nasty, brutish" in line["modern_body"]


def test_single_part_works_use_the_all_key_and_page(client: TestClient):
    first = client.get("/works/burke_reflections/parts/all", params={"limit": 50}).json()
    second = client.get(
        "/works/burke_reflections/parts/all", params={"offset": 50, "limit": 50}
    ).json()

    assert first["total"] == 429
    assert [p["ref"] for p in first["passages"]][:2] == ["1", "2"]
    assert second["passages"][0]["ref"] == "51"
    assert first["previous_part"] is None and first["next_part"] is None
    assert first["passages"][0]["modern_body"] is None


@pytest.mark.parametrize(
    "path", ["/works/not_a_work", "/works/hobbes_leviathan/parts/99", "/works/nope/parts/all"]
)
def test_unknown_work_or_part_is_404(client: TestClient, path: str):
    assert client.get(path).status_code == 404
