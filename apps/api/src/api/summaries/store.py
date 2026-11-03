"""Orientations live in content/summaries/<work_id>.json, committed and reviewed (D-038).

Generated once, offline. The founder reviews a sample of each work's orientations (about 10%,
at least three) with a yes or no. A work's orientations are shown to readers only once every
sampled one is a yes; any no holds back the whole work until it's fixed. Orientations that fail
their own checks (no interpretation, too long) are never shown. A quote is optional.
"""

import json
import math
import random
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from api.companion.answer import CompanionAnswer
from api.db.vocab import LEVELS
from api.summaries.generate import PartResult

SAMPLE_SHARE = 0.10
SAMPLE_MIN = 3
VERDICTS = ("yes", "no")


def summary_id(part_key: str, level: str) -> str:
    return f"{part_key or 'all'}/{level}"


@dataclass
class Orientation:
    part_key: str
    part_label: str | None
    level: str
    answer: CompanionAnswer
    flags: list[str] = field(default_factory=list)
    removed_quotes: int = 0
    removed_refs: int = 0

    @property
    def id(self) -> str:
        return summary_id(self.part_key, self.level)


@dataclass
class WorkSummaries:
    work_id: str
    model: str
    effort: str
    generated_on: str
    orientations: dict[str, Orientation] = field(default_factory=dict)  # by id, reading order
    sample: list[str] = field(default_factory=list)
    verdicts: dict[str, str] = field(default_factory=dict)  # id -> "yes" | "no"
    notes: dict[str, str] = field(default_factory=dict)  # id -> why, for a "no"

    @property
    def review_status(self) -> str:
        """ "approved" once every sampled orientation is a yes; "rejected" on any no."""
        if any(self.verdicts.get(i) == "no" for i in self.sample):
            return "rejected"
        if self.sample and all(self.verdicts.get(i) == "yes" for i in self.sample):
            return "approved"
        return "pending"

    def shown(self) -> list[Orientation]:
        """The orientations readers may see."""
        if self.review_status != "approved":
            return []
        return [o for o in self.orientations.values() if not o.flags]

    def add(self, part: PartResult) -> None:
        for level in LEVELS:
            result = part.levels[level]
            o = Orientation(
                part_key=part.part_key,
                part_label=part.part_label,
                level=level,
                answer=result.answer,
                flags=result.flags(level),
                removed_quotes=len(result.removed_quotes),
                removed_refs=len(result.removed_refs),
            )
            self.orientations[o.id] = o

    def draw_sample(self) -> None:
        """Pick the review sample: the same ids for the same work every time it's drawn."""
        ids = sorted(self.orientations)
        size = min(len(ids), max(SAMPLE_MIN, math.ceil(len(ids) * SAMPLE_SHARE)))
        picked = set(random.Random(self.work_id).sample(ids, size))
        self.sample = [i for i in self.orientations if i in picked]  # in reading order


def new_work(work_id: str, model: str, effort: str) -> WorkSummaries:
    return WorkSummaries(work_id, model, effort, date.today().isoformat())


def to_json(work: WorkSummaries) -> dict[str, Any]:
    return {
        "work_id": work.work_id,
        "generated": {"model": work.model, "effort": work.effort, "on": work.generated_on},
        "review": {"sample": work.sample, "verdicts": work.verdicts, "notes": work.notes},
        "orientations": [
            {
                "part_key": o.part_key,
                "part_label": o.part_label,
                "level": o.level,
                "flags": o.flags,
                "checks": {"quotes_removed": o.removed_quotes, "citations_removed": o.removed_refs},
                "blocks": [b.model_dump() for b in o.answer.blocks],
            }
            for o in work.orientations.values()
        ],
    }


def from_json(data: dict[str, Any]) -> WorkSummaries:
    work = WorkSummaries(
        work_id=data["work_id"],
        model=data["generated"]["model"],
        effort=data["generated"]["effort"],
        generated_on=data["generated"]["on"],
        sample=data["review"]["sample"],
        verdicts=data["review"]["verdicts"],
        notes=data["review"].get("notes", {}),
    )
    for o in data["orientations"]:
        orientation = Orientation(
            part_key=o["part_key"],
            part_label=o["part_label"],
            level=o["level"],
            answer=CompanionAnswer(answerable=True, blocks=o["blocks"]),
            flags=o["flags"],
            removed_quotes=o["checks"]["quotes_removed"],
            removed_refs=o["checks"]["citations_removed"],
        )
        work.orientations[orientation.id] = orientation
    bad = {v for v in work.verdicts.values()} - set(VERDICTS)
    if bad:
        raise ValueError(f"{work.work_id}: verdicts must be yes or no, not {sorted(bad)}")
    return work


def path_for(summaries_dir: Path, work_id: str) -> Path:
    return summaries_dir / f"{work_id}.json"


def load_all(summaries_dir: Path) -> list[WorkSummaries]:
    return [
        from_json(json.loads(p.read_text(encoding="utf-8")))
        for p in sorted(summaries_dir.glob("*.json"))
    ]


def save(summaries_dir: Path, work: WorkSummaries) -> Path:
    path = path_for(summaries_dir, work.work_id)
    path.write_text(json.dumps(to_json(work), indent=2, ensure_ascii=False) + "\n", "utf-8")
    return path
