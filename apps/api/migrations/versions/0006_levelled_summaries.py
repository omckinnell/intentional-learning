"""levelled summaries

Revision ID: 0006
Revises: 0005
Create Date: 2026-11-03 14:36:32.006922
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "levelled_summaries",
        sa.Column("work_id", sa.Text(), nullable=False),
        sa.Column("part_key", sa.Text(), nullable=False),
        sa.Column("level", sa.Text(), nullable=False),
        sa.Column("blocks", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("model", sa.Text(), nullable=False),
        sa.Column("generated_on", sa.Date(), nullable=False),
        sa.CheckConstraint(
            "level IN ('beginner', 'intermediate', 'advanced')",
            name=op.f("ck_levelled_summaries_level"),
        ),
        sa.ForeignKeyConstraint(
            ["work_id"],
            ["works.node_id"],
            name=op.f("fk_levelled_summaries_work_id_works"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("work_id", "part_key", "level", name=op.f("pk_levelled_summaries")),
    )


def downgrade() -> None:
    op.drop_table("levelled_summaries")
