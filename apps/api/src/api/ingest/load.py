"""Write parsed passages and source metadata to the database.

Passages are matched by (work, ref) so a reload keeps the ids of unchanged passages, and with
them any reader's commonplace entries that point at them. Passages whose ref no longer exists
are deleted.
"""

from pathlib import Path

from sqlalchemy import delete, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import Passage, Work
from api.db.session import make_engine, make_sessionmaker
from api.ingest.manifest import WorkSpec
from api.ingest.parse import parse_text


class LoadError(RuntimeError):
    pass


def load_work(session: Session, spec: WorkSpec, text: str) -> int:
    passages = parse_text(text, spec)
    work = session.get(Work, spec.work_id)
    if work is None:
        raise LoadError(f"{spec.work_id}: no works row; run `python -m api.seed.paper_graph` first")

    # The paper-graph seed owns title, date, edition and rights; ingestion owns the rest.
    work.author = spec.author
    work.translator = spec.translator
    work.source_url = spec.source.url
    work.citation_scheme = spec.citation_scheme
    work.text_notes = spec.notes

    # Move existing seq values out of the way so re-numbering can't trip the (work_id, seq)
    # unique constraint halfway through the upsert.
    session.execute(update(Passage).where(Passage.work_id == spec.work_id).values(seq=-Passage.seq))
    rows = [
        {
            "work_id": spec.work_id,
            "ref": p.ref,
            "seq": p.seq,
            "section": p.section,
            "part_key": p.part_key,
            "part_label": p.part_label,
            "body": p.body,
        }
        for p in passages
    ]
    stmt = insert(Passage).values(rows)
    updated = ("seq", "section", "part_key", "part_label", "body")
    session.execute(
        stmt.on_conflict_do_update(
            index_elements=["work_id", "ref"],
            set_={col: stmt.excluded[col] for col in updated},
        )
    )
    session.execute(
        delete(Passage).where(
            Passage.work_id == spec.work_id, Passage.ref.not_in([p.ref for p in passages])
        )
    )
    return len(passages)


def load_works(settings: Settings, works: list[WorkSpec], directory: Path) -> dict[str, int]:
    engine = make_engine(settings)
    counts: dict[str, int] = {}
    try:
        with make_sessionmaker(engine).begin() as session:
            for spec in works:
                text = (directory / spec.filename).read_text(encoding="utf-8")
                counts[spec.work_id] = load_work(session, spec, text)
    finally:
        engine.dispose()
    return counts
