"""Server-side refusal fallbacks (D-033, D-034).

If a safety classifier declines a request, the API can retry it on Anthropic's recommended
model. Not every model has one: sending ``fallbacks`` to Haiku 5.5 does nothing, and a list of
fallback models there is a 400.
"""

from typing import Any

FALLBACK_BETA = "server-side-fallback-2026-07-01"
NO_SERVER_FALLBACK = {"claude-haiku-5-5"}


def fallback_options(model: str) -> dict[str, Any]:
    """Extra keyword arguments for ``client.beta.messages.create``."""
    if model in NO_SERVER_FALLBACK:
        return {}
    return {"betas": [FALLBACK_BETA], "fallbacks": "default"}
