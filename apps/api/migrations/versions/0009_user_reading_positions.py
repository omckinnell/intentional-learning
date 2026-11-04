"""user reading positions

Revision ID: 0009
Revises: 0008
Create Date: 2026-11-04 10:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "user_reading_positions",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("work_id", sa.Text(), nullable=False),
        sa.Column("part_key", sa.Text(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_user_reading_positions_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["work_id"],
            ["works.node_id"],
            name=op.f("fk_user_reading_positions_work_id_works"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "work_id", name=op.f("pk_user_reading_positions")),
    )
    op.create_index(
        "ix_user_reading_positions_recent",
        "user_reading_positions",
        ["user_id", "updated_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_user_reading_positions_recent", table_name="user_reading_positions")
    op.drop_table("user_reading_positions")
