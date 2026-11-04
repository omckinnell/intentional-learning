"""Threads and bridges (D-056): short routes through the graph, each step a reviewed connection."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config import Settings
from api.connections.threads import Step, Thread, is_bridge, load_threads, step_between
from api.db.models import Edge, Node, Passage
from api.deps import app_settings, db_session
from api.routes.connections import ConnectionCard, build_cards, review_of

router = APIRouter(prefix="/threads", tags=["threads"])

SessionDep = Annotated[Session, Depends(db_session)]
SettingsDep = Annotated[Settings, Depends(app_settings)]


class Stop(BaseModel):
    id: str
    label: str
    type: str
    summary: str
    starting_point: str
    readable: bool


class ThreadSummary(BaseModel):
    id: str
    title: str
    premise: str
    bridge: bool  # starts in one starting point and ends in another
    from_point: str  # the first stop's starting point
    to_point: str  # the last stop's
    stops: list[Stop]


class ThreadDetail(ThreadSummary):
    steps: list[ConnectionCard]  # steps[i] joins stops[i] and stops[i + 1]


def threads_path(settings: Settings):
    return settings.content_dir / "threads" / "threads.json"


def graph_steps(session: Session) -> list[Step]:
    return [
        Step(e.id, e.source_id, e.target_id, review_of(e) == "curated")
        for e in session.scalars(select(Edge).where(Edge.status == "published"))
    ]


def walkable(threads: list[Thread], steps: list[Step], nodes: dict[str, Node]) -> list[Thread]:
    """Threads whose every stop and step is still in the published graph. One that isn't (a
    connection was withdrawn, say) is left out rather than shown with a gap."""
    return [
        t
        for t in threads
        if all(s in nodes for s in t.stops)
        and all(step_between(steps, a, b) for a, b in zip(t.stops, t.stops[1:], strict=False))
    ]


def summary_of(thread: Thread, nodes: dict[str, Node], readable: set[str]) -> ThreadSummary:
    stops = [
        Stop(
            id=n.id,
            label=n.label,
            type=n.type,
            summary=n.summary,
            starting_point=n.starting_point,
            readable=n.id in readable,
        )
        for n in (nodes[s] for s in thread.stops)
    ]
    return ThreadSummary(
        id=thread.id,
        title=thread.title,
        premise=thread.premise,
        bridge=is_bridge(thread, {s.id: s.starting_point for s in stops}),
        from_point=stops[0].starting_point,
        to_point=stops[-1].starting_point,
        stops=stops,
    )


def available(session: Session, settings: Settings):
    """The walkable threads, with the nodes and steps they need."""
    steps = graph_steps(session)
    nodes = {n.id: n for n in session.scalars(select(Node))}
    readable = set(session.scalars(select(Passage.work_id).distinct()))
    return walkable(load_threads(threads_path(settings)), steps, nodes), nodes, steps, readable


@router.get("", response_model=list[ThreadSummary])
def list_threads(session: SessionDep, settings: SettingsDep) -> list[ThreadSummary]:
    threads, nodes, _steps, readable = available(session, settings)
    return [summary_of(t, nodes, readable) for t in threads]


@router.get("/{thread_id}", response_model=ThreadDetail)
def get_thread(thread_id: str, session: SessionDep, settings: SettingsDep) -> ThreadDetail:
    threads, nodes, steps, readable = available(session, settings)
    thread = next((t for t in threads if t.id == thread_id), None)
    if thread is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No thread {thread_id!r}")
    edges = [
        session.get(Edge, step_between(steps, a, b).edge_id)
        for a, b in zip(thread.stops, thread.stops[1:], strict=False)
    ]
    return ThreadDetail(
        **summary_of(thread, nodes, readable).model_dump(), steps=build_cards(session, edges)
    )
