"""What AI has cost, by feature and per reader (D-018).

Usage, from apps/api:
    .venv/bin/python -m api.ai.report [--days 30]
"""

import argparse
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import AiUsage
from api.db.session import make_engine, make_sessionmaker


@dataclass(frozen=True)
class FeatureLine:
    feature: str
    model: str
    requests: int
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cost_usd: Decimal


@dataclass(frozen=True)
class UsageReport:
    since: datetime
    lines: list[FeatureLine]
    total_cost_usd: Decimal
    readers: int  # distinct signed-in readers with any usage
    cost_per_reader_usd: Decimal | None  # signed-in usage only


def build_report(session: Session, since: datetime) -> UsageReport:
    recent = AiUsage.created_at >= since
    rows = session.execute(
        select(
            AiUsage.feature,
            AiUsage.model,
            func.count(),
            func.sum(AiUsage.input_tokens),
            func.sum(AiUsage.output_tokens),
            func.sum(AiUsage.cache_read_tokens),
            func.sum(AiUsage.cost_usd),
        )
        .where(recent)
        .group_by(AiUsage.feature, AiUsage.model)
        .order_by(func.sum(AiUsage.cost_usd).desc())
    ).all()
    lines = [FeatureLine(*row) for row in rows]

    readers, reader_cost = session.execute(
        select(func.count(func.distinct(AiUsage.user_id)), func.sum(AiUsage.cost_usd)).where(
            recent, AiUsage.user_id.is_not(None)
        )
    ).one()
    per_reader = (reader_cost / readers).quantize(Decimal("0.0001")) if readers else None
    return UsageReport(
        since=since,
        lines=lines,
        total_cost_usd=sum((line.cost_usd for line in lines), Decimal(0)),
        readers=readers,
        cost_per_reader_usd=per_reader,
    )


def format_report(report: UsageReport) -> str:
    out = [f"AI usage since {report.since:%Y-%m-%d}", ""]
    if not report.lines:
        return "\n".join([*out, "No AI requests recorded."])
    out.append(f"{'feature':18} {'model':18} {'requests':>8} {'in':>10} {'out':>10} {'cost $':>10}")
    for line in report.lines:
        out.append(
            f"{line.feature:18} {line.model:18} {line.requests:8} {line.input_tokens:10} "
            f"{line.output_tokens:10} {line.cost_usd:10.4f}"
        )
    out += ["", f"Total: ${report.total_cost_usd:.4f}"]
    if report.readers:
        out.append(f"Readers: {report.readers} · average ${report.cost_per_reader_usd} each")
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m api.ai.report")
    parser.add_argument("--days", type=int, default=30)
    args = parser.parse_args()

    engine = make_engine(Settings())
    try:
        with make_sessionmaker(engine)() as session:
            since = datetime.now(UTC) - timedelta(days=args.days)
            print(format_report(build_report(session, since)))
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
