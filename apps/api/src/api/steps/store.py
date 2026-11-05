"""Step notes live in content/steps/<work_id>.json, generated offline and committed (D-064).

Each file keeps the steps' boundaries as well as their notes, so a note always sits beside the
passages it was written for. A note flagged by its own checks (too long, empty) is never shown;
its step still is.
"""

import json
from dataclasses import asdict, dataclass, field
from datetime import date
from functools import lru_cache
from pathlib import Path


@dataclass
class StepNote:
    refs: list[str]
    note: str | None
    flags: list[str] = field(default_factory=list)

    @property
    def shown(self) -> str | None:
        return self.note if self.note and not self.flags else None


@dataclass
class WorkSteps:
    work_id: str
    model: str
    generated_on: str
    parts: dict[str, list[StepNote]]  # part key ("" for a work without parts) -> its steps


def path_for(directory: Path, work_id: str) -> Path:
    return directory / f"{work_id}.json"


def save(directory: Path, steps: WorkSteps) -> Path:
    path = path_for(directory, steps.work_id)
    data = {
        "work_id": steps.work_id,
        "model": steps.model,
        "generated_on": steps.generated_on,
        "parts": {key: [asdict(s) for s in notes] for key, notes in steps.parts.items()},
    }
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    return path


def new_work(work_id: str, model: str) -> WorkSteps:
    return WorkSteps(work_id, model, date.today().isoformat(), {})


@lru_cache(maxsize=32)
def _read(path: str, mtime: float) -> WorkSteps | None:
    data = json.loads(Path(path).read_text())
    return WorkSteps(
        work_id=data["work_id"],
        model=data["model"],
        generated_on=data["generated_on"],
        parts={k: [StepNote(**s) for s in v] for k, v in data["parts"].items()},
    )


def load(directory: Path, work_id: str) -> WorkSteps | None:
    """The work's stored steps, or None if none have been generated. Re-read when the file
    changes."""
    path = path_for(directory, work_id)
    if not path.exists():
        return None
    return _read(str(path), path.stat().st_mtime)
