"""Connect two ideas (D-050): the paths are open to everyone; the written explanation is a paid
call, so it needs an account, like asking the companion."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from api.accounts import ensure_user
from api.auth import CurrentUserId
from api.config import Settings
from api.connections.connect import ConnectError, Step, explain_paths
from api.connections.paths import Link, find_paths
from api.db.models import Edge, Node
from api.deps import app_settings, db_session
from api.routes.connections import ConnectionCard, build_cards

router = APIRouter(tags=["connect"])

SessionDep = Annotated[Session, Depends(db_session)]


class Idea(BaseModel):
    id: str
    label: str
    type: str


class ConnectResult(BaseModel):
    start: Idea
    end: Idea
    paths: list[list[ConnectionCard]]  # each from start to end; empty if not connected


class ExplainRequest(BaseModel):
    start: str
    end: str


class ExplainResult(ConnectResult):
    explanation: str | None  # None when there's no path to explain
    uses: list[str]  # connection ids the explanation rests on


def published(session: Session) -> list[Edge]:
    return list(session.scalars(select(Edge).where(Edge.status == "published")))


@router.get("/ideas", response_model=list[Idea])
def ideas(session: SessionDep) -> list[Idea]:
    """Every idea with at least one published connection, for choosing what to connect."""
    edges = published(session)
    ids = {e.source_id for e in edges} | {e.target_id for e in edges}
    nodes = session.scalars(select(Node).where(Node.id.in_(ids)).order_by(Node.type, Node.label))
    return [Idea(id=n.id, label=n.label, type=n.type) for n in nodes]


def connect_result(session: Session, start: str, end: str) -> tuple[ConnectResult, dict[str, Edge]]:
    if start == end:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Choose two different ideas")
    nodes = {
        n.id: n for n in session.scalars(select(Node).where(or_(Node.id == start, Node.id == end)))
    }
    if len(nodes) < 2:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Unknown idea")
    edges = {e.id: e for e in published(session)}
    links = [
        Link(e.id, e.source_id, e.target_id, (e.reviewed_by or "").startswith("judge"))
        for e in edges.values()
    ]
    paths = find_paths(links, start, end)
    path_edges = [[edges[link.edge_id] for link in path] for path in paths]
    flat = build_cards(session, [e for path in path_edges for e in path])
    cards, i = [], 0
    for path in path_edges:
        cards.append(flat[i : i + len(path)])
        i += len(path)

    def idea(node_id: str) -> Idea:
        n = nodes[node_id]
        return Idea(id=n.id, label=n.label, type=n.type)

    return ConnectResult(start=idea(start), end=idea(end), paths=cards), edges


@router.get("/connect", response_model=ConnectResult)
def connect(
    start: Annotated[str, Query()], end: Annotated[str, Query()], session: SessionDep
) -> ConnectResult:
    return connect_result(session, start, end)[0]


@router.post("/connect/explain", response_model=ExplainResult)
def explain(
    body: ExplainRequest,
    request: Request,
    user_id: CurrentUserId,
    session: SessionDep,
    settings: Annotated[Settings, Depends(app_settings)],
) -> ExplainResult:
    result, _edges = connect_result(session, body.start, body.end)
    if not result.paths:
        # Honest and free: no path, no model call.
        return ExplainResult(**result.model_dump(), explanation=None, uses=[])
    client = request.app.state.anthropic_client
    if client is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "The guide isn't set up")
    ensure_user(session, user_id)
    steps = [
        [
            Step(c.id, f"{c.source.label} {c.verb} {c.target.label}", c.explanation, c.evidence)
            for c in path
        ]
        for path in result.paths
    ]
    try:
        explanation = explain_paths(
            session,
            client,
            start=result.start.label,
            end=result.end.label,
            paths=steps,
            model=settings.companion_model,
            effort=settings.companion_effort,
            user_id=user_id,
        )
    except ConnectError:
        session.commit()  # paid for either way; keep the usage row
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY, "The guide couldn't explain that just now"
        ) from None
    session.commit()
    return ExplainResult(**result.model_dump(), explanation=explanation.text, uses=explanation.uses)
