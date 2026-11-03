"""Connection cards: a work's published connections, for the reader's guide sheet (D-049).

Each card says how the connection was made and checked, so readers can tell a curated link
from one the AI found and reviewed alone (D-016, D-048).
"""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from api.db.models import Edge, Node, Passage
from api.deps import db_session
from api.routes.works import EvidenceLinkOut, api_key, db_key, get_work

router = APIRouter(prefix="/works", tags=["connections"])

# How each type reads in a sentence: "<source> <verb> <target>".
VERBS = {
    "influenced": "influenced",
    "responds_to": "responds to",
    "critiques": "critiques",
    "extends": "extends",
    "shares_premise_with": "shares a premise with",
    "contrasts_with": "contrasts with",
    "contributed_to": "contributed to",
    "applies_to": "applies to",
    "instance_of": "is an instance of",
    "authored": "wrote",
    "part_of": "is part of",
}

Review = Literal["curated", "human_reviewed", "ai_reviewed"]


class CardNode(BaseModel):
    id: str
    label: str
    type: str
    summary: str
    readable: bool  # a work with text in the reader


class ConnectionCard(BaseModel):
    id: str
    source: CardNode
    verb: str
    target: CardNode
    explanation: str
    evidence: str
    evidence_link: EvidenceLinkOut | None
    in_this_part: bool  # the quoted evidence is in the part being read
    debated: bool
    debate_note: str | None
    open_question: str | None
    review: Review


def review_of(edge: Edge) -> Review:
    """Curated: written by an editor. Otherwise the AI found it, and either a person or the
    judge alone reviewed it (D-048)."""
    if edge.provenance != "ai":
        return "curated"
    if (edge.reviewed_by or "").startswith("judge"):
        return "ai_reviewed"
    return "human_reviewed"


def build_cards(
    session: Session, edges: list[Edge], *, work_id: str | None = None, part: str | None = None
) -> list[ConnectionCard]:
    """Cards for ``edges``, in the same order. ``work_id`` and ``part`` mark the ones whose
    evidence is in the part being read."""
    readable = set(session.scalars(select(Passage.work_id).distinct()))
    part_of_ref: dict[tuple[str, str], str] = {}
    wanted = [(e.evidence_work_id, e.evidence_ref) for e in edges if e.evidence_ref]
    if wanted:
        rows = session.execute(
            select(Passage.work_id, Passage.ref, Passage.part_key).where(
                or_(*((Passage.work_id == w) & (Passage.ref == r) for w, r in wanted))
            )
        ).all()
        part_of_ref = {(w, r): key for w, r, key in rows}

    def card_node(node: Node) -> CardNode:
        return CardNode(
            id=node.id,
            label=node.label,
            type=node.type,
            summary=node.summary,
            readable=node.id in readable,
        )

    cards = []
    for e in edges:
        key = part_of_ref.get((e.evidence_work_id, e.evidence_ref))
        link = (
            EvidenceLinkOut(work_id=e.evidence_work_id, part_key=api_key(key), ref=e.evidence_ref)
            if key is not None
            else None
        )
        cards.append(
            ConnectionCard(
                id=e.id,
                source=card_node(e.source),
                verb=VERBS[e.type],
                target=card_node(e.target),
                explanation=e.explanation,
                evidence=e.evidence,
                evidence_link=link,
                in_this_part=part is not None
                and e.evidence_work_id == work_id
                and key == db_key(part),
                debated=e.debated,
                debate_note=e.debate_note,
                open_question=e.open_question,
                review=review_of(e),
            )
        )
    return cards


@router.get("/{work_id}/connections", response_model=list[ConnectionCard])
def work_connections(
    work_id: str,
    session: Annotated[Session, Depends(db_session)],
    part: Annotated[str | None, Query(description="the part being read")] = None,
) -> list[ConnectionCard]:
    get_work(session, work_id)
    edges = session.scalars(
        select(Edge).where(
            Edge.status == "published", or_(Edge.source_id == work_id, Edge.target_id == work_id)
        )
    ).all()
    cards = build_cards(session, list(edges), work_id=work_id, part=part)
    # Connections shown in this part first, then curated ones, then the rest; ties by name.
    order = {"curated": 0, "human_reviewed": 1, "ai_reviewed": 2}

    def rank(card: ConnectionCard) -> tuple:
        other = card.target if card.source.id == work_id else card.source
        return (not card.in_this_part, order[card.review], other.label)

    return sorted(cards, key=rank)
