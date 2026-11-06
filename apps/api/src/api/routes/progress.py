"""Your progress (D-066): the map you've lit, milestones, and your reading streak."""

import uuid
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from api.auth import CurrentUserId
from api.config import Settings
from api.db.models import CommonplaceEntry, UserActivityDay, UserNodeState
from api.db.vocab import STARTING_POINTS
from api.deps import app_settings, db_session
from api.progress import map_ideas, milestones, streak
from api.routes.threads import available

router = APIRouter(prefix="/me", tags=["progress"])


class Region(BaseModel):
    starting_point: str
    explored: int
    total: int


class MilestoneOut(BaseModel):
    id: str
    title: str
    how: str
    done: int
    target: int
    earned: bool


class StreakOut(BaseModel):
    current: int
    best: int
    today: bool


class Progress(BaseModel):
    explored: int  # ideas on the map you've opened or read
    total: int  # ideas on the map (every idea with a published connection)
    regions: list[Region]
    streak: StreakOut
    milestones: list[MilestoneOut]


@router.get("/progress", response_model=Progress)
def my_progress(
    user_id: CurrentUserId,
    session: Annotated[Session, Depends(db_session)],
    settings: Annotated[Settings, Depends(app_settings)],
) -> Progress:
    user_uuid = uuid.UUID(str(user_id))
    points, links = map_ideas(session)
    explored = {
        i
        for i in session.scalars(
            select(UserNodeState.node_id).where(
                UserNodeState.user_id == user_uuid,
                or_(UserNodeState.seen_at.is_not(None), UserNodeState.read_at.is_not(None)),
            )
        )
        if i in points
    }
    days = session.scalars(select(UserActivityDay.day).where(UserActivityDay.user_id == user_uuid))
    today = session.scalar(select(func.current_date())) or date.today()
    run = streak(days, today)
    entries = session.execute(
        select(CommonplaceEntry.kind, CommonplaceEntry.body).where(
            CommonplaceEntry.user_id == user_uuid
        )
    ).all()
    threads, _, _, _ = available(session, settings)
    items = milestones(
        explored=explored,
        starting_point=points,
        links=links,
        threads=[t.stops for t in threads],
        total_ideas=len(points),
        kept=len(entries),
        reflections=sum(1 for kind, body in entries if kind in ("question", "note") and body),
        best_streak=run.best,
    )
    return Progress(
        explored=len(explored),
        total=len(points),
        regions=[
            Region(
                starting_point=sp,
                explored=sum(1 for i in explored if points[i] == sp),
                total=sum(1 for p in points.values() if p == sp),
            )
            for sp in STARTING_POINTS
        ],
        streak=StreakOut(current=run.current, best=run.best, today=run.today),
        milestones=[
            MilestoneOut(
                id=m.id,
                title=m.title,
                how=m.how,
                done=min(m.done, m.target),
                target=m.target,
                earned=m.earned,
            )
            for m in items
        ],
    )
