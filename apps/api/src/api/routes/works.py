"""Reading endpoints: the library of works, a work's parts, one part's passages, and a
reviewed orientation to read before a part (D-038).

A reader moves through a work one part (book or chapter) at a time, with explicit previous and
next links rather than an endless scroll. Long parts are paged with offset/limit.
"""

from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.companion.answer import Block
from api.config import Settings
from api.db.models import LevelledSummary, Node, Passage, Work
from api.deps import app_settings, db_session
from api.steps.chunk import chunk
from api.steps.store import load as load_steps
from api.texts.spelling import spelling_list

router = APIRouter(prefix="/works", tags=["works"])

# A work with a single part stores part_key "" ; URLs use this placeholder instead.
WHOLE_WORK_KEY = "all"


def api_key(part_key: str) -> str:
    return part_key or WHOLE_WORK_KEY


def db_key(key: str) -> str:
    return "" if key == WHOLE_WORK_KEY else key


class WorkSummary(BaseModel):
    id: str
    title: str
    author: str | None
    translator: str | None
    date_label: str | None
    starting_point: str
    passage_count: int
    modern_spelling_available: bool


class PartSummary(BaseModel):
    key: str
    label: str | None
    passage_count: int
    first_ref: str


class WorkDetail(WorkSummary):
    edition: str | None
    rights: str
    source_url: str | None
    citation_scheme: str | None
    text_notes: str | None
    parts: list[PartSummary]


class PassageOut(BaseModel):
    ref: str
    seq: int
    section: str | None
    body: str
    # Present only when the work has a modern-spelling list (D-028); display only, never quoted.
    modern_body: str | None = None


class PartLink(BaseModel):
    key: str
    label: str | None


class EvidenceLinkOut(BaseModel):
    """Where a quoted passage is in the reader."""

    work_id: str
    part_key: str
    ref: str


class PartPage(BaseModel):
    work_id: str
    work_title: str
    citation_scheme: str | None
    part: PartLink
    passages: list[PassageOut]
    total: int
    offset: int
    limit: int
    previous_part: PartLink | None
    next_part: PartLink | None
    modern_spelling_available: bool


Level = Literal["beginner", "intermediate", "advanced"]


class PartSummaryOut(BaseModel):
    """An orientation to read before the part: quotes, interpretation and labelled background."""

    work_id: str
    part: PartLink
    level: Level
    blocks: list[Block]
    levels_available: list[Level]
    model: str
    generated_on: date


SessionDep = Annotated[Session, Depends(db_session)]
SettingsDep = Annotated[Settings, Depends(app_settings)]


def spelling_dir(settings: Settings):
    return settings.content_dir / "texts" / "modern-spelling"


def parts_of(session: Session, work_id: str) -> list[PartSummary]:
    first_seq = func.min(Passage.seq)
    rows = session.execute(
        select(Passage.part_key, Passage.part_label, func.count(), first_seq)
        .where(Passage.work_id == work_id)
        .group_by(Passage.part_key, Passage.part_label)
        .order_by(first_seq)
    ).all()
    first_refs = dict(
        session.execute(
            select(Passage.seq, Passage.ref).where(
                Passage.work_id == work_id, Passage.seq.in_([r[3] for r in rows])
            )
        ).all()
    )
    return [
        PartSummary(key=api_key(key), label=label, passage_count=count, first_ref=first_refs[seq])
        for key, label, count, seq in rows
    ]


def summary_fields(work: Work, node: Node, passage_count: int, settings: Settings) -> dict:
    return {
        "id": work.node_id,
        "title": work.title,
        "author": work.author,
        "translator": work.translator,
        "date_label": node.date_label,
        "starting_point": node.starting_point,
        "passage_count": passage_count,
        "modern_spelling_available": spelling_list(spelling_dir(settings), work.node_id)
        is not None,
    }


@router.get("", response_model=list[WorkSummary])
def list_works(session: SessionDep, settings: SettingsDep) -> list[WorkSummary]:
    """Works that have text to read, in a stable order."""
    rows = session.execute(
        select(Work, Node, func.count(Passage.id))
        .join(Node, Node.id == Work.node_id)
        .join(Passage, Passage.work_id == Work.node_id)
        .group_by(Work.node_id, Node.id)
        .order_by(Work.title)
    ).all()
    return [WorkSummary(**summary_fields(w, n, c, settings)) for w, n, c in rows]


def get_work(session: Session, work_id: str) -> tuple[Work, Node]:
    row = session.execute(
        select(Work, Node).join(Node, Node.id == Work.node_id).where(Work.node_id == work_id)
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail=f"No work {work_id!r}")
    return row.tuple()


@router.get("/{work_id}", response_model=WorkDetail)
def work_detail(work_id: str, session: SessionDep, settings: SettingsDep) -> WorkDetail:
    work, node = get_work(session, work_id)
    parts = parts_of(session, work_id)
    return WorkDetail(
        **summary_fields(work, node, sum(p.passage_count for p in parts), settings),
        edition=work.edition,
        rights=work.rights,
        source_url=work.source_url,
        citation_scheme=work.citation_scheme,
        text_notes=work.text_notes,
        parts=parts,
    )


@router.get("/{work_id}/parts/{part_key}", response_model=PartPage)
def part_page(
    work_id: str,
    part_key: str,
    session: SessionDep,
    settings: SettingsDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 60,
) -> PartPage:
    work, _ = get_work(session, work_id)
    parts = parts_of(session, work_id)
    index = next((i for i, p in enumerate(parts) if p.key == part_key), None)
    if index is None:
        raise HTTPException(status_code=404, detail=f"No part {part_key!r} in {work_id!r}")
    part = parts[index]

    passages = session.scalars(
        select(Passage)
        .where(Passage.work_id == work_id, Passage.part_key == db_key(part_key))
        .order_by(Passage.seq)
        .offset(offset)
        .limit(limit)
    ).all()
    spelling = spelling_list(spelling_dir(settings), work_id)

    def link(i: int) -> PartLink | None:
        return PartLink(key=parts[i].key, label=parts[i].label) if 0 <= i < len(parts) else None

    return PartPage(
        work_id=work_id,
        work_title=work.title,
        citation_scheme=work.citation_scheme,
        part=PartLink(key=part.key, label=part.label),
        passages=[
            PassageOut(
                ref=p.ref,
                seq=p.seq,
                section=p.section,
                body=p.body,
                modern_body=spelling.modernize(p.body) if spelling else None,
            )
            for p in passages
        ],
        total=part.passage_count,
        offset=offset,
        limit=limit,
        previous_part=link(index - 1),
        next_part=link(index + 1),
        modern_spelling_available=spelling is not None,
    )


@router.get("/{work_id}/parts/{part_key}/summary", response_model=PartSummaryOut)
def part_summary(
    work_id: str, part_key: str, session: SessionDep, level: Level = "beginner"
) -> PartSummaryOut:
    get_work(session, work_id)
    part = next((p for p in parts_of(session, work_id) if p.key == part_key), None)
    if part is None:
        raise HTTPException(status_code=404, detail=f"No part {part_key!r} in {work_id!r}")
    rows = {
        row.level: row
        for row in session.scalars(
            select(LevelledSummary).where(
                LevelledSummary.work_id == work_id, LevelledSummary.part_key == db_key(part_key)
            )
        )
    }
    if level not in rows:
        # Not generated yet, still in review, or held back by its checks.
        raise HTTPException(status_code=404, detail="No reviewed summary for this part yet")
    row = rows[level]
    return PartSummaryOut(
        work_id=work_id,
        part=PartLink(key=part.key, label=part.label),
        level=level,
        blocks=row.blocks,
        levels_available=[lvl for lvl in ("beginner", "intermediate", "advanced") if lvl in rows],
        model=row.model,
        generated_on=row.generated_on,
    )


class StepPage(BaseModel):
    """One step of a part (D-064): a few passages, and the guide's short note on them."""

    work_id: str
    work_title: str
    citation_scheme: str | None
    part: PartLink
    index: int  # 0-based
    total: int  # steps in this part
    passages: list[PassageOut]
    note: str | None  # the guide's words; None if not written yet or held back by its checks
    note_model: str | None
    previous_part: PartLink | None
    next_part: PartLink | None
    modern_spelling_available: bool


def part_steps(
    session: Session, settings: Settings, work_id: str, part_key: str
) -> tuple[list[list[str]], list[str | None], str | None]:
    """The part's steps as lists of refs, each step's note, and the model that wrote them.
    Stored steps are used when the work has them; otherwise the part is cut live, unnoted."""
    stored = load_steps(settings.content_dir / "steps", work_id)
    if stored and db_key(part_key) in stored.parts:
        steps = stored.parts[db_key(part_key)]
        return [s.refs for s in steps], [s.shown for s in steps], stored.model
    rows = session.execute(
        select(Passage.ref, Passage.body)
        .where(Passage.work_id == work_id, Passage.part_key == db_key(part_key))
        .order_by(Passage.seq)
    ).all()
    groups = chunk([(r, b) for r, b in rows])
    return groups, [None] * len(groups), None


class StepAt(BaseModel):
    index: int


@router.get("/{work_id}/parts/{part_key}/steps", response_model=StepAt)
def step_at(
    work_id: str,
    part_key: str,
    session: SessionDep,
    settings: SettingsDep,
    ref: Annotated[str, Query(description="a passage's citation")],
) -> StepAt:
    """Which step holds a passage, so links to a passage open the right step."""
    get_work(session, work_id)
    groups, _, _ = part_steps(session, settings, work_id, part_key)
    index = next((i for i, refs in enumerate(groups) if ref in refs), None)
    if index is None:
        raise HTTPException(status_code=404, detail=f"No passage {ref!r} in this part")
    return StepAt(index=index)


@router.get("/{work_id}/parts/{part_key}/steps/{index}", response_model=StepPage)
def step_page(
    work_id: str, part_key: str, index: int, session: SessionDep, settings: SettingsDep
) -> StepPage:
    work, _ = get_work(session, work_id)
    parts = parts_of(session, work_id)
    at = next((i for i, p in enumerate(parts) if p.key == part_key), None)
    if at is None:
        raise HTTPException(status_code=404, detail=f"No part {part_key!r} in {work_id!r}")
    groups, notes, model = part_steps(session, settings, work_id, part_key)
    if not 0 <= index < len(groups):
        raise HTTPException(status_code=404, detail=f"No step {index} in this part")
    refs = groups[index]
    rows = {
        p.ref: p
        for p in session.scalars(
            select(Passage).where(Passage.work_id == work_id, Passage.ref.in_(refs))
        )
    }
    spelling = spelling_list(spelling_dir(settings), work_id)

    def link(i: int) -> PartLink | None:
        return PartLink(key=parts[i].key, label=parts[i].label) if 0 <= i < len(parts) else None

    return StepPage(
        work_id=work_id,
        work_title=work.title,
        citation_scheme=work.citation_scheme,
        part=PartLink(key=parts[at].key, label=parts[at].label),
        index=index,
        total=len(groups),
        passages=[
            PassageOut(
                ref=p.ref,
                seq=p.seq,
                section=p.section,
                body=p.body,
                modern_body=spelling.modernize(p.body) if spelling else None,
            )
            for p in (rows[r] for r in refs if r in rows)
        ],
        note=notes[index],
        note_model=model if notes[index] else None,
        previous_part=link(at - 1),
        next_part=link(at + 1),
        modern_spelling_available=spelling is not None,
    )
