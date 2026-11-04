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
from api.db.models import Node, User, UserNodeState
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
    column = UserNodeState.seen_at if body.how == "seen" else UserNodeState.read_at
    statement = insert(UserNodeState).values(
        user_id=user_uuid, node_id=body.node_id, **{column.key: func.now()}
    )
    session.execute(
        statement.on_conflict_do_update(
            index_elements=[UserNodeState.user_id, UserNodeState.node_id],
            set_={column.key: func.coalesce(column, statement.excluded[column.key])},
        )
    )
    session.commit()
