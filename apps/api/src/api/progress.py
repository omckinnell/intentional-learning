"""Personal progress (D-066): your map, milestones and reading streak. Only ever yours.

The founder's rule: game-like rewards for learning are welcome, but people are never compared
with each other. So nothing here is ranked against anyone, shared, or pushed as a notification,
and a missed day never scolds: the streak just starts again.

Everything is computed from what the overlay already records (D-003), plus one date per day
the reader was active (UserActivityDay).
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.db.models import Edge, Node, UserActivityDay


def record_activity(session: Session, user_uuid) -> None:
    """Note that the reader did something today. Once a day is enough; the caller commits."""
    session.execute(
        insert(UserActivityDay)
        .values(user_id=user_uuid, day=func.current_date())
        .on_conflict_do_nothing()
    )


@dataclass(frozen=True)
class Streak:
    current: int  # consecutive days up to today, or up to yesterday if today hasn't started
    best: int
    today: bool  # already active today


def streak(days: Iterable[date], today: date) -> Streak:
    """A run of consecutive active days. Until today is over, a run ending yesterday still
    counts, so the number never drops in the middle of a day the reader may yet read."""
    active = set(days)
    best = run = 0
    previous = None
    for day in sorted(active):
        run = run + 1 if previous is not None and day - previous == timedelta(days=1) else 1
        best = max(best, run)
        previous = day
    current = 0
    day = today if today in active else today - timedelta(days=1)
    while day in active:
        current += 1
        day -= timedelta(days=1)
    return Streak(current=current, best=best, today=today in active)


@dataclass(frozen=True)
class Milestone:
    id: str
    title: str
    how: str  # how to earn it, shown while it's still ahead
    done: int  # progress so far
    target: int

    @property
    def earned(self) -> bool:
        return self.done >= self.target


def milestones(
    *,
    explored: set[str],
    starting_point: dict[str, str],
    links: Sequence[tuple[str, str]],
    threads: Sequence[Sequence[str]],
    total_ideas: int,
    kept: int,
    reflections: int,
    best_streak: int,
) -> list[Milestone]:
    """Every milestone with the reader's progress toward it, earned or not."""
    regions = {starting_point[i] for i in explored if i in starting_point}
    crossed = any(
        a in explored
        and b in explored
        and starting_point.get(a) is not None
        and starting_point.get(a) != starting_point.get(b)
        for a, b in links
    )
    walked = sum(1 for t in threads if t and all(stop in explored for stop in t))
    n = len(explored)

    def tier(target: int) -> int:
        return min(target, total_ideas) if total_ideas else target

    return [
        Milestone("first_light", "First light", "Open any idea.", min(n, 1), 1),
        Milestone("mapmaker", "Mapmaker", "Explore 10 ideas.", n, tier(10)),
        Milestone("cartographer", "Cartographer", "Explore 25 ideas.", n, tier(25)),
        Milestone("atlas", "Atlas", "Explore 50 ideas.", n, tier(50)),
        Milestone(
            "five_doors",
            "All five doors",
            "Explore an idea in every starting point.",
            len(regions),
            5,
        ),
        Milestone(
            "bridge_crosser",
            "Bridge crosser",
            "Explore both ends of a connection between two starting points.",
            int(crossed),
            1,
        ),
        Milestone(
            "thread_walker",
            "Thread walker",
            "Explore every stop of a thread.",
            walked,
            1,
        ),
        Milestone("keeper", "Keeper", "Keep 10 things in your commonplace book.", kept, 10),
        Milestone("second_thoughts", "Second thoughts", "Write a reflection.", reflections, 1),
        Milestone(
            "week_of_reading", "A week of reading", "Read on 7 days in a row.", best_streak, 7
        ),
    ]


def map_ideas(session: Session) -> tuple[dict[str, str], list[tuple[str, str]]]:
    """The ideas on the map (id -> starting point) and its published connections."""
    links = list(
        session.execute(select(Edge.source_id, Edge.target_id).where(Edge.status == "published"))
    )
    ids = {a for a, _ in links} | {b for _, b in links}
    rows = session.execute(select(Node.id, Node.starting_point).where(Node.id.in_(ids)))
    points = {node_id: point for node_id, point in rows}
    return points, [(a, b) for a, b in links]
