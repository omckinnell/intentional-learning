"""Paths between two ideas through the published graph (Phase 4g, D-050).

Only published connections are walked, in either direction: "Locke contrasts with Hobbes" links
Hobbes to Locke as much as Locke to Hobbes. Paths are short (at most MAX_STEPS connections)
because a long chain says little about how two ideas relate. If there's no such path, the honest
answer is that they aren't connected yet.
"""

from collections import defaultdict
from dataclasses import dataclass

MAX_STEPS = 3
MAX_PATHS = 3


@dataclass(frozen=True)
class Link:
    edge_id: str
    source_id: str
    target_id: str
    ai_reviewed: bool  # published on the judge's word alone (D-048)


def find_paths(
    links: list[Link], start: str, end: str, *, max_steps: int = MAX_STEPS, limit: int = MAX_PATHS
) -> list[list[Link]]:
    """Up to ``limit`` simple paths from ``start`` to ``end``: shortest first, then those resting
    least on AI-reviewed connections."""
    if start == end:
        return []
    neighbours: dict[str, list[tuple[str, Link]]] = defaultdict(list)
    for link in links:
        neighbours[link.source_id].append((link.target_id, link))
        neighbours[link.target_id].append((link.source_id, link))

    found: list[list[Link]] = []

    def walk(node: str, path: list[Link], visited: set[str]) -> None:
        if node == end:
            found.append(list(path))
            return
        if len(path) == max_steps:
            return
        for nxt, link in neighbours[node]:
            if nxt not in visited:
                visited.add(nxt)
                path.append(link)
                walk(nxt, path, visited)
                path.pop()
                visited.discard(nxt)

    walk(start, [], {start})
    found.sort(
        key=lambda p: (len(p), sum(link.ai_reviewed for link in p), [link.edge_id for link in p])
    )
    return found[:limit]
