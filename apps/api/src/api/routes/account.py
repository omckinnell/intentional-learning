"""Your data: export everything, or delete your account (Phase 6a, D-058, PRD §13).

The export is everything our database holds about the reader, as one JSON file. Deleting removes
all of it: the account row, and through it every row of their overlay (D-003). AI usage rows
keep their token counts for cost totals but lose the link to the reader (D-018). If the
service-role key is configured, the sign-in email held by Supabase is removed too.
"""

import json
import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.auth import CurrentUserId
from api.db.models import (
    AiUsage,
    User,
    UserActivityDay,
    UserEdge,
    UserNodeState,
    UserPreference,
    UserReadingPosition,
    UserStartingPoint,
)
from api.deps import db_session
from api.routes.commonplace import entries_of, entry_out

router = APIRouter(prefix="/me", tags=["account"])

SessionDep = Annotated[Session, Depends(db_session)]


def when(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def export_of(session: Session, user_uuid: uuid.UUID) -> dict:
    user = session.get(User, user_uuid)
    preference = session.get(UserPreference, user_uuid)

    def rows(model):
        return session.scalars(select(model).where(model.user_id == user_uuid)).all()

    return {
        "about": "Everything Intentional Learning's database holds about you. Your sign-in "
        "email is held by Supabase, our sign-in service, not in this database.",
        "account": {
            "id": str(user_uuid),
            "created_at": when(user.created_at) if user else None,
        },
        "starting_points": [
            {"starting_point": r.starting_point, "level": r.level} for r in rows(UserStartingPoint)
        ],
        "avoid": sorted(preference.avoid_topics) if preference else [],
        "ideas": [
            {
                "idea": r.node_id,
                "seen_at": when(r.seen_at),
                "read_at": when(r.read_at),
                "saved_at": when(r.saved_at),
                "can_explain_at": when(r.can_explain_at),
                "hidden": r.hidden,
                "pinned": r.pinned,
            }
            for r in rows(UserNodeState)
        ],
        "reading_positions": [
            {"work": r.work_id, "part": r.part_key, "updated_at": when(r.updated_at)}
            for r in rows(UserReadingPosition)
        ],
        "commonplace_book": [
            entry_out(session, e).model_dump(mode="json")
            for e in reversed(entries_of(session, user_uuid))
        ],
        "reading_days": [
            d.isoformat()
            for d in session.scalars(
                select(UserActivityDay.day)
                .where(UserActivityDay.user_id == user_uuid)
                .order_by(UserActivityDay.day)
            )
        ],
        "your_connections": [
            {
                "source": r.source_id,
                "target": r.target_id,
                "note": r.note,
                "created_at": when(r.created_at),
            }
            for r in rows(UserEdge)
        ],
        "ai_usage": [
            {
                "at": when(r.created_at),
                "feature": r.feature,
                "model": r.model,
                "input_tokens": r.input_tokens
                + r.cache_write_5m_tokens
                + r.cache_write_1h_tokens
                + r.cache_read_tokens,
                "output_tokens": r.output_tokens,
                "cost_usd": str(r.cost_usd),
            }
            for r in rows(AiUsage)
        ],
    }


@router.get("/export")
def export(user_id: CurrentUserId, session: SessionDep) -> Response:
    """Everything we hold about the reader, as a JSON file to keep."""
    data = export_of(session, uuid.UUID(str(user_id)))
    return Response(
        json.dumps(data, indent=2, ensure_ascii=False),
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="intentional-learning-data.json"'},
    )


class Deleted(BaseModel):
    sign_in_removed: bool  # False: the email is still with Supabase and needs removing by hand


@router.delete("", response_model=Deleted)
def delete_account(user_id: CurrentUserId, request: Request, session: SessionDep) -> Deleted:
    """Delete the account and everything in it. The page asks the reader to confirm first."""
    user = session.get(User, uuid.UUID(str(user_id)))
    if user is not None:
        session.delete(user)  # the overlay goes with it (ON DELETE CASCADE)
        session.commit()
    remove = request.app.state.sign_in_remover
    return Deleted(sign_in_removed=bool(remove and remove(str(user_id))))
