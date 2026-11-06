"""The signed-in reader."""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.accounts import ensure_user
from api.auth import CurrentUserId
from api.db.models import Edge, Node, Passage, User, UserNodeState, UserReadingPosition, Work
from api.deps import db_session
from api.progress import map_ideas, record_activity

router = APIRouter(tags=["me"])


class Me(BaseModel):
    id: uuid.UUID
    display_name: str | None
    created_at: datetime


@router.get("/me", response_model=Me)
def me(user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]) -> Me:
    """The reader's account, created on first sign-in. Holds no email (D-026)."""
    user_uuid = ensure_user(session, user_id)
    session.commit()
    user = session.get(User, user_uuid)
    return Me(id=user.id, display_name=user.display_name, created_at=user.created_at)


class ExploredIn(BaseModel):
    node_id: str
    how: Literal["seen", "read"] = "seen"  # opened its page, or read its text


class Explored(BaseModel):
    """Ideas the reader has explored: the solid nodes on their map (D-005, D-051)."""

    ids: list[str]


@router.get("/me/explored", response_model=Explored)
def explored(user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]) -> Explored:
    ids = session.scalars(
        select(UserNodeState.node_id).where(
            UserNodeState.user_id == uuid.UUID(str(user_id)),
            or_(UserNodeState.seen_at.is_not(None), UserNodeState.read_at.is_not(None)),
        )
    )
    return Explored(ids=sorted(ids))


class ExploredResult(BaseModel):
    """For the "new on your map" moment (D-066)."""

    new: bool  # the first time this reader has explored this idea
    explored: int  # ideas on the map they've now explored
    total: int  # ideas on the map


@router.post("/me/explored", response_model=ExploredResult)
def mark_explored(
    body: ExploredIn, user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]
) -> ExploredResult:
    """Record that the reader has explored an idea. Only for signed-in readers, and only kept
    in their own overlay (D-003); first visits are kept, later ones don't overwrite them."""
    if session.get(Node, body.node_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No idea {body.node_id!r}")
    user_uuid = ensure_user(session, user_id)
    before = explored_ids(session, user_uuid)
    mark(session, user_uuid, body.node_id, body.how)
    record_activity(session, user_uuid)
    session.commit()
    points, _ = map_ideas(session)
    after = before | {body.node_id}
    return ExploredResult(
        new=body.node_id not in before and body.node_id in points,
        explored=len(after & points.keys()),
        total=len(points),
    )


def explored_ids(session: Session, user_uuid: uuid.UUID) -> set[str]:
    return set(
        session.scalars(
            select(UserNodeState.node_id).where(
                UserNodeState.user_id == user_uuid,
                or_(UserNodeState.seen_at.is_not(None), UserNodeState.read_at.is_not(None)),
            )
        )
    )


def mark(
    session: Session, user_uuid: uuid.UUID, node_id: str, how: Literal["seen", "read"]
) -> None:
    """Upsert the reader's state for an idea, keeping the first visit of each kind."""
    column = UserNodeState.seen_at if how == "seen" else UserNodeState.read_at
    statement = insert(UserNodeState).values(
        user_id=user_uuid, node_id=node_id, **{column.key: func.now()}
    )
    session.execute(
        statement.on_conflict_do_update(
            index_elements=[UserNodeState.user_id, UserNodeState.node_id],
            set_={column.key: func.coalesce(column, statement.excluded[column.key])},
        )
    )


class ReadingIn(BaseModel):
    work_id: str
    part_key: str


class Continue(BaseModel):
    """The part the reader opened most recently: Today's "continue reading" card (5b)."""

    work_id: str
    work_title: str
    part_key: str
    part_label: str | None
    starting_point: str


@router.post("/me/reading", status_code=status.HTTP_204_NO_CONTENT)
def record_reading(
    body: ReadingIn, user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]
) -> None:
    """Record the part the reader just opened. Opening a part also counts as reading the work,
    for their map (D-051). One position per work; the latest visit wins."""
    exists = session.scalar(
        select(Passage.id)
        .where(Passage.work_id == body.work_id, Passage.part_key == body.part_key)
        .limit(1)
    )
    if exists is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such part")
    user_uuid = ensure_user(session, user_id)
    statement = insert(UserReadingPosition).values(
        user_id=user_uuid, work_id=body.work_id, part_key=body.part_key
    )
    session.execute(
        statement.on_conflict_do_update(
            index_elements=[UserReadingPosition.user_id, UserReadingPosition.work_id],
            set_={"part_key": body.part_key, "updated_at": func.now()},
        )
    )
    mark(session, user_uuid, body.work_id, "read")
    record_activity(session, user_uuid)
    session.commit()


@router.get("/me/continue", response_model=Continue | None)
def continue_reading(
    user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]
) -> Continue | None:
    """Where to pick up, or null if the reader hasn't opened anything yet."""
    row = session.execute(
        select(UserReadingPosition, Work.title, Node.starting_point)
        .join(Work, Work.node_id == UserReadingPosition.work_id)
        .join(Node, Node.id == Work.node_id)
        .where(UserReadingPosition.user_id == uuid.UUID(str(user_id)))
        .order_by(UserReadingPosition.updated_at.desc())
        .limit(1)
    ).first()
    if row is None:
        return None
    position, title, starting_point = row
    label = session.scalar(
        select(Passage.part_label)
        .where(Passage.work_id == position.work_id, Passage.part_key == position.part_key)
        .limit(1)
    )
    return Continue(
        work_id=position.work_id,
        work_title=title,
        part_key=position.part_key,
        part_label=label,
        starting_point=starting_point,
    )


class MapIdea(BaseModel):
    id: str
    label: str
    type: str
    starting_point: str


class MyMap(BaseModel):
    """The reader's map (D-062): where to centre it, what they've explored, and the frontier."""

    centre: str | None  # the idea explored most recently; None before any exploring
    explored: list[MapIdea]
    frontier: list[MapIdea]  # unexplored ideas one published connection from an explored one


@router.get("/me/map", response_model=MyMap)
def my_map(user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]) -> MyMap:
    last_visit = func.greatest(UserNodeState.seen_at, UserNodeState.read_at)
    rows = session.execute(
        select(UserNodeState.node_id, last_visit)
        .where(
            UserNodeState.user_id == uuid.UUID(str(user_id)),
            or_(UserNodeState.seen_at.is_not(None), UserNodeState.read_at.is_not(None)),
        )
        .order_by(last_visit.desc(), UserNodeState.node_id)
    ).all()
    explored = [node_id for node_id, _ in rows]
    seen = set(explored)
    frontier: set[str] = set()
    for source, target in session.execute(
        select(Edge.source_id, Edge.target_id).where(Edge.status == "published")
    ):
        if source in seen and target not in seen:
            frontier.add(target)
        if target in seen and source not in seen:
            frontier.add(source)
    nodes = {n.id: n for n in session.scalars(select(Node).where(Node.id.in_(seen | frontier)))}

    def ideas(ids) -> list[MapIdea]:
        return sorted(
            (
                MapIdea(id=n.id, label=n.label, type=n.type, starting_point=n.starting_point)
                for n in (nodes[i] for i in ids if i in nodes)
            ),
            key=lambda i: i.label,
        )

    return MyMap(
        centre=explored[0] if explored else None, explored=ideas(seen), frontier=ideas(frontier)
    )


class WorkProgress(BaseModel):
    """How far into a work the reader has got, for its cover (D-067)."""

    work_id: str
    part_key: str
    part_index: int  # 0-based position of the part last opened
    parts_total: int


@router.get("/me/reading", response_model=list[WorkProgress])
def reading_progress(
    user_id: CurrentUserId, session: Annotated[Session, Depends(db_session)]
) -> list[WorkProgress]:
    """Every work the reader has opened, with the part they reached, latest first."""
    positions = session.scalars(
        select(UserReadingPosition)
        .where(UserReadingPosition.user_id == uuid.UUID(str(user_id)))
        .order_by(UserReadingPosition.updated_at.desc())
    ).all()
    out = []
    for position in positions:
        keys = list(
            dict.fromkeys(
                session.scalars(
                    select(Passage.part_key)
                    .where(Passage.work_id == position.work_id)
                    .order_by(Passage.seq)
                )
            )
        )
        if position.part_key in keys:
            out.append(
                WorkProgress(
                    work_id=position.work_id,
                    part_key=position.part_key or "all",
                    part_index=keys.index(position.part_key),
                    parts_total=len(keys),
                )
            )
    return out
