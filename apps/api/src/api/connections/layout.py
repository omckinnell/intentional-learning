"""Where each idea sits on the whole map (D-063): a force-directed layout, done here.

Connected ideas pull together, all ideas push apart, and each idea is drawn gently toward its
starting point's region, so the five starting points read as five neighbourhoods with bridges
running between them. Plain Python, no graph library: the graph is small (tens of ideas,
hundreds of connections) and a fixed seed makes the layout the same every time, so the map
doesn't rearrange itself between visits.
"""

import math
import random
from collections.abc import Sequence

SIZE = 1000.0  # positions are in a SIZE x SIZE square
ITERATIONS = 400
REGION_PULL = 0.04  # how strongly an idea is drawn toward its starting point's region


def region_centres(regions: Sequence[str]) -> dict[str, tuple[float, float]]:
    """The starting points' regions, evenly around a circle, the first at the top."""
    radius, mid = SIZE * 0.3, SIZE / 2
    return {
        r: (
            mid + radius * math.cos(2 * math.pi * i / len(regions) - math.pi / 2),
            mid + radius * math.sin(2 * math.pi * i / len(regions) - math.pi / 2),
        )
        for i, r in enumerate(regions)
    }


def layout(
    nodes: dict[str, str],
    edges: Sequence[tuple[str, str]],
    regions: Sequence[str],
    *,
    seed: int = 7,
    iterations: int = ITERATIONS,
) -> dict[str, tuple[float, float]]:
    """Positions for ``nodes`` (id -> its region), Fruchterman-Reingold style with a pull
    toward each node's region. Deterministic for the same inputs."""
    if not nodes:
        return {}
    rng = random.Random(seed)
    centres = region_centres(regions)
    ids = sorted(nodes)
    pos = {
        n: [
            centres[nodes[n]][0] + rng.uniform(-60, 60),
            centres[nodes[n]][1] + rng.uniform(-60, 60),
        ]
        for n in ids
    }
    # Ideal distance between ideas; 0.8 left 2 of 60 ideas crowded on the real graph, 0.55 left 16.
    k = math.sqrt(SIZE * SIZE / len(ids)) * 0.8
    # Sorted, so the order connections arrive in can't nudge the result.
    links = sorted({tuple(sorted((a, b))) for a, b in edges if a in pos and b in pos and a != b})
    temperature = SIZE / 10

    for _ in range(iterations):
        shift = {n: [0.0, 0.0] for n in ids}
        for i, a in enumerate(ids):
            for b in ids[i + 1 :]:
                dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
                distance = max(math.hypot(dx, dy), 0.01)
                push = k * k / distance
                shift[a][0] += dx / distance * push
                shift[a][1] += dy / distance * push
                shift[b][0] -= dx / distance * push
                shift[b][1] -= dy / distance * push
        for a, b in links:
            dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
            distance = max(math.hypot(dx, dy), 0.01)
            pull = distance * distance / k
            shift[a][0] -= dx / distance * pull
            shift[a][1] -= dy / distance * pull
            shift[b][0] += dx / distance * pull
            shift[b][1] += dy / distance * pull
        for n in ids:
            cx, cy = centres[nodes[n]]
            shift[n][0] += (cx - pos[n][0]) * REGION_PULL * k
            shift[n][1] += (cy - pos[n][1]) * REGION_PULL * k
            length = max(math.hypot(*shift[n]), 0.01)
            step = min(length, temperature)
            pos[n][0] = min(SIZE - 40, max(40, pos[n][0] + shift[n][0] / length * step))
            pos[n][1] = min(SIZE - 40, max(40, pos[n][1] + shift[n][1] / length * step))
        temperature = max(temperature * 0.985, 1.0)

    return fit(pos)


def fit(pos: dict[str, list[float]], margin: float = 70) -> dict[str, tuple[float, float]]:
    """Stretch the layout to fill the square, keeping its proportions."""
    xs, ys = [x for x, _ in pos.values()], [y for _, y in pos.values()]
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1.0)
    scale = (SIZE - 2 * margin) / span
    ox = margin + ((SIZE - 2 * margin) - (max(xs) - min(xs)) * scale) / 2
    oy = margin + ((SIZE - 2 * margin) - (max(ys) - min(ys)) * scale) / 2
    return {
        n: (round(ox + (x - min(xs)) * scale, 1), round(oy + (y - min(ys)) * scale, 1))
        for n, (x, y) in pos.items()
    }


def region_labels(
    positions: dict[str, tuple[float, float]], nodes: dict[str, str]
) -> dict[str, tuple[float, float, str]]:
    """Where to name each starting point: at the map's edge, in the direction its ideas sit
    from the centre, like a compass label, so names never sit on top of the network. The
    third value is the text anchor: start, middle or end."""
    groups: dict[str, list[tuple[float, float]]] = {}
    for n, (x, y) in positions.items():
        groups.setdefault(nodes[n], []).append((x, y))
    out = {}
    mid = SIZE / 2
    for r, ps in groups.items():
        cx, cy = sum(x for x, _ in ps) / len(ps), sum(y for _, y in ps) / len(ps)
        angle = math.atan2(cy - mid, cx - mid)
        x, y = mid + math.cos(angle) * SIZE * 0.47, mid + math.sin(angle) * SIZE * 0.47
        anchor = (
            "start" if math.cos(angle) < -0.35 else "end" if math.cos(angle) > 0.35 else "middle"
        )
        x = 12 if anchor == "start" else SIZE - 12 if anchor == "end" else x
        out[r] = (round(x, 1), round(min(SIZE - 14, max(36, y)), 1), anchor)
    return out
