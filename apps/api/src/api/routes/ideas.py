"""An idea and its neighbours, for the local map (D-005, D-051)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from api.db.models import Edge, Node, Passage
from api.deps import db_session
from api.routes.connections import ConnectionCard, build_cards

router = APIRouter(tags=["ideas"])


class IdeaDetail(BaseModel):
    id: str
    label: str
    type: str
    summary: str
    date_label: str | None
    starting_point: str
    readable: bool  # a work with text in the reader


class Neighbourhood(BaseModel):
    idea: IdeaDetail
    connections: list[ConnectionCard]  # every published connection touching the idea


@router.get("/ideas/{idea_id}", response_model=Neighbourhood)
def neighbourhood(idea_id: str, session: Annotated[Session, Depends(db_session)]) -> Neighbourhood:
    node = session.get(Node, idea_id)
    if node is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No idea {idea_id!r}")
    edges = session.scalars(
        select(Edge).where(
            Edge.status == "published", or_(Edge.source_id == idea_id, Edge.target_id == idea_id)
        )
    ).all()
    cards = build_cards(session, list(edges))
    order = {"curated": 0, "human_reviewed": 1, "ai_reviewed": 2}

    def rank(card: ConnectionCard) -> tuple:
        other = card.target if card.source.id == idea_id else card.source
        return (order[card.review], other.label)

    readable = session.scalar(select(Passage.id).where(Passage.work_id == idea_id).limit(1))
    return Neighbourhood(
        idea=IdeaDetail(
            id=node.id,
            label=node.label,
            type=node.type,
            summary=node.summary,
            date_label=node.date_label,
            starting_point=node.starting_point,
            readable=readable is not None,
        ),
        connections=sorted(cards, key=rank),
    )
