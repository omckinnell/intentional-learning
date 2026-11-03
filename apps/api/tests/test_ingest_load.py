from dataclasses import replace

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import Passage, Work
from api.ingest.load import LoadError, load_work
from api.ingest.manifest import load_manifest
from api.seed.paper_graph import seed_paper_graph

CONTENT = Settings().content_dir
SPECS = {w.work_id: w for w in load_manifest(CONTENT / "texts" / "manifest.json")}


def text_of(work_id: str) -> str:
    return (CONTENT / "texts" / SPECS[work_id].filename).read_text(encoding="utf-8")


@pytest.fixture
def seeded(session: Session) -> Session:
    seed_paper_graph(session, CONTENT / "paper-graph")
    return session


def passage_ids(session: Session, work_id: str) -> dict[str, int]:
    rows = session.execute(select(Passage.ref, Passage.id).where(Passage.work_id == work_id))
    return dict(rows.all())


def test_load_writes_passages_and_source_metadata(seeded: Session):
    count = load_work(seeded, SPECS["marcus_meditations"], text_of("marcus_meditations"))

    work = seeded.get(Work, "marcus_meditations")
    stored = seeded.scalar(
        select(func.count()).select_from(Passage).where(Passage.work_id == "marcus_meditations")
    )
    assert count == stored == 487
    assert work.translator == "George Long"
    assert work.source_url.endswith("/6920")
    assert "Book.section" in work.citation_scheme


def test_reload_keeps_passage_ids(seeded: Session):
    spec, text = SPECS["marcus_meditations"], text_of("marcus_meditations")
    load_work(seeded, spec, text)
    before = passage_ids(seeded, "marcus_meditations")

    load_work(seeded, spec, text)

    assert passage_ids(seeded, "marcus_meditations") == before


def test_reload_removes_passages_that_no_longer_exist(seeded: Session):
    spec = SPECS["epictetus_enchiridion"]
    load_work(seeded, spec, text_of("epictetus_enchiridion"))

    load_work(seeded, spec, "I.\n\nOf things some are in our power.\n")

    assert list(passage_ids(seeded, "epictetus_enchiridion")) == ["1"]


def test_load_needs_the_work_seeded_first(session: Session):
    unknown = replace(SPECS["gettysburg_address"], work_id="not_a_work")
    with pytest.raises(LoadError, match="no works row"):
        load_work(session, unknown, "Text.\n")
