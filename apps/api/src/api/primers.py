"""Idea primers (D-069): what an idea is, before what it connects to.

A connection only means something when the reader knows both ends, and most ideas on the map
can't be read in the library (events, concepts, schools). So each idea can have a short
primer in ``content/primers/<node id>.json``: four short parts in the guide's words, every
claim labelled and cited by the same rules as Understand's explainers (D-060), so source text
and interpretation stay apart. Primers are written and checked ahead of time, never generated
when a page opens.
"""

import json
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from api.understand import Claim, LibraryLink

PART_IDS = ("what", "story", "mattered", "debate")
REQUIRED = ("what", "story", "mattered")  # "debate" only where people really disagree
MAX_WORDS = 280  # a screen or two on a phone: a primer, not a textbook (D-017)

# Headings by the idea's type; anything not listed uses the default.
HEADINGS = {
    "default": {
        "what": "In brief",
        "story": "What happened",
        "mattered": "Why it mattered",
        "debate": "Where people disagree",
    },
    "Person": {
        "what": "In brief",
        "story": "Life and work",
        "mattered": "Why it mattered",
        "debate": "Where people disagree",
    },
}


def headings_for(node_type: str) -> dict[str, str]:
    return HEADINGS.get(node_type, HEADINGS["default"])


class PrimerPart(BaseModel):
    part: Literal["what", "story", "mattered", "debate"]
    claims: list[Claim] = Field(min_length=1)


class Primer(BaseModel):
    id: str  # the idea's node id, and the file's name
    as_of: date  # when the facts were last checked
    review_by: date
    parts: list[PrimerPart]
    library: list[LibraryLink] = Field(default_factory=list)  # texts we hold, to read next


def load_primer(directory: Path, node_id: str) -> Primer | None:
    path = directory / f"{node_id}.json"
    if not path.is_file():
        return None
    return Primer.model_validate(json.loads(path.read_text()))


def load_primers(directory: Path) -> list[Primer]:
    return [
        Primer.model_validate(json.loads(path.read_text()))
        for path in sorted(directory.glob("*.json"))
    ]


def words(primer: Primer) -> int:
    return sum(len(c.text.split()) for p in primer.parts for c in p.claims)


def problems(primer: Primer, file_stem: str | None = None) -> list[str]:
    """What breaks a primer's shape; empty when sound. Labels and a citation on every claim
    are already enforced by the model."""
    found = []
    order = tuple(p.part for p in primer.parts)
    if order not in (PART_IDS, REQUIRED):
        found.append(f"{primer.id}: parts must be {', '.join(REQUIRED)}, then optionally debate")
    if file_stem is not None and file_stem != primer.id:
        found.append(f"{primer.id}: file is named {file_stem!r}")
    if primer.review_by <= primer.as_of:
        found.append(f"{primer.id}: review_by must come after as_of")
    if words(primer) > MAX_WORDS:
        found.append(f"{primer.id}: {words(primer)} words, more than {MAX_WORDS}")
    debate = next((p for p in primer.parts if p.part == "debate"), None)
    if debate and not any(c.label in ("disputed", "interpretation") for c in debate.claims):
        found.append(f"{primer.id}: the debate part shows no disagreement or interpretation")
    return found
