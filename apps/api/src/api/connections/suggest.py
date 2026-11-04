"""Explore's suggestions (Phase 5c, D-054): at most three, each with the reason it was picked.

Plain rules over the published graph, no model call, so the same reading gives the same three
and every reason is a real connection:

- **From your frontier** (PRD §10): ideas one published connection away from something you've
  explored, and not yet explored themselves. The connection is the "why this".
- **Before you've explored anything:** the best-connected ideas in your starting points, as a
  way in.

Never suggested: ideas in a starting point you asked to avoid (D-052), ideas you've hidden,
and kinds of node that aren't places to explore yet (passages, standing questions).

Choosing three, in order:
1. one **bridge**, if there is one: an idea outside your starting points, reached from inside
   them. Leading somewhere unchosen, with a reason, is the point of Explore (PRD principle 3);
2. the best of the rest, each from a different explored idea where possible, so the three
   reasons differ;
3. anything left, to fill the three.
"Best" is the most trustworthy connection first (curated, then reviewed by a person, then by
the AI judge alone), then the idea most tied to what you've explored, then name.
"""

from collections import defaultdict
from dataclasses import dataclass

LIMIT = 3
NOT_SUGGESTED = {"Passage", "StandingQuestion"}
REVIEW_ORDER = {"curated": 0, "human_reviewed": 1, "ai_reviewed": 2}


@dataclass(frozen=True)
class Idea:
    id: str
    label: str
    type: str
    starting_point: str


@dataclass(frozen=True)
class Link:
    edge_id: str
    source_id: str
    target_id: str
    review: str  # curated · human_reviewed · ai_reviewed


@dataclass(frozen=True)
class Suggestion:
    idea_id: str
    via_id: str | None  # the explored idea it connects to; None before any exploring
    link: Link | None  # the connection that is the reason; None before any exploring
    bridge: bool  # leads outside the reader's starting points
    degree: int  # published connections, the reason when there's no link


def suggest(
    ideas: dict[str, Idea],
    links: list[Link],
    *,
    explored: set[str],
    chosen: set[str],
    avoid: set[str],
    hidden: frozenset[str] = frozenset(),
    limit: int = LIMIT,
) -> list[Suggestion]:
    """Up to ``limit`` suggestions. ``chosen`` and ``avoid`` are starting points; an empty
    ``chosen`` means the reader hasn't picked any, so none count as outside."""
    neighbours: dict[str, list[tuple[str, Link]]] = defaultdict(list)
    for link in links:
        neighbours[link.source_id].append((link.target_id, link))
        neighbours[link.target_id].append((link.source_id, link))

    def open_to(idea_id: str) -> bool:
        idea = ideas.get(idea_id)
        return (
            idea is not None
            and idea_id not in explored
            and idea_id not in hidden
            and idea.type not in NOT_SUGGESTED
            and idea.starting_point not in avoid
        )

    def outside(idea_id: str) -> bool:
        return bool(chosen) and ideas[idea_id].starting_point not in chosen

    if not explored:
        return _first_steps(ideas, neighbours, chosen, open_to, limit)

    # Every way into the frontier, best reason first for each idea.
    ways: dict[str, list[Suggestion]] = defaultdict(list)
    for known in sorted(explored):
        for other, link in neighbours[known]:
            if open_to(other):
                ways[other].append(
                    Suggestion(
                        idea_id=other,
                        via_id=known,
                        link=link,
                        bridge=outside(other) and not outside(known),
                        degree=len(neighbours[other]),
                    )
                )

    def rank(s: Suggestion) -> tuple:
        ties_to_explored = len(ways[s.idea_id])
        return (REVIEW_ORDER[s.link.review], -ties_to_explored, ideas[s.idea_id].label, s.via_id)

    best = sorted((min(options, key=rank) for options in ways.values()), key=rank)
    picked: list[Suggestion] = []

    bridges = [
        min((o for o in ways[s.idea_id] if o.bridge), key=rank)
        for s in best
        if any(o.bridge for o in ways[s.idea_id])
    ]
    if bridges:
        picked.append(min(bridges, key=rank))

    def taken(s: Suggestion) -> bool:
        return any(p.idea_id == s.idea_id for p in picked)

    for s in best:
        if len(picked) < limit and not taken(s) and all(p.via_id != s.via_id for p in picked):
            picked.append(s)
    for s in best:
        if len(picked) < limit and not taken(s):
            picked.append(s)
    return picked


def _first_steps(ideas, neighbours, chosen, open_to, limit) -> list[Suggestion]:
    """Before any exploring: the best-connected ideas in the reader's starting points, one per
    starting point where possible."""
    pool = sorted(
        (
            i
            for i in ideas
            if open_to(i) and neighbours[i] and (not chosen or ideas[i].starting_point in chosen)
        ),
        key=lambda i: (-len(neighbours[i]), ideas[i].label),
    )
    picked: list[str] = []
    for i in pool:
        if len(picked) < limit and all(
            ideas[p].starting_point != ideas[i].starting_point for p in picked
        ):
            picked.append(i)
    for i in pool:
        if len(picked) < limit and i not in picked:
            picked.append(i)
    return [
        Suggestion(idea_id=i, via_id=None, link=None, bridge=False, degree=len(neighbours[i]))
        for i in picked
    ]
