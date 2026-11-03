from datetime import UTC, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.ai.pricing import PRICES, UnknownModel, cost_usd
from api.ai.report import build_report, format_report
from api.ai.tokens import TokenUsage
from api.ai.usage import record_usage
from api.db.models import AiUsage, User
from api.db.vocab import AI_FEATURES

MILLION = 1_000_000


def test_cost_adds_each_token_type_at_its_rate():
    usage = TokenUsage(
        input_tokens=MILLION,
        output_tokens=MILLION,
        cache_write_5m_tokens=MILLION,
        cache_write_1h_tokens=MILLION,
        cache_read_tokens=MILLION,
    )
    # Claude Opus 5.5: $4 input + $20 output + $5 and $8 cache writes + $0.20 cache reads
    assert cost_usd("claude-opus-5-5", usage) == Decimal("37.200000")


def test_small_request_cost_is_exact():
    usage = TokenUsage(input_tokens=1200, output_tokens=350, cache_read_tokens=8000)
    # Sonnet 5.5: 1200 × $2 + 350 × $10 + 8000 × $0.10, per million
    assert cost_usd("claude-sonnet-5-5", usage) == Decimal("0.006700")


def test_haiku_long_prompts_cost_more_for_the_whole_request():
    short = TokenUsage(input_tokens=60_000, cache_read_tokens=40_000, output_tokens=1000)
    long = TokenUsage(input_tokens=60_000, cache_read_tokens=40_001, output_tokens=1000)

    assert cost_usd("claude-haiku-5-5", short) == Decimal("0.006900")  # 100,000 tokens: base
    assert cost_usd("claude-haiku-5-5", long) == Decimal("0.034500")  # over 100,000: higher


def test_unknown_models_are_refused_not_guessed():
    with pytest.raises(UnknownModel):
        cost_usd("claude-made-up-9", TokenUsage(input_tokens=10))


def test_every_priced_rate_is_positive():
    for model, rates in PRICES.items():
        assert all(value > 0 for value in vars(rates).values()), model


def test_reads_the_messages_api_usage_shape():
    usage = SimpleNamespace(
        input_tokens=50,
        output_tokens=400,
        cache_read_input_tokens=9000,
        cache_creation_input_tokens=1500,
        cache_creation=SimpleNamespace(
            ephemeral_5m_input_tokens=1000, ephemeral_1h_input_tokens=500
        ),
    )

    tokens = TokenUsage.from_response_usage(usage)

    assert tokens == TokenUsage(50, 400, 1000, 500, 9000)


def test_without_a_breakdown_cache_writes_count_as_five_minute():
    usage = SimpleNamespace(input_tokens=5, output_tokens=6, cache_creation_input_tokens=700)

    assert TokenUsage.from_response_usage(usage).cache_write_5m_tokens == 700


def test_record_usage_stores_tokens_and_cost(session: Session):
    user = User()
    session.add(user)
    session.flush()

    row = record_usage(
        session,
        feature="companion",
        model="claude-opus-5-5",
        usage=TokenUsage(input_tokens=2000, output_tokens=500),
        user_id=user.id,
        latency_ms=1800,
    )
    session.flush()

    stored = session.get(AiUsage, row.id)
    assert stored.cost_usd == Decimal("0.018000")
    assert stored.user_id == user.id


def test_unknown_feature_is_rejected_by_the_database(session: Session):
    record_usage(session, feature="horoscopes", model="claude-opus-5-5", usage=TokenUsage())
    with pytest.raises(IntegrityError):
        session.flush()


def test_report_totals_by_feature_and_reader(session: Session):
    readers = [User(), User()]
    session.add_all(readers)
    session.flush()
    for reader in readers:
        record_usage(
            session,
            feature="companion",
            model="claude-opus-5-5",
            usage=TokenUsage(input_tokens=10_000, output_tokens=1000),
            user_id=reader.id,
        )
    record_usage(
        session,
        feature="connection_judge",
        model="claude-haiku-5-5",
        usage=TokenUsage(input_tokens=5000, output_tokens=200),
    )
    session.flush()

    report = build_report(session, since=datetime.now(UTC) - timedelta(days=1))

    by_feature = {line.feature: line for line in report.lines}
    assert by_feature["companion"].requests == 2
    assert by_feature["companion"].cost_usd == Decimal("0.120000")  # 2 × (0.04 + 0.02)
    assert report.readers == 2 and report.cost_per_reader_usd == Decimal("0.0600")
    assert "Total: $0.1206" in format_report(report)


def test_features_cover_the_planned_ai_uses():
    assert {"companion", "connections", "guide", "connection_judge"} <= set(AI_FEATURES)
