"""Explore (Phase 5c, D-054): three suggestions, each with "why this", and a visible end.

``/explore`` is for anyone, and starts from the starting points alone. ``/me/explore`` starts
from what the signed-in reader has explored, and respects their avoid-list (D-052).
"""

import math
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from api.auth import CurrentUserId
from api.config import Settings
from api.connections.suggest import LIMIT, Idea, Link, suggest
from api.connections.threads import featured
from api.db.models import (
    Edge,
    Node,
    Passage,
    UserNodeState,
    UserPreference,
    UserStartingPoint,
)
from api.deps import app_settings, db_session
from api.routes.connections import VERBS, Review, review_of
from api.routes.threads import ThreadSummary, available, summary_of
from api.routes.works import api_key

router = APIRouter(tags=["explore"])

SessionDep = Annotated[Session, Depends(db_session)]
SettingsDep = Annotated[Settings, Depends(app_settings)]

WORDS_PER_MINUTE = 230


class SuggestedIdea(BaseModel):
    id: str
    label: str
    type: str
    summary: str
    date_label: str | None
    starting_point: str
    readable: bool


class Reason(BaseModel):
    """The connection a suggestion was reached by: "<source> <verb> <target>"."""

    connection_id: str
    source: str
    verb: str
    target: str
    explanation: str
    review: Review


class Suggestion(BaseModel):
    idea: SuggestedIdea
    via: SuggestedIdea | None  # the explored idea it's connected to
    reason: Reason | None  # None before any exploring: then it's a way in
    connections: int  # how many published connections the idea has
    bridge: bool  # leads outside the reader's starting points
    first_part: str | None  # for a readable work, the part to start with
    first_part_minutes: int | None  # its rough reading time


class Explore(BaseModel):
    suggestions: list[Suggestion]
    featured: ThreadSummary | None  # one bridge into somewhere new (D-056)
    explored: int  # how many ideas the reader has explored
    exhausted: bool  # fewer than three left to suggest from here


def first_parts(session: Session, work_ids: list[str]) -> dict[str, tuple[str, int]]:
    """Each readable work's first part, with its rough reading time in minutes."""
    if not work_ids:
        return {}
    first_seq = (
        select(Passage.work_id, func.min(Passage.seq).label("seq"))
        .where(Passage.work_id.in_(work_ids))
        .group_by(Passage.work_id)
        .subquery()
    )
    firsts = session.execute(
        select(Passage.work_id, Passage.part_key).join(
            first_seq, (Passage.work_id == first_seq.c.work_id) & (Passage.seq == first_seq.c.seq)
        )
    ).all()
    out = {}
    for work_id, part_key in firsts:
        words = session.scalar(
            select(
                func.sum(func.array_length(func.regexp_split_to_array(Passage.body, r"\s+"), 1))
            ).where(Passage.work_id == work_id, Passage.part_key == part_key)
        )
        out[work_id] = (api_key(part_key), max(1, math.ceil((words or 0) / WORDS_PER_MINUTE)))
    return out


def explore_for(
    session: Session,
    settings: Settings,
    *,
    explored: set[str],
    chosen: set[str],
    avoid: set[str],
    hidden: frozenset[str] = frozenset(),
) -> Explore:
    edges = {e.id: e for e in session.scalars(select(Edge).where(Edge.status == "published"))}
    nodes = {n.id: n for n in session.scalars(select(Node))}
    ideas = {n.id: Idea(n.id, n.label, n.type, n.starting_point) for n in nodes.values()}
    links = [Link(e.id, e.source_id, e.target_id, review_of(e)) for e in edges.values()]
    picked = suggest(
        ideas, links, explored=explored, chosen=chosen, avoid=avoid, hidden=hidden, limit=LIMIT
    )
    readable = set(
        session.scalars(
            select(Passage.work_id)
            .where(Passage.work_id.in_([*{p.idea_id for p in picked}, *explored]))
            .distinct()
        )
    )
    parts = first_parts(session, [p.idea_id for p in picked if p.idea_id in readable])

    def out(node_id: str) -> SuggestedIdea:
        n = nodes[node_id]
        return SuggestedIdea(
            id=n.id,
            label=n.label,
            type=n.type,
            summary=n.summary,
            date_label=n.date_label,
            starting_point=n.starting_point,
            readable=n.id in readable,
        )

    suggestions = []
    for p in picked:
        reason = None
        if p.link is not None:
            e = edges[p.link.edge_id]
            reason = Reason(
                connection_id=e.id,
                source=nodes[e.source_id].label,
                verb=VERBS[e.type],
                target=nodes[e.target_id].label,
                explanation=e.explanation,
                review=p.link.review,
            )
        part, minutes = parts.get(p.idea_id, (None, None))
        suggestions.append(
            Suggestion(
                idea=out(p.idea_id),
                via=out(p.via_id) if p.via_id else None,
                reason=reason,
                connections=p.degree,
                bridge=p.bridge,
                first_part=part,
                first_part_minutes=minutes,
            )
        )
    threads, thread_nodes, _steps, thread_readable = available(session, settings)
    bridge = featured(
        threads,
        {i: n.starting_point for i, n in thread_nodes.items()},
        explored=explored,
        chosen=chosen,
        avoid=avoid,
    )
    return Explore(
        suggestions=suggestions,
        featured=summary_of(bridge, thread_nodes, thread_readable) if bridge else None,
        explored=len(explored),
        exhausted=len(suggestions) < LIMIT,
    )


@router.get("/explore", response_model=Explore)
def explore(session: SessionDep, settings: SettingsDep) -> Explore:
    """For signed-out readers: a way into each starting point."""
    return explore_for(session, settings, explored=set(), chosen=set(), avoid=set())


@router.get("/me/explore", response_model=Explore)
def my_explore(user_id: CurrentUserId, session: SessionDep, settings: SettingsDep) -> Explore:
    user_uuid = uuid.UUID(str(user_id))
    states = session.execute(
        select(UserNodeState.node_id, UserNodeState.hidden).where(
            UserNodeState.user_id == user_uuid,
            or_(
                UserNodeState.seen_at.is_not(None),
                UserNodeState.read_at.is_not(None),
                UserNodeState.hidden,
            ),
        )
    ).all()
    chosen = set(
        session.scalars(
            select(UserStartingPoint.starting_point).where(UserStartingPoint.user_id == user_uuid)
        )
    )
    preference = session.get(UserPreference, user_uuid)
    return explore_for(
        session,
        settings,
        explored={node_id for node_id, hidden in states if not hidden},
        chosen=chosen,
        avoid=set(preference.avoid_topics) if preference else set(),
        hidden=frozenset(node_id for node_id, hidden in states if hidden),
    )
