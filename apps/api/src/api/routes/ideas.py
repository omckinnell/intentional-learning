"""An idea and its neighbours, for the local map (D-005, D-051), and the whole map (D-063)."""

from datetime import date
from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from api.config import Settings
from api.connections.layout import layout, region_labels
from api.db.models import Edge, Node, Passage
from api.db.vocab import STARTING_POINTS
from api.deps import app_settings, db_session
from api.primers import headings_for, load_primer
from api.routes.connections import ConnectionCard, build_cards, review_of
from api.routes.understand import LibraryLinkOut, library_link, work_titles
from api.understand import Claim, load_questions

router = APIRouter(tags=["ideas"])


class PrimerPartOut(BaseModel):
    part: str
    heading: str
    claims: list[Claim]


class PrimerOut(BaseModel):
    """What the idea is, before what it connects to (D-069): the guide's words, cited."""

    as_of: date
    parts: list[PrimerPartOut]
    library: list[LibraryLinkOut]


class IdeaDetail(BaseModel):
    id: str
    label: str
    type: str
    summary: str
    date_label: str | None
    starting_point: str
    readable: bool  # a work with text in the reader
    primer: PrimerOut | None = None  # only for ideas that have one written
    # A standing question's node points at its Understand explainer instead of a primer.
    explainer_id: str | None = None


class Neighbourhood(BaseModel):
    idea: IdeaDetail
    connections: list[ConnectionCard]  # every published connection touching the idea


@router.get("/ideas/{idea_id}", response_model=Neighbourhood)
def neighbourhood(
    idea_id: str,
    session: Annotated[Session, Depends(db_session)],
    settings: Annotated[Settings, Depends(app_settings)],
) -> Neighbourhood:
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
            primer=primer_of(session, settings, node),
            explainer_id=next(
                (
                    q.id
                    for q in load_questions(settings.content_dir / "understand")
                    if q.node_id == node.id
                ),
                None,
            ),
        ),
        connections=sorted(cards, key=rank),
    )


def primer_of(session: Session, settings: Settings, node: Node) -> PrimerOut | None:
    primer = load_primer(settings.content_dir / "primers", node.id)
    if primer is None:
        return None
    headings = headings_for(node.type)
    titles = work_titles(session)
    return PrimerOut(
        as_of=primer.as_of,
        parts=[
            PrimerPartOut(part=p.part, heading=headings[p.part], claims=p.claims)
            for p in primer.parts
        ],
        library=[out for item in primer.library if (out := library_link(session, titles, item))],
    )


class GraphNode(BaseModel):
    id: str
    label: str
    type: str
    starting_point: str
    x: float  # in a 1000 x 1000 square
    y: float
    degree: int  # published connections, for the dot's size


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    review: str  # curated · human_reviewed · ai_reviewed (D-049)


class Region(BaseModel):
    starting_point: str
    x: float  # where to write its name, at the map's edge
    y: float
    anchor: str  # text anchor: start, middle or end


class Graph(BaseModel):
    """The whole map (D-063): every idea with a published connection, and every connection."""

    nodes: list[GraphNode]
    edges: list[GraphEdge]
    regions: list[Region]


@lru_cache(maxsize=8)
def cached_layout(nodes: tuple, edges: tuple) -> dict[str, tuple[float, float]]:
    """The layout only changes when the graph does; computing it takes a moment."""
    return layout(dict(nodes), edges, STARTING_POINTS)


@router.get("/graph", response_model=Graph)
def graph(session: Annotated[Session, Depends(db_session)]) -> Graph:
    edges = session.scalars(select(Edge).where(Edge.status == "published").order_by(Edge.id)).all()
    ids = {e.source_id for e in edges} | {e.target_id for e in edges}
    nodes = {n.id: n for n in session.scalars(select(Node).where(Node.id.in_(ids)))}
    degree = {i: 0 for i in nodes}
    for e in edges:
        degree[e.source_id] += 1
        degree[e.target_id] += 1
    positions = cached_layout(
        tuple(sorted((i, n.starting_point) for i, n in nodes.items())),
        tuple((e.source_id, e.target_id) for e in edges),
    )
    labels = region_labels(positions, {i: n.starting_point for i, n in nodes.items()})
    return Graph(
        nodes=[
            GraphNode(
                id=n.id,
                label=n.label,
                type=n.type,
                starting_point=n.starting_point,
                x=positions[n.id][0],
                y=positions[n.id][1],
                degree=degree[n.id],
            )
            for n in sorted(nodes.values(), key=lambda n: n.id)
        ],
        edges=[
            GraphEdge(id=e.id, source=e.source_id, target=e.target_id, review=review_of(e))
            for e in edges
        ],
        regions=[
            Region(starting_point=sp, x=labels[sp][0], y=labels[sp][1], anchor=labels[sp][2])
            for sp in STARTING_POINTS
            if sp in labels
        ],
    )
