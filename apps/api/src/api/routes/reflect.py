"""Reflect (D-059): today's passage and question, or an idea the reader carried, brought back."""

import uuid
from datetime import UTC, datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.auth import CurrentUserId
from api.config import Settings
from api.connections.reflect import Carried, Choice, choose, load_prompts
from api.db.models import CommonplaceEntry, Edge, Passage, UserNodeState, Work
from api.deps import app_settings, db_session
from api.routes.connections import VERBS
from api.routes.works import api_key

router = APIRouter(tags=["reflect"])

SessionDep = Annotated[Session, Depends(db_session)]
SettingsDep = Annotated[Settings, Depends(app_settings)]

# Asked of an idea the reader carried: test it, don't recite it.
CARRIED_QUESTIONS = ["Does it still hold for you?", "What would change your mind about it?"]


class ReflectPassage(BaseModel):
    work_id: str
    work_title: str
    ref: str
    part_key: str
    excerpt: str  # verbatim from the passage


class ReflectConnection(BaseModel):
    id: str
    source_id: str  # for links to the ideas' pages
    target_id: str
    source: str
    verb: str
    target: str


class Reflection(BaseModel):
    kind: Literal["passage", "carried"]
    why: Literal["carried", "kept", "read", "today"]  # where it was drawn from
    passage: ReflectPassage | None
    question: str | None  # the connection's open question (D-021)
    connection: ReflectConnection | None
    carried: str | None  # the reader's idea to carry, in their words
    carried_at: datetime | None
    questions: list[str]  # for a carried idea


def prompts_path(settings: Settings):
    return settings.content_dir / "reflect" / "prompts.json"


def reflection_of(session: Session, choice: Choice) -> Reflection:
    if choice.carried:
        return Reflection(
            kind="carried",
            why="carried",
            passage=None,
            question=None,
            connection=None,
            carried=choice.carried.body,
            carried_at=choice.carried.kept_at,
            questions=CARRIED_QUESTIONS,
        )
    prompt = choice.prompt
    passage = session.scalars(
        select(Passage).where(Passage.work_id == prompt.work_id, Passage.ref == prompt.ref)
    ).one()
    edge = session.get(Edge, prompt.connection)
    return Reflection(
        kind="passage",
        why=choice.why,
        passage=ReflectPassage(
            work_id=prompt.work_id,
            work_title=session.get(Work, prompt.work_id).title,
            ref=prompt.ref,
            part_key=api_key(passage.part_key),
            excerpt=prompt.excerpt,
        ),
        question=edge.open_question,
        connection=ReflectConnection(
            id=edge.id,
            source_id=edge.source_id,
            target_id=edge.target_id,
            source=edge.source.label,
            verb=VERBS[edge.type],
            target=edge.target.label,
        ),
        carried=None,
        carried_at=None,
        questions=[],
    )


def usable(session: Session, settings: Settings):
    """Prompts whose passage is loaded and whose connection is published with its question."""
    loaded = {(w, r) for w, r in session.execute(select(Passage.work_id, Passage.ref))}
    asking = {
        e.id
        for e in session.scalars(
            select(Edge).where(Edge.status == "published", Edge.open_question.is_not(None))
        )
    }
    return [
        p
        for p in load_prompts(prompts_path(settings))
        if (p.work_id, p.ref) in loaded and p.connection in asking
    ]


def today() -> datetime:
    return datetime.now(UTC)


def not_found() -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, "Nothing to reflect on yet")


@router.get("/reflect", response_model=Reflection)
def reflect(session: SessionDep, settings: SettingsDep) -> Reflection:
    """For anyone: the day's passage and question."""
    choice = choose(usable(session, settings), today=today().date(), seed="everyone")
    if choice is None:
        raise not_found()
    return reflection_of(session, choice)


@router.get("/me/reflect", response_model=Reflection)
def my_reflect(user_id: CurrentUserId, session: SessionDep, settings: SettingsDep) -> Reflection:
    """Drawn from the reader's own reading and commonplace book where possible."""
    user_uuid = uuid.UUID(str(user_id))
    entries = session.scalars(
        select(CommonplaceEntry).where(CommonplaceEntry.user_id == user_uuid)
    ).all()
    kept_works = {
        w
        for (w,) in session.execute(
            select(Passage.work_id).where(
                Passage.id.in_([e.passage_id for e in entries if e.passage_id])
            )
        )
    }
    read_works = set(
        session.scalars(
            select(UserNodeState.node_id).where(
                UserNodeState.user_id == user_uuid, UserNodeState.read_at.is_not(None)
            )
        )
    )
    carried = [
        Carried(str(e.id), e.body, e.created_at)
        for e in entries
        if e.kind == "idea" and e.body and not (e.node_id or e.edge_id)
    ]
    choice = choose(
        usable(session, settings),
        today=today().date(),
        seed=str(user_uuid),
        kept_works=kept_works,
        read_works=read_works,
        carried=carried,
    )
    if choice is None:
        raise not_found()
    return reflection_of(session, choice)
