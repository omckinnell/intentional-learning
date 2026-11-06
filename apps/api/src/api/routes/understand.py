"""Understand (D-060): the standing questions, each a seven-part explainer with labelled claims."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import Node, Passage, Work
from api.deps import app_settings, db_session
from api.routes.works import api_key
from api.understand import PARTS, Claim, LibraryLink, StandingQuestion, load_questions

router = APIRouter(prefix="/understand", tags=["understand"])

SessionDep = Annotated[Session, Depends(db_session)]
SettingsDep = Annotated[Settings, Depends(app_settings)]
HEADINGS = dict(PARTS)


class QuestionSummary(BaseModel):
    id: str
    title: str
    starting_point: str
    as_of: date
    review_by: date
    summary: str


class LibraryLinkOut(BaseModel):
    work_id: str
    work_title: str
    ref: str | None
    part_key: str | None  # where the passage is, for a link into the reader
    why: str


class PartOut(BaseModel):
    part: str
    heading: str
    claims: list[Claim]
    library: list[LibraryLinkOut]


class RelatedIdea(BaseModel):
    id: str
    label: str
    type: str


class QuestionDetail(QuestionSummary):
    node_id: str | None
    parts: list[PartOut]
    ideas: list[RelatedIdea]  # ways into the graph, in the order written


def questions(settings: Settings) -> list[StandingQuestion]:
    return load_questions(settings.content_dir / "understand")


def work_titles(session: Session) -> dict[str, str]:
    return {w.node_id: w.title for w in session.scalars(select(Work))}


def library_link(
    session: Session, titles: dict[str, str], item: LibraryLink
) -> LibraryLinkOut | None:
    """A link into the reader, or None when the work or passage isn't loaded here: better
    left out than linking nowhere. Shared with idea primers (D-069)."""
    if item.work_id not in titles:
        return None
    part_key = None
    if item.ref:
        key = session.scalar(
            select(Passage.part_key).where(Passage.work_id == item.work_id, Passage.ref == item.ref)
        )
        if key is None:
            return None
        part_key = api_key(key)
    return LibraryLinkOut(
        work_id=item.work_id,
        work_title=titles[item.work_id],
        ref=item.ref,
        part_key=part_key,
        why=item.why,
    )


def summary_of(q: StandingQuestion) -> QuestionSummary:
    return QuestionSummary(
        id=q.id,
        title=q.title,
        starting_point=q.starting_point,
        as_of=q.as_of,
        review_by=q.review_by,
        summary=q.summary,
    )


@router.get("", response_model=list[QuestionSummary])
def list_questions(settings: SettingsDep) -> list[QuestionSummary]:
    return [summary_of(q) for q in questions(settings)]


@router.get("/{question_id}", response_model=QuestionDetail)
def get_question(question_id: str, session: SessionDep, settings: SettingsDep) -> QuestionDetail:
    q = next((q for q in questions(settings) if q.id == question_id), None)
    if q is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No question {question_id!r}")
    titles = work_titles(session)
    nodes = {n.id: n for n in session.scalars(select(Node).where(Node.id.in_(q.ideas)))}
    return QuestionDetail(
        **summary_of(q).model_dump(),
        node_id=q.node_id,
        ideas=[
            RelatedIdea(id=n.id, label=n.label, type=n.type)
            for n in (nodes.get(i) for i in q.ideas)
            if n is not None
        ],
        parts=[
            PartOut(
                part=p.part,
                heading=HEADINGS[p.part],
                claims=p.claims,
                library=[out for item in p.library if (out := library_link(session, titles, item))],
            )
            for p in q.parts
        ],
    )
