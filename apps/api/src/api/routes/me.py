"""The signed-in reader."""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.accounts import ensure_user
from api.auth import CurrentUserId
from api.db.models import Node, Passage, User, UserNodeState, UserReadingPosition, Work
from api.deps import db_session

router = APIRouter(tags=["me"])


class Me(BaseModel):
    id: uuid.UUID
    display_name: str | None
    created_at: datetime


@router.get("/me", response_model=Me)
def me(user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]) -> Me:
    """The reader's account, created on first sign-in. Holds no email (D-026)."""
    user_uuid = ensure_user(session, user_id)
    session.commit()
    user = session.get(User, user_uuid)
    return Me(id=user.id, display_name=user.display_name, created_at=user.created_at)


class ExploredIn(BaseModel):
    node_id: str
    how: Literal["seen", "read"] = "seen"  # opened its page, or read its text


class Explored(BaseModel):
    """Ideas the reader has explored: the solid nodes on their map (D-005, D-051)."""

    ids: list[str]


@router.get("/me/explored", response_model=Explored)
def explored(user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]) -> Explored:
    ids = session.scalars(
        select(UserNodeState.node_id).where(
            UserNodeState.user_id == uuid.UUID(str(user_id)),
            or_(UserNodeState.seen_at.is_not(None), UserNodeState.read_at.is_not(None)),
        )
    )
    return Explored(ids=sorted(ids))


@router.post("/me/explored", status_code=status.HTTP_204_NO_CONTENT)
def mark_explored(
    body: ExploredIn, user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]
) -> None:
    """Record that the reader has explored an idea. Only for signed-in readers, and only kept
    in their own overlay (D-003); first visits are kept, later ones don't overwrite them."""
    if session.get(Node, body.node_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No idea {body.node_id!r}")
    user_uuid = ensure_user(session, user_id)
    mark(session, user_uuid, body.node_id, body.how)
    session.commit()


def mark(
    session: Session, user_uuid: uuid.UUID, node_id: str, how: Literal["seen", "read"]
) -> None:
    """Upsert the reader's state for an idea, keeping the first visit of each kind."""
    column = UserNodeState.seen_at if how == "seen" else UserNodeState.read_at
    statement = insert(UserNodeState).values(
        user_id=user_uuid, node_id=node_id, **{column.key: func.now()}
    )
    session.execute(
        statement.on_conflict_do_update(
            index_elements=[UserNodeState.user_id, UserNodeState.node_id],
            set_={column.key: func.coalesce(column, statement.excluded[column.key])},
        )
    )


class ReadingIn(BaseModel):
    work_id: str
    part_key: str


class Continue(BaseModel):
    """The part the reader opened most recently: Today's "continue reading" card (5b)."""

    work_id: str
    work_title: str
    part_key: str
    part_label: str | None
    starting_point: str


@router.post("/me/reading", status_code=status.HTTP_204_NO_CONTENT)
def record_reading(
    body: ReadingIn, user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]
) -> None:
    """Record the part the reader just opened. Opening a part also counts as reading the work,
    for their map (D-051). One position per work; the latest visit wins."""
    exists = session.scalar(
        select(Passage.id)
        .where(Passage.work_id == body.work_id, Passage.part_key == body.part_key)
        .limit(1)
    )
    if exists is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such part")
    user_uuid = ensure_user(session, user_id)
    statement = insert(UserReadingPosition).values(
        user_id=user_uuid, work_id=body.work_id, part_key=body.part_key
    )
    session.execute(
        statement.on_conflict_do_update(
            index_elements=[UserReadingPosition.user_id, UserReadingPosition.work_id],
            set_={"part_key": body.part_key, "updated_at": func.now()},
        )
    )
    mark(session, user_uuid, body.work_id, "read")
    session.commit()


@router.get("/me/continue", response_model=Continue | None)
def continue_reading(
    user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]
) -> Continue | None:
    """Where to pick up, or null if the reader hasn't opened anything yet."""
    row = session.execute(
        select(UserReadingPosition, Work.title, Node.starting_point)
        .join(Work, Work.node_id == UserReadingPosition.work_id)
        .join(Node, Node.id == Work.node_id)
        .where(UserReadingPosition.user_id == uuid.UUID(str(user_id)))
        .order_by(UserReadingPosition.updated_at.desc())
        .limit(1)
    ).first()
    if row is None:
        return None
    position, title, starting_point = row
    label = session.scalar(
        select(Passage.part_label)
        .where(Passage.work_id == position.work_id, Passage.part_key == position.part_key)
        .limit(1)
    )
    return Continue(
        work_id=position.work_id,
        work_title=title,
        part_key=position.part_key,
        part_label=label,
        starting_point=starting_point,
    )
