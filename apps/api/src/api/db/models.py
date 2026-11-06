"""Database tables.

Two layers (D-003):
- the shared, reviewed knowledge graph: nodes, edges, works and their passages;
- each reader's personal overlay: preferences, what they've explored, their own
  connections and their commonplace book.
"""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Computed,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    Numeric,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, TSVECTOR, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.db.base import Base
from api.db.vocab import (
    AI_FEATURES,
    COMMONPLACE_KINDS,
    CONFIDENCE,
    EDGE_STATUSES,
    EDGE_TYPES,
    LEVELS,
    NODE_TYPES,
    PROVENANCE,
    REJECT_REASONS,
    RIGHTS,
    SOURCE_CATEGORIES,
    STARTING_POINTS,
    VERDICTS,
    sql_in,
)


def created_at_column() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now())


# --- Shared knowledge graph ---------------------------------------------------------


class Node(Base):
    """An idea in the graph: a work, concept, person, event, institution..."""

    __tablename__ = "nodes"

    id: Mapped[str] = mapped_column(Text, primary_key=True)  # stable slug, e.g. "hobbes_leviathan"
    label: Mapped[str] = mapped_column(Text)
    type: Mapped[str] = mapped_column(Text)
    starting_point: Mapped[str] = mapped_column(Text)
    date_label: Mapped[str | None] = mapped_column(Text)  # free text: "c. 375 BCE", "1861-1865"
    summary: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_column()

    work: Mapped["Work | None"] = relationship(back_populates="node")

    __table_args__ = (
        CheckConstraint(sql_in("type", NODE_TYPES), name="type"),
        CheckConstraint(sql_in("starting_point", STARTING_POINTS), name="starting_point"),
    )


class Work(Base):
    """Text-level metadata for a node of type Work: edition, rights, source."""

    __tablename__ = "works"

    node_id: Mapped[str] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), primary_key=True
    )
    title: Mapped[str] = mapped_column(Text)
    author: Mapped[str | None] = mapped_column(Text)
    original_date: Mapped[str | None] = mapped_column(Text)
    translator: Mapped[str | None] = mapped_column(Text)
    edition: Mapped[str | None] = mapped_column(Text)  # which translation or edition we hold
    source_url: Mapped[str | None] = mapped_column(Text)
    # How passage refs work for this text, shown to readers (e.g. "Book.section, as in Long").
    citation_scheme: Mapped[str | None] = mapped_column(Text)
    text_notes: Mapped[str | None] = mapped_column(Text)  # what was omitted or adjusted, and why
    rights: Mapped[str] = mapped_column(Text)
    source_category: Mapped[str] = mapped_column(Text, server_default="primary")
    created_at: Mapped[datetime] = created_at_column()

    node: Mapped[Node] = relationship(back_populates="work")
    passages: Mapped[list["Passage"]] = relationship(
        back_populates="work", order_by="Passage.seq", cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint(sql_in("rights", RIGHTS), name="rights"),
        CheckConstraint(sql_in("source_category", SOURCE_CATEGORIES), name="source_category"),
    )


class Passage(Base):
    """A citable unit of a work's text: a paragraph, a numbered section, a stanza."""

    __tablename__ = "passages"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    work_id: Mapped[str] = mapped_column(ForeignKey("works.node_id", ondelete="CASCADE"))
    ref: Mapped[str] = mapped_column(Text)  # the citation readers see, e.g. "4.3" or "13.9"
    seq: Mapped[int] = mapped_column(Integer)  # reading order within the work
    section: Mapped[str | None] = mapped_column(Text)  # full heading, incl. any subheading
    # The top-level division a reader pages through: a book or chapter ("" if the work has none).
    part_key: Mapped[str] = mapped_column(Text, server_default="")
    part_label: Mapped[str | None] = mapped_column(Text)  # e.g. "Book IV", "Chapter XIII: ..."
    body: Mapped[str] = mapped_column(Text)
    # Keyword search; meaning-based (vector) search is added with embeddings in Phase 3.
    search: Mapped[str] = mapped_column(
        TSVECTOR, Computed("to_tsvector('english', body)", persisted=True)
    )

    work: Mapped[Work] = relationship(back_populates="passages")

    __table_args__ = (
        UniqueConstraint("work_id", "ref"),
        UniqueConstraint("work_id", "seq"),
        Index("ix_passages_search", "search", postgresql_using="gin"),
        Index("ix_passages_work_part", "work_id", "part_key"),
    )


class LevelledSummary(Base):
    """An orientation to one part of a work, at one reading level (D-038).

    Loaded from content/summaries, where orientations are generated and reviewed; only those
    readers may see are stored here. ``blocks`` has the companion answer's block shape.
    """

    __tablename__ = "levelled_summaries"

    work_id: Mapped[str] = mapped_column(
        ForeignKey("works.node_id", ondelete="CASCADE"), primary_key=True
    )
    part_key: Mapped[str] = mapped_column(Text, primary_key=True)
    level: Mapped[str] = mapped_column(Text, primary_key=True)
    blocks: Mapped[list[dict]] = mapped_column(JSONB)
    model: Mapped[str] = mapped_column(Text)
    generated_on: Mapped[date] = mapped_column(Date)

    __table_args__ = (CheckConstraint(sql_in("level", LEVELS), name="level"),)


class Edge(Base):
    """A typed, explained, evidenced connection between two nodes (D-004)."""

    __tablename__ = "edges"

    id: Mapped[str] = mapped_column(Text, primary_key=True)  # e.g. "E16"
    source_id: Mapped[str] = mapped_column(ForeignKey("nodes.id"), index=True)
    target_id: Mapped[str] = mapped_column(ForeignKey("nodes.id"), index=True)
    type: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)
    evidence: Mapped[str] = mapped_column(Text)  # free-text citations until passages link in
    debated: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    debate_note: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[str] = mapped_column(Text)
    open_question: Mapped[str | None] = mapped_column(Text)  # D-021
    status: Mapped[str] = mapped_column(Text, server_default="proposed")
    verdict: Mapped[str | None] = mapped_column(Text)
    reject_reason: Mapped[str | None] = mapped_column(Text)
    reviewed_by: Mapped[str | None] = mapped_column(Text)  # D-022
    review_note: Mapped[str | None] = mapped_column(Text)
    provenance: Mapped[str] = mapped_column(Text, server_default="editor")
    # The AI judge's view of a proposed connection (D-044), kept apart from the human verdict
    # above so agreement between the two can be measured (D-016, 4e).
    judge_verdict: Mapped[str | None] = mapped_column(Text)
    judge_reason: Mapped[str | None] = mapped_column(Text)
    judge_rationale: Mapped[str | None] = mapped_column(Text)
    judge_contested: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    judge_model: Mapped[str | None] = mapped_column(Text)
    # The passage the evidence quotes, when it's in one of our texts, so review can link to it.
    evidence_work_id: Mapped[str | None] = mapped_column(Text)
    evidence_ref: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    source: Mapped[Node] = relationship(foreign_keys=[source_id])
    target: Mapped[Node] = relationship(foreign_keys=[target_id])

    __table_args__ = (
        CheckConstraint(sql_in("type", EDGE_TYPES), name="type"),
        CheckConstraint(sql_in("confidence", CONFIDENCE), name="confidence"),
        CheckConstraint(sql_in("status", EDGE_STATUSES), name="status"),
        CheckConstraint(f"verdict IS NULL OR {sql_in('verdict', VERDICTS)}", name="verdict"),
        CheckConstraint(
            f"reject_reason IS NULL OR {sql_in('reject_reason', REJECT_REASONS)}",
            name="reject_reason",
        ),
        CheckConstraint(sql_in("provenance", PROVENANCE), name="provenance"),
        CheckConstraint(
            "judge_verdict IS NULL OR judge_verdict IN ('include', 'reject')", name="judge_verdict"
        ),
        CheckConstraint(
            f"judge_reason IS NULL OR {sql_in('judge_reason', REJECT_REASONS)}",
            name="judge_reason",
        ),
        CheckConstraint("source_id <> target_id", name="not_self"),
        CheckConstraint("NOT debated OR debate_note IS NOT NULL", name="debated_has_note"),
        # The same connection can't be live twice; rejected ones stay as a record.
        Index(
            "uq_edges_active_triple",
            "source_id",
            "type",
            "target_id",
            unique=True,
            postgresql_where=text("status <> 'rejected'"),
        ),
    )


# --- Personal overlay ---------------------------------------------------------------


class User(Base):
    """A reader. The id will match the Supabase Auth user id (PR 2f); no email is stored here."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    display_name: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_column()


class UserStartingPoint(Base):
    """Starting points chosen at onboarding, with a level for each (D-015)."""

    __tablename__ = "user_starting_points"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    starting_point: Mapped[str] = mapped_column(Text, primary_key=True)
    level: Mapped[str] = mapped_column(Text, server_default="beginner")

    __table_args__ = (
        CheckConstraint(sql_in("starting_point", STARTING_POINTS), name="starting_point"),
        CheckConstraint(sql_in("level", LEVELS), name="level"),
    )


class UserPreference(Base):
    __tablename__ = "user_preferences"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    # Topics the reader asked not to be shown (onboarding step 3).
    avoid_topics: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default="{}")


class UserNodeState(Base):
    """What a reader has done with an idea. Each is a timestamp so states can coexist."""

    __tablename__ = "user_node_states"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    node_id: Mapped[str] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), primary_key=True
    )
    seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    saved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    can_explain_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    hidden: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    pinned: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class UserReadingPosition(Base):
    """Where the reader last was in each work: the part they last opened (Today's "continue")."""

    __tablename__ = "user_reading_positions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    work_id: Mapped[str] = mapped_column(
        ForeignKey("works.node_id", ondelete="CASCADE"), primary_key=True
    )
    part_key: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (Index("ix_user_reading_positions_recent", "user_id", "updated_at"),)


class UserActivityDay(Base):
    """A day the reader read or explored something, for their personal streak (D-066). Only
    the date is kept, never what or for how long."""

    __tablename__ = "user_activity_days"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    day: Mapped[date] = mapped_column(Date, primary_key=True)


class UserEdge(Base):
    """A connection the reader drew themselves. Private to them; never enters the shared graph."""

    __tablename__ = "user_edges"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    source_id: Mapped[str] = mapped_column(ForeignKey("nodes.id", ondelete="CASCADE"))
    target_id: Mapped[str] = mapped_column(ForeignKey("nodes.id", ondelete="CASCADE"))
    note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_column()

    __table_args__ = (CheckConstraint("source_id <> target_id", name="not_self"),)


class CommonplaceEntry(Base):
    """Something kept: a passage, an idea to carry, an open question, a note (D-007)."""

    __tablename__ = "commonplace_entries"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    kind: Mapped[str] = mapped_column(Text)
    body: Mapped[str | None] = mapped_column(Text)  # the reader's own words, if any
    passage_id: Mapped[int | None] = mapped_column(ForeignKey("passages.id", ondelete="SET NULL"))
    # The words selected within the passage, verbatim; in modern spelling if read that way.
    highlight: Mapped[str | None] = mapped_column(Text)
    modern_spelling: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    node_id: Mapped[str | None] = mapped_column(ForeignKey("nodes.id", ondelete="SET NULL"))
    edge_id: Mapped[str | None] = mapped_column(ForeignKey("edges.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = created_at_column()

    __table_args__ = (
        CheckConstraint(sql_in("kind", COMMONPLACE_KINDS), name="kind"),
        CheckConstraint(
            "body IS NOT NULL OR passage_id IS NOT NULL OR node_id IS NOT NULL "
            "OR edge_id IS NOT NULL",
            name="has_content",
        ),
    )


# --- Operations -------------------------------------------------------------------------


class AiUsage(Base):
    """One AI request: tokens and cost, by feature and reader (D-018, D-030).

    Logged so pricing can be decided from real numbers. Deleting a reader keeps the row (for
    totals) but drops the link to them.
    """

    __tablename__ = "ai_usage"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    created_at: Mapped[datetime] = created_at_column()
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    feature: Mapped[str] = mapped_column(Text)
    model: Mapped[str] = mapped_column(Text)
    input_tokens: Mapped[int] = mapped_column(Integer, server_default="0")  # uncached input
    output_tokens: Mapped[int] = mapped_column(Integer, server_default="0")
    cache_write_5m_tokens: Mapped[int] = mapped_column(Integer, server_default="0")
    cache_write_1h_tokens: Mapped[int] = mapped_column(Integer, server_default="0")
    cache_read_tokens: Mapped[int] = mapped_column(Integer, server_default="0")
    cost_usd: Mapped[Decimal] = mapped_column(Numeric(12, 6))
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    request_id: Mapped[str | None] = mapped_column(Text)  # the API's request id, for support

    __table_args__ = (
        CheckConstraint(sql_in("feature", AI_FEATURES), name="feature"),
        CheckConstraint(
            "input_tokens >= 0 AND output_tokens >= 0 AND cache_write_5m_tokens >= 0 "
            "AND cache_write_1h_tokens >= 0 AND cache_read_tokens >= 0 AND cost_usd >= 0",
            name="non_negative",
        ),
        Index("ix_ai_usage_user_created", "user_id", "created_at"),
        Index("ix_ai_usage_feature_created", "feature", "created_at"),
    )
