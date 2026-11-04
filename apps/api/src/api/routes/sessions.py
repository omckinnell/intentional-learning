"""Reading sessions (Phase 5f, D-057): what the reader did since a session began.

A session itself lives only on the reader's device: a start time and an optional length. Nothing
about it is stored here. At the end the device asks what happened since it began, and the answer
comes from the reader's existing overlay: parts opened, ideas first explored, things kept. It
summarizes what was read, never how long (DESIGN.md).
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import AwareDatetime, BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from api.auth import CurrentUserId
from api.db.models import CommonplaceEntry, Node, Passage, UserNodeState, UserReadingPosition, Work
from api.deps import db_session
from api.routes.works import api_key

router = APIRouter(tags=["sessions"])


class PartRead(BaseModel):
    work_id: str
    work_title: str
    part_key: str
    part_label: str | None


class Explored(BaseModel):
    id: str
    label: str
    type: str


class SessionSummary(BaseModel):
    parts: list[PartRead]  # the last part opened in each work, latest first
    explored: list[Explored]  # ideas explored for the first time
    kept: int  # entries added to the commonplace book


@router.get("/me/session", response_model=SessionSummary)
def session_summary(
    since: Annotated[AwareDatetime, Query(description="when the session began")],
    user_id: CurrentUserId,
    session: Annotated[Session, Depends(db_session)],
) -> SessionSummary:
    user_uuid = uuid.UUID(str(user_id))
    positions = session.execute(
        select(UserReadingPosition, Work.title)
        .join(Work, Work.node_id == UserReadingPosition.work_id)
        .where(UserReadingPosition.user_id == user_uuid, UserReadingPosition.updated_at >= since)
        .order_by(UserReadingPosition.updated_at.desc())
    ).all()
    parts = []
    for position, title in positions:
        label = session.scalar(
            select(Passage.part_label)
            .where(Passage.work_id == position.work_id, Passage.part_key == position.part_key)
            .limit(1)
        )
        parts.append(
            PartRead(
                work_id=position.work_id,
                work_title=title,
                part_key=api_key(position.part_key),
                part_label=label,
            )
        )
    first_seen = func.least(
        func.coalesce(UserNodeState.seen_at, UserNodeState.read_at),
        func.coalesce(UserNodeState.read_at, UserNodeState.seen_at),
    )
    explored = session.execute(
        select(Node.id, Node.label, Node.type)
        .join(UserNodeState, UserNodeState.node_id == Node.id)
        .where(
            UserNodeState.user_id == user_uuid,
            or_(UserNodeState.seen_at.is_not(None), UserNodeState.read_at.is_not(None)),
            first_seen >= since,
        )
        .order_by(first_seen)
    ).all()
    kept = session.scalar(
        select(func.count())
        .select_from(CommonplaceEntry)
        .where(CommonplaceEntry.user_id == user_uuid, CommonplaceEntry.created_at >= since)
    )
    return SessionSummary(
        parts=parts,
        explored=[Explored(id=i, label=label, type=kind) for i, label, kind in explored],
        kept=kept or 0,
    )
