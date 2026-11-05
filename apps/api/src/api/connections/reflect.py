"""Reflect (Phase 6b, D-059): one passage and one question a day, nothing required.

Prompts are written in ``content/reflect/prompts.json``: a passage in the library, a short
excerpt of it (verbatim), and a curated connection whose **open question** (D-021) is the
question asked. Only the pairing is authored; the words are the source's and the question is
the reviewed graph's.

Which one a reader sees is fixed for the day, so Reflect isn't a feed to refresh:
- on alternate days, if they have an **idea to carry** at least two days old (D-057), Reflect
  brings one back and asks whether it still holds (the PRD §7 journey's last step);
- otherwise a prompt from a work they **kept** a passage from, else one they've **read**, else
  any. Within that group the day decides.
"""

import hashlib
import json
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Literal

CARRY_AFTER_DAYS = 2


@dataclass(frozen=True)
class Prompt:
    id: str
    work_id: str
    ref: str
    excerpt: str
    connection: str  # edge id; its open_question is the question


@dataclass(frozen=True)
class Carried:
    entry_id: str
    body: str
    kept_at: datetime


@dataclass(frozen=True)
class Choice:
    why: Literal["carried", "kept", "read", "today"]
    prompt: Prompt | None = None
    carried: Carried | None = None


def load_prompts(path: Path) -> list[Prompt]:
    return [Prompt(**p) for p in json.loads(path.read_text())]


def day_pick(items: list, seed: str, today: date):
    """The same item all day for the same reader; a different one most days."""
    digest = hashlib.sha256(f"{seed}:{today.isoformat()}".encode()).digest()
    return items[int.from_bytes(digest[:8], "big") % len(items)]


def choose(
    prompts: list[Prompt],
    *,
    today: date,
    seed: str,
    kept_works: set[str] = frozenset(),
    read_works: set[str] = frozenset(),
    carried: list[Carried] = (),
) -> Choice | None:
    ready = [c for c in carried if (today - c.kept_at.date()).days >= CARRY_AFTER_DAYS]
    if ready and today.toordinal() % 2 == 0:
        return Choice(
            "carried", carried=day_pick(sorted(ready, key=lambda c: c.kept_at), seed, today)
        )
    for why, works in (("kept", kept_works), ("read", read_works)):
        group = [p for p in prompts if p.work_id in works]
        if group:
            return Choice(why, prompt=day_pick(group, seed, today))
    return Choice("today", prompt=day_pick(prompts, seed, today)) if prompts else None
