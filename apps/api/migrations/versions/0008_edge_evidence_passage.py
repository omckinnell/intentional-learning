"""edge evidence passage

Revision ID: 0008
Revises: 0007
Create Date: 2026-11-03 16:52:32.737197
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("edges", sa.Column("evidence_work_id", sa.Text(), nullable=True))
    op.add_column("edges", sa.Column("evidence_ref", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("edges", "evidence_ref")
    op.drop_column("edges", "evidence_work_id")
