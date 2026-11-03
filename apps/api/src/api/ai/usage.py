"""Recording what an AI request used and cost (D-018, D-030).

Every feature that calls a model should call ``record_usage`` with the response's ``usage``.
"""

import uuid

from sqlalchemy.orm import Session

from api.ai.pricing import cost_usd
from api.ai.tokens import TokenUsage
from api.db.models import AiUsage


def record_usage(
    session: Session,
    *,
    feature: str,
    model: str,
    usage: TokenUsage,
    user_id: uuid.UUID | str | None = None,
    latency_ms: int | None = None,
    request_id: str | None = None,
) -> AiUsage:
    """Add a usage row to the session (the caller commits) and return it."""
    row = AiUsage(
        feature=feature,
        model=model,
        user_id=uuid.UUID(str(user_id)) if user_id else None,
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
        cache_write_5m_tokens=usage.cache_write_5m_tokens,
        cache_write_1h_tokens=usage.cache_write_1h_tokens,
        cache_read_tokens=usage.cache_read_tokens,
        cost_usd=cost_usd(model, usage),
        latency_ms=latency_ms,
        request_id=request_id,
    )
    session.add(row)
    return row
