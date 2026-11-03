"""Initial schema: shared knowledge graph and personal overlay.

Generated with ``alembic revision --autogenerate`` from api.db.models, then reviewed.
pgvector is not enabled here; it arrives with embeddings in Phase 3.

Revision ID: 0001
Revises:
Create Date: 2026-11-02 18:59:31.087787
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "nodes",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("label", sa.Text(), nullable=False),
        sa.Column("type", sa.Text(), nullable=False),
        sa.Column("starting_point", sa.Text(), nullable=False),
        sa.Column("date_label", sa.Text(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "starting_point IN ('philosophy', 'politics', 'war', 'money', 'revolutions')",
            name=op.f("ck_nodes_starting_point"),
        ),
        sa.CheckConstraint(
            "type IN ('Concept', 'Person', 'Work', 'Passage', 'Event', 'Era', 'School', 'Institution', 'Debate', 'StandingQuestion')",
            name=op.f("ck_nodes_type"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_nodes")),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("display_name", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
    )
    op.create_table(
        "edges",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("source_id", sa.Text(), nullable=False),
        sa.Column("target_id", sa.Text(), nullable=False),
        sa.Column("type", sa.Text(), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.Column("evidence", sa.Text(), nullable=False),
        sa.Column("debated", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("debate_note", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Text(), nullable=False),
        sa.Column("open_question", sa.Text(), nullable=True),
        sa.Column("status", sa.Text(), server_default="proposed", nullable=False),
        sa.Column("verdict", sa.Text(), nullable=True),
        sa.Column("reject_reason", sa.Text(), nullable=True),
        sa.Column("reviewed_by", sa.Text(), nullable=True),
        sa.Column("review_note", sa.Text(), nullable=True),
        sa.Column("provenance", sa.Text(), server_default="editor", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "confidence IN ('high', 'medium', 'low')", name=op.f("ck_edges_confidence")
        ),
        sa.CheckConstraint(
            "provenance IN ('editor', 'ai', 'user')", name=op.f("ck_edges_provenance")
        ),
        sa.CheckConstraint(
            "reject_reason IS NULL OR reject_reason IN ('keyword-only', 'wrong type', 'factually wrong', 'too obvious', 'other')",
            name=op.f("ck_edges_reject_reason"),
        ),
        sa.CheckConstraint(
            "status IN ('proposed', 'published', 'rejected')", name=op.f("ck_edges_status")
        ),
        sa.CheckConstraint(
            "type IN ('influenced', 'responds_to', 'critiques', 'extends', 'shares_premise_with', 'contrasts_with', 'contributed_to', 'applies_to', 'instance_of', 'authored', 'part_of')",
            name=op.f("ck_edges_type"),
        ),
        sa.CheckConstraint(
            "verdict IS NULL OR verdict IN ('include', 'reject', 'skip')",
            name=op.f("ck_edges_verdict"),
        ),
        sa.CheckConstraint(
            "NOT debated OR debate_note IS NOT NULL", name=op.f("ck_edges_debated_has_note")
        ),
        sa.CheckConstraint("source_id <> target_id", name=op.f("ck_edges_not_self")),
        sa.ForeignKeyConstraint(["source_id"], ["nodes.id"], name=op.f("fk_edges_source_id_nodes")),
        sa.ForeignKeyConstraint(["target_id"], ["nodes.id"], name=op.f("fk_edges_target_id_nodes")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_edges")),
    )
    op.create_index(op.f("ix_edges_source_id"), "edges", ["source_id"], unique=False)
    op.create_index(op.f("ix_edges_target_id"), "edges", ["target_id"], unique=False)
    op.create_index(
        "uq_edges_active_triple",
        "edges",
        ["source_id", "type", "target_id"],
        unique=True,
        postgresql_where=sa.text("status <> 'rejected'"),
    )
    op.create_table(
        "user_edges",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("source_id", sa.Text(), nullable=False),
        sa.Column("target_id", sa.Text(), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("source_id <> target_id", name=op.f("ck_user_edges_not_self")),
        sa.ForeignKeyConstraint(
            ["source_id"],
            ["nodes.id"],
            name=op.f("fk_user_edges_source_id_nodes"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["target_id"],
            ["nodes.id"],
            name=op.f("fk_user_edges_target_id_nodes"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_user_edges_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_edges")),
    )
    op.create_index(op.f("ix_user_edges_user_id"), "user_edges", ["user_id"], unique=False)
    op.create_table(
        "user_node_states",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("node_id", sa.Text(), nullable=False),
        sa.Column("seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("saved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("can_explain_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("hidden", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("pinned", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["node_id"],
            ["nodes.id"],
            name=op.f("fk_user_node_states_node_id_nodes"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_user_node_states_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "node_id", name=op.f("pk_user_node_states")),
    )
    op.create_table(
        "user_preferences",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("avoid_topics", postgresql.ARRAY(sa.Text()), server_default="{}", nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_user_preferences_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", name=op.f("pk_user_preferences")),
    )
    op.create_table(
        "user_starting_points",
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("starting_point", sa.Text(), nullable=False),
        sa.Column("level", sa.Text(), server_default="beginner", nullable=False),
        sa.CheckConstraint(
            "level IN ('beginner', 'intermediate', 'advanced')",
            name=op.f("ck_user_starting_points_level"),
        ),
        sa.CheckConstraint(
            "starting_point IN ('philosophy', 'politics', 'war', 'money', 'revolutions')",
            name=op.f("ck_user_starting_points_starting_point"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_user_starting_points_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "starting_point", name=op.f("pk_user_starting_points")),
    )
    op.create_table(
        "works",
        sa.Column("node_id", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("author", sa.Text(), nullable=True),
        sa.Column("original_date", sa.Text(), nullable=True),
        sa.Column("translator", sa.Text(), nullable=True),
        sa.Column("edition", sa.Text(), nullable=True),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("rights", sa.Text(), nullable=False),
        sa.Column("source_category", sa.Text(), server_default="primary", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "rights IN ('public_domain', 'open_access', 'link_only')", name=op.f("ck_works_rights")
        ),
        sa.CheckConstraint(
            "source_category IN ('primary', 'secondary', 'research', 'journalism', 'commentary')",
            name=op.f("ck_works_source_category"),
        ),
        sa.ForeignKeyConstraint(
            ["node_id"], ["nodes.id"], name=op.f("fk_works_node_id_nodes"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("node_id", name=op.f("pk_works")),
    )
    op.create_table(
        "passages",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column("work_id", sa.Text(), nullable=False),
        sa.Column("ref", sa.Text(), nullable=False),
        sa.Column("seq", sa.Integer(), nullable=False),
        sa.Column("section", sa.Text(), nullable=True),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column(
            "search",
            postgresql.TSVECTOR(),
            sa.Computed("to_tsvector('english', body)", persisted=True),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["work_id"],
            ["works.node_id"],
            name=op.f("fk_passages_work_id_works"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_passages")),
        sa.UniqueConstraint("work_id", "ref", name=op.f("uq_passages_work_id_ref")),
        sa.UniqueConstraint("work_id", "seq", name=op.f("uq_passages_work_id_seq")),
    )
    op.create_index(
        "ix_passages_search", "passages", ["search"], unique=False, postgresql_using="gin"
    )
    op.create_table(
        "commonplace_entries",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("body", sa.Text(), nullable=True),
        sa.Column("passage_id", sa.BigInteger(), nullable=True),
        sa.Column("node_id", sa.Text(), nullable=True),
        sa.Column("edge_id", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "kind IN ('passage', 'idea', 'question', 'note')",
            name=op.f("ck_commonplace_entries_kind"),
        ),
        sa.CheckConstraint(
            "body IS NOT NULL OR passage_id IS NOT NULL OR node_id IS NOT NULL OR edge_id IS NOT NULL",
            name=op.f("ck_commonplace_entries_has_content"),
        ),
        sa.ForeignKeyConstraint(
            ["edge_id"],
            ["edges.id"],
            name=op.f("fk_commonplace_entries_edge_id_edges"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["node_id"],
            ["nodes.id"],
            name=op.f("fk_commonplace_entries_node_id_nodes"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["passage_id"],
            ["passages.id"],
            name=op.f("fk_commonplace_entries_passage_id_passages"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_commonplace_entries_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_commonplace_entries")),
    )
    op.create_index(
        op.f("ix_commonplace_entries_user_id"), "commonplace_entries", ["user_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_commonplace_entries_user_id"), table_name="commonplace_entries")
    op.drop_table("commonplace_entries")
    op.drop_index("ix_passages_search", table_name="passages", postgresql_using="gin")
    op.drop_table("passages")
    op.drop_table("works")
    op.drop_table("user_starting_points")
    op.drop_table("user_preferences")
    op.drop_table("user_node_states")
    op.drop_index(op.f("ix_user_edges_user_id"), table_name="user_edges")
    op.drop_table("user_edges")
    op.drop_index(
        "uq_edges_active_triple",
        table_name="edges",
        postgresql_where=sa.text("status <> 'rejected'"),
    )
    op.drop_index(op.f("ix_edges_target_id"), table_name="edges")
    op.drop_index(op.f("ix_edges_source_id"), table_name="edges")
    op.drop_table("edges")
    op.drop_table("users")
    op.drop_table("nodes")
