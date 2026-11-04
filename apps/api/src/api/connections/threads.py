"""Threads and bridges (Phase 5e, D-056).

A thread is a short route through the graph: 3-6 stops, each joined to the next by a published
connection whose explanation says why it leads on (PRD §6). A **bridge** is a thread that starts
in one starting point and ends in another (PRD §10).

Threads are written by hand in ``content/threads/threads.json``: a title, a one-line premise and
the stops. Only the order is authored; every "why next" is the connection's own reviewed
explanation, so a thread can't say anything the graph doesn't. ``check`` holds them to that.
"""

import json
from dataclasses import dataclass
from pathlib import Path

MIN_STOPS, MAX_STOPS = 3, 6


@dataclass(frozen=True)
class Thread:
    id: str
    title: str
    premise: str
    stops: tuple[str, ...]


@dataclass(frozen=True)
class Step:
    """One published connection between neighbouring stops, from the graph."""

    edge_id: str
    source_id: str
    target_id: str
    curated: bool


def load_threads(path: Path) -> list[Thread]:
    return [
        Thread(t["id"], t["title"], t["premise"], tuple(t["stops"]))
        for t in json.loads(path.read_text())
    ]


def step_between(steps: list[Step], a: str, b: str) -> Step | None:
    """The connection joining two stops, either way round; curated first, then by id."""
    joining = [s for s in steps if {s.source_id, s.target_id} == {a, b}]
    return min(joining, key=lambda s: (not s.curated, s.edge_id), default=None)


def check(threads: list[Thread], steps: list[Step], *, curated_only: bool = True) -> list[str]:
    """Problems with the threads, as sentences; empty when they're all sound."""
    problems = []
    if len({t.id for t in threads}) != len(threads):
        problems.append("Thread ids repeat")
    for t in threads:
        if not MIN_STOPS <= len(t.stops) <= MAX_STOPS:
            problems.append(f"{t.id}: {len(t.stops)} stops, not {MIN_STOPS}-{MAX_STOPS}")
        if len(set(t.stops)) != len(t.stops):
            problems.append(f"{t.id}: a stop repeats")
        for a, b in zip(t.stops, t.stops[1:], strict=False):
            step = step_between(steps, a, b)
            if step is None:
                problems.append(f"{t.id}: no published connection between {a} and {b}")
            elif curated_only and not step.curated:
                problems.append(f"{t.id}: {a} to {b} rests on an AI-reviewed connection")
    return problems


def is_bridge(thread: Thread, starting_point: dict[str, str]) -> bool:
    return starting_point[thread.stops[0]] != starting_point[thread.stops[-1]]


def featured(
    threads: list[Thread],
    starting_point: dict[str, str],
    *,
    explored: set[str],
    chosen: set[str],
    avoid: set[str],
) -> Thread | None:
    """The one bridge Explore features for this reader, or None.

    It leads from a starting point they chose into one they didn't (any bridge, if they haven't
    chosen), never touches a starting point they avoid (D-052), and isn't already walked end to
    end. Bridges that start somewhere they've been come first, then those with most left to
    see, then the order they're written in.
    """
    order = {t.id: i for i, t in enumerate(threads)}

    def fits(t: Thread) -> bool:
        first, last = starting_point[t.stops[0]], starting_point[t.stops[-1]]
        return (
            is_bridge(t, starting_point)
            and not any(starting_point[s] in avoid for s in t.stops)
            and not all(s in explored for s in t.stops)
            and (not chosen or (first in chosen and last not in chosen))
        )

    return min(
        (t for t in threads if fits(t)),
        key=lambda t: (
            t.stops[0] not in explored,
            sum(s in explored for s in t.stops),
            order[t.id],
        ),
        default=None,
    )
