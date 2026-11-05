"""Understand: standing questions (Phase 6c, D-006, D-060).

Each standing question is a maintained explainer in ``content/understand/<id>.json``, following
the PRD's fixed seven-part structure. Every claim carries one of four labels and at least one
source, so a reader can always tell established fact from dispute, interpretation and
speculation, and check it (PRD §7; the Phase 6 exit test). Sources are mainly public US
government material (D-006); journalism is linked, never reproduced.
"""

import json
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl

from api.db.vocab import STARTING_POINTS

PARTS = (
    ("what", "What happened?"),
    ("why", "Why did it happen?"),
    ("history", "What historical context matters?"),
    ("principles", "What principles are relevant?"),
    ("experts", "What are credible experts saying, including where they disagree?"),
    ("consequences", "What consequences are being discussed?"),
    ("sources", "What primary sources can you read?"),
)
PART_IDS = tuple(p for p, _ in PARTS)

Label = Literal["fact", "disputed", "interpretation", "speculation"]
Category = Literal["primary", "secondary", "research", "journalism", "commentary"]


class Source(BaseModel):
    title: str
    publisher: str
    date: str  # as the source gives it: "2026-09-17", "September 2026", "1913"
    url: HttpUrl
    category: Category


class Claim(BaseModel):
    text: str = Field(min_length=1)
    label: Label
    sources: list[Source] = Field(min_length=1)  # every claim is cited


class LibraryLink(BaseModel):
    """A text in the library worth reading alongside, and why."""

    work_id: str
    ref: str | None = None  # a passage, or the whole work
    why: str


class Part(BaseModel):
    part: Literal["what", "why", "history", "principles", "experts", "consequences", "sources"]
    claims: list[Claim] = Field(default_factory=list)
    library: list[LibraryLink] = Field(default_factory=list)  # in "sources" and "history"


class StandingQuestion(BaseModel):
    id: str
    node_id: str | None = None  # its node in the graph, if it has one
    title: str
    starting_point: Literal["philosophy", "politics", "war", "money", "revolutions"]
    as_of: date  # when the facts were last checked
    review_by: date  # when the facts are due to be checked again; the page warns after this
    summary: str  # one or two sentences: the short answer, labelled as the guide's
    parts: list[Part]
    # Ideas in the graph to follow it into (PRD §7: every screen leads on to connections
    # and threads), as node ids.
    ideas: list[str] = Field(default_factory=list)


def load_questions(directory: Path) -> list[StandingQuestion]:
    """Every standing question, in the starting points' order (D-015)."""
    questions = [
        StandingQuestion.model_validate(json.loads(path.read_text()))
        for path in sorted(directory.glob("*.json"))
    ]
    return sorted(questions, key=lambda q: STARTING_POINTS.index(q.starting_point))


def problems(question: StandingQuestion) -> list[str]:
    """What breaks the fixed structure; empty when sound. Labels and citations on every claim
    are already enforced by the model."""
    found = []
    if tuple(p.part for p in question.parts) != PART_IDS:
        found.append(f"{question.id}: parts must be exactly {', '.join(PART_IDS)}, in order")
    for part in question.parts:
        if part.part != "sources" and not part.claims:
            found.append(f"{question.id}: '{part.part}' has no claims")
    sources = next((p for p in question.parts if p.part == "sources"), None)
    if sources and not (sources.claims or sources.library):
        found.append(f"{question.id}: no primary sources to read")
    if question.review_by <= question.as_of:
        found.append(f"{question.id}: review_by must come after as_of")
    experts = next((p for p in question.parts if p.part == "experts"), None)
    if experts and not any(c.label in ("disputed", "interpretation") for c in experts.claims):
        found.append(f"{question.id}: the experts part shows no disagreement or interpretation")
    return found
