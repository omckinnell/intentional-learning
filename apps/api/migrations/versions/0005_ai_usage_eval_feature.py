"""ai usage: eval feature

Revision ID: 0005
Revises: 0004
Create Date: 2026-11-03 18:00:00.000000
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

OLD = "feature IN ('companion', 'connections', 'guide', 'connection_judge', 'ingest')"
NEW = "feature IN ('companion', 'connections', 'guide', 'connection_judge', 'ingest', 'eval')"


def upgrade() -> None:
    op.drop_constraint(op.f("ck_ai_usage_feature"), "ai_usage", type_="check")
    op.create_check_constraint(op.f("ck_ai_usage_feature"), "ai_usage", NEW)


def downgrade() -> None:
    op.execute("DELETE FROM ai_usage WHERE feature = 'eval'")
    op.drop_constraint(op.f("ck_ai_usage_feature"), "ai_usage", type_="check")
    op.create_check_constraint(op.f("ck_ai_usage_feature"), "ai_usage", OLD)
