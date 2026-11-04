"""commonplace highlights

Revision ID: 0010
Revises: 0009
Create Date: 2026-11-04 12:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("commonplace_entries", sa.Column("highlight", sa.Text(), nullable=True))
    op.add_column(
        "commonplace_entries",
        sa.Column(
            "modern_spelling", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
    )


def downgrade() -> None:
    op.drop_column("commonplace_entries", "modern_spelling")
    op.drop_column("commonplace_entries", "highlight")
