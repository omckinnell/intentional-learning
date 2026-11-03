"""Token counts for one AI request, as the Messages API reports them."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TokenUsage:
    input_tokens: int = 0  # uncached input only
    output_tokens: int = 0
    cache_write_5m_tokens: int = 0
    cache_write_1h_tokens: int = 0
    cache_read_tokens: int = 0

    @property
    def prompt_tokens(self) -> int:
        """The whole prompt: uncached input plus cache writes and reads."""
        return (
            self.input_tokens
            + self.cache_write_5m_tokens
            + self.cache_write_1h_tokens
            + self.cache_read_tokens
        )

    @classmethod
    def from_response_usage(cls, usage: Any) -> "TokenUsage":
        """Read a Messages API ``response.usage``.

        Cache writes are split by duration in ``usage.cache_creation``; if that breakdown is
        missing, all writes are counted at the 5-minute rate, the default duration.
        """

        def count(obj: Any, name: str) -> int:
            return int(getattr(obj, name, None) or 0)

        breakdown = getattr(usage, "cache_creation", None)
        if breakdown is not None:
            write_5m = count(breakdown, "ephemeral_5m_input_tokens")
            write_1h = count(breakdown, "ephemeral_1h_input_tokens")
        else:
            write_5m, write_1h = count(usage, "cache_creation_input_tokens"), 0
        return cls(
            input_tokens=count(usage, "input_tokens"),
            output_tokens=count(usage, "output_tokens"),
            cache_write_5m_tokens=write_5m,
            cache_write_1h_tokens=write_1h,
            cache_read_tokens=count(usage, "cache_read_input_tokens"),
        )
