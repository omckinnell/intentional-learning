"""Reader accounts on our side: an id and nothing else personal (D-026, D-029)."""

import uuid

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.db.models import User


def ensure_user(session: Session, user_id: str) -> uuid.UUID:
    """Create the reader's row on first use; the id is their Supabase user id."""
    user_uuid = uuid.UUID(user_id)
    session.execute(insert(User).values(id=user_uuid).on_conflict_do_nothing())
    return user_uuid
