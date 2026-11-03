"""passage parts

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-02 19:23:45.341920
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("passages", sa.Column("part_key", sa.Text(), server_default="", nullable=False))
    op.add_column("passages", sa.Column("part_label", sa.Text(), nullable=True))
    op.create_index("ix_passages_work_part", "passages", ["work_id", "part_key"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_passages_work_part", table_name="passages")
    op.drop_column("passages", "part_label")
    op.drop_column("passages", "part_key")
