"""The signed-in reader."""

import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.auth import CurrentUserId
from api.db.models import User
from api.deps import db_session

router = APIRouter(tags=["me"])


class Me(BaseModel):
    id: uuid.UUID
    display_name: str | None
    created_at: datetime


@router.get("/me", response_model=Me)
def me(user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]) -> Me:
    """The reader's account, created on first sign-in. Holds no email (D-026)."""
    session.execute(insert(User).values(id=uuid.UUID(user_id)).on_conflict_do_nothing())
    session.commit()
    user = session.get(User, uuid.UUID(user_id))
    return Me(id=user.id, display_name=user.display_name, created_at=user.created_at)
