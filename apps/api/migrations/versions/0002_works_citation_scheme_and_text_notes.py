"""works citation scheme and text notes

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-02 19:14:52.230581
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("works", sa.Column("citation_scheme", sa.Text(), nullable=True))
    op.add_column("works", sa.Column("text_notes", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("works", "text_notes")
    op.drop_column("works", "citation_scheme")
