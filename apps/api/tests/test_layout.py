"""The whole map's layout (D-063): deterministic, in bounds, connected ideas near each other."""

import math

from api.connections.layout import SIZE, layout

REGIONS = ("a", "b", "c")
NODES = {f"{r}{i}": r for r in REGIONS for i in range(6)}
EDGES = [(f"{r}{i}", f"{r}{i + 1}") for r in REGIONS for i in range(5)] + [("a0", "b0")]


def distance(pos, x, y) -> float:
    return math.dist(pos[x], pos[y])


def test_the_layout_is_the_same_every_time_and_stays_in_bounds():
    first = layout(NODES, EDGES, REGIONS)
    assert first == layout(NODES, list(reversed(EDGES)), REGIONS)
    assert set(first) == set(NODES)
    assert all(0 <= x <= SIZE and 0 <= y <= SIZE for x, y in first.values())


def test_connected_ideas_and_shared_regions_sit_closer():
    pos = layout(NODES, EDGES, REGIONS)
    linked = sum(distance(pos, a, b) for a, b in EDGES) / len(EDGES)
    everyone = [distance(pos, x, y) for x in NODES for y in NODES if x < y]
    assert linked < sum(everyone) / len(everyone)
    same = distance(pos, "a2", "a4")
    other = distance(pos, "a2", "c2")
    assert same < other


def test_an_empty_graph_has_no_layout():
    assert layout({}, [], REGIONS) == {}
