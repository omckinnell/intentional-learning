"""edge judge verdicts

Revision ID: 0007
Revises: 0006
Create Date: 2026-11-03 16:39:15.502799
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("edges", sa.Column("judge_verdict", sa.Text(), nullable=True))
    op.add_column("edges", sa.Column("judge_reason", sa.Text(), nullable=True))
    op.add_column("edges", sa.Column("judge_rationale", sa.Text(), nullable=True))
    op.add_column(
        "edges",
        sa.Column("judge_contested", sa.Boolean(), server_default=sa.text("false"), nullable=False),
    )
    op.add_column("edges", sa.Column("judge_model", sa.Text(), nullable=True))
    # Autogenerate doesn't compare check constraints, so these are written by hand.
    op.create_check_constraint(
        op.f("ck_edges_judge_verdict"),
        "edges",
        "judge_verdict IS NULL OR judge_verdict IN ('include', 'reject')",
    )
    op.create_check_constraint(
        op.f("ck_edges_judge_reason"),
        "edges",
        "judge_reason IS NULL OR judge_reason IN "
        "('keyword-only', 'wrong type', 'factually wrong', 'too obvious', 'other')",
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_edges_judge_reason"), "edges", type_="check")
    op.drop_constraint(op.f("ck_edges_judge_verdict"), "edges", type_="check")
    op.drop_column("edges", "judge_model")
    op.drop_column("edges", "judge_contested")
    op.drop_column("edges", "judge_rationale")
    op.drop_column("edges", "judge_reason")
    op.drop_column("edges", "judge_verdict")
