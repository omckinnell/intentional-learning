"""Reader accounts on our side: an id and nothing else personal (D-026, D-029)."""

import logging
import ssl
import urllib.error
import urllib.request
import uuid
from collections.abc import Callable

import certifi
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import User

log = logging.getLogger(__name__)

# Deletes a reader's sign-in (email) at Supabase; True if it's gone.
SignInRemover = Callable[[str], bool]


def ensure_user(session: Session, user_id: str) -> uuid.UUID:
    """Create the reader's row on first use; the id is their Supabase user id."""
    user_uuid = uuid.UUID(user_id)
    session.execute(insert(User).values(id=user_uuid).on_conflict_do_nothing())
    return user_uuid


def make_sign_in_remover(settings: Settings) -> SignInRemover | None:
    """Removes a reader's sign-in through Supabase's admin API, or None without the key."""
    if not (settings.supabase_url and settings.supabase_service_role_key):
        return None
    base = settings.supabase_url.rstrip("/")
    key = settings.supabase_service_role_key.get_secret_value()
    context = ssl.create_default_context(cafile=certifi.where())

    def remove(user_id: str) -> bool:
        request = urllib.request.Request(
            f"{base}/auth/v1/admin/users/{uuid.UUID(user_id)}",
            method="DELETE",
            headers={"apikey": key, "Authorization": f"Bearer {key}"},
        )
        try:
            with urllib.request.urlopen(request, timeout=10, context=context) as response:
                return response.status < 300
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return True  # already gone
            log.error("couldn't delete sign-in at Supabase: %s", error.code)
            return False
        except OSError as error:
            log.error("couldn't reach Supabase to delete a sign-in: %s", error)
            return False

    return remove
