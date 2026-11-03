"""Claude API prices, for logging what each AI request costs (D-030).

Source: https://platform.claude.com/docs/en/about-claude/pricing (checked 2026-11-02).
Standard first-party rates with global routing, in US dollars per million tokens. Batch
discounts and US-only inference (a 1.1x multiplier) aren't modelled because nothing uses them
yet. When prices change, update this table and its date; logged costs keep what they were.
"""

from dataclasses import dataclass
from decimal import Decimal

from api.ai.tokens import TokenUsage

PRICES_CHECKED = "2026-11-02"
MILLION = Decimal(1_000_000)


@dataclass(frozen=True)
class Rates:
    """USD per million tokens."""

    input: Decimal
    cache_write_5m: Decimal
    cache_write_1h: Decimal
    cache_read: Decimal
    output: Decimal


def rates(input_, write_5m, write_1h, read, output) -> Rates:
    return Rates(*(Decimal(v) for v in (input_, write_5m, write_1h, read, output)))


PRICES: dict[str, Rates] = {
    "claude-opus-5-5": rates("4", "5", "8", "0.20", "20"),
    "claude-sonnet-5-5": rates("2", "2.50", "4", "0.10", "10"),
    "claude-haiku-5-5": rates("0.10", "0.125", "0.20", "0.01", "0.50"),
    "claude-fable-5-1": rates("10", "12.50", "20", "0.25", "50"),
    # Where server-side refusal fallbacks may route a declined request (D-033).
    "claude-opus-4-8": rates("5", "6.25", "10", "0.50", "25"),
}

# Claude Haiku 5.5 charges more when a request's whole prompt (uncached input plus cache reads
# and writes) is over 100,000 tokens; the higher rate applies to the entire request.
LONG_PROMPT_THRESHOLD = 100_000
LONG_PROMPT_PRICES: dict[str, Rates] = {
    "claude-haiku-5-5": rates("0.50", "0.625", "1", "0.05", "2.50"),
}


class UnknownModel(ValueError):
    pass


def rates_for(model: str, usage: TokenUsage) -> Rates:
    if model not in PRICES:
        # Guessing a price would make the logs quietly wrong; add the model to the table.
        raise UnknownModel(f"No price for {model!r}; add it to api/ai/pricing.py")
    if model in LONG_PROMPT_PRICES and usage.prompt_tokens > LONG_PROMPT_THRESHOLD:
        return LONG_PROMPT_PRICES[model]
    return PRICES[model]


def cost_usd(model: str, usage: TokenUsage) -> Decimal:
    r = rates_for(model, usage)
    total = (
        usage.input_tokens * r.input
        + usage.cache_write_5m_tokens * r.cache_write_5m
        + usage.cache_write_1h_tokens * r.cache_write_1h
        + usage.cache_read_tokens * r.cache_read
        + usage.output_tokens * r.output
    )
    return (total / MILLION).quantize(Decimal("0.000001"))
