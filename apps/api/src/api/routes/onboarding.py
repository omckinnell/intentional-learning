"""Onboarding (Phase 5a, D-052): where the reader starts, at what level, and what to steer clear of.

Three answers, kept in the reader's own overlay (D-003):
- one or more of the five starting points (D-015), each with a level;
- an avoid-list of starting points they'd rather never be led into. Suggestions and bridges
  respect it; the library and reader don't, since reading is always open.

Saving replaces all three answers at once, so changing your mind later is the same request.
"""

import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.accounts import ensure_user
from api.auth import CurrentUserId
from api.db.models import UserPreference, UserStartingPoint
from api.db.vocab import STARTING_POINTS
from api.deps import db_session

router = APIRouter(tags=["me"])

SessionDep = Annotated[Session, Depends(db_session)]

StartingPointId = Literal["philosophy", "politics", "war", "money", "revolutions"]
Level = Literal["beginner", "intermediate", "advanced"]


class Choice(BaseModel):
    starting_point: StartingPointId
    level: Level = "beginner"


class Onboarding(BaseModel):
    starting_points: list[Choice] = Field(min_length=1, max_length=5)
    avoid: list[StartingPointId] = []


class OnboardingState(BaseModel):
    done: bool  # False until the reader has picked at least one starting point
    starting_points: list[Choice]
    avoid: list[StartingPointId]


def onboarding_of(session: Session, user_uuid: uuid.UUID) -> OnboardingState:
    rows = session.scalars(select(UserStartingPoint).where(UserStartingPoint.user_id == user_uuid))
    choices = sorted(
        (Choice(starting_point=row.starting_point, level=row.level) for row in rows),
        key=lambda c: STARTING_POINTS.index(c.starting_point),
    )
    preference = session.get(UserPreference, user_uuid)
    return OnboardingState(
        done=bool(choices),
        starting_points=choices,
        avoid=sorted(preference.avoid_topics) if preference else [],
    )


@router.get("/me/onboarding", response_model=OnboardingState)
def get_onboarding(user_id: CurrentUserId, session: SessionDep) -> OnboardingState:
    return onboarding_of(session, uuid.UUID(str(user_id)))


@router.put("/me/onboarding", response_model=OnboardingState)
def put_onboarding(
    body: Onboarding, user_id: CurrentUserId, session: SessionDep
) -> OnboardingState:
    chosen = [c.starting_point for c in body.starting_points]
    if len(set(chosen)) != len(chosen):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Each starting point once")
    if set(body.avoid) & set(chosen):
        # Avoiding somewhere you chose to start makes no sense; the screen doesn't offer it.
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Can't avoid a starting point")

    user_uuid = ensure_user(session, user_id)
    session.execute(delete(UserStartingPoint).where(UserStartingPoint.user_id == user_uuid))
    session.add_all(
        UserStartingPoint(user_id=user_uuid, starting_point=c.starting_point, level=c.level)
        for c in body.starting_points
    )
    avoid = sorted(set(body.avoid))
    statement = insert(UserPreference).values(user_id=user_uuid, avoid_topics=avoid)
    session.execute(
        statement.on_conflict_do_update(
            index_elements=[UserPreference.user_id], set_={"avoid_topics": avoid}
        )
    )
    session.commit()
    return onboarding_of(session, user_uuid)
