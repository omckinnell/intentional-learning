"""The text manifest (content/texts/manifest.json): where each text comes from and how it's cut
into passages."""

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class HeadingSpec:
    """A heading that starts a section (resetting numbering) or a subheading inside one.

    ``key`` and ``label`` are templates: ``{1}``/``{2}`` are regex groups, ``{roman:1}`` is
    group 1 read as a Roman numeral. ``title_after`` treats the paragraph that follows as the
    heading's title rather than as text.
    """

    pattern: str
    label: str
    key: str = ""
    title_after: bool = False


@dataclass(frozen=True)
class Source:
    kind: str  # "gutenberg" (fetched) or "manual" (saved by hand from an authoritative page)
    url: str
    retrieved: str
    ebook: int | None = None


@dataclass(frozen=True)
class WorkSpec:
    work_id: str
    source: Source
    author: str
    translator: str | None
    citation_scheme: str
    notes: str
    unit: str  # "paragraph", "numbered" or "section"
    ref: str  # e.g. "{section}.{n}" or "{n}"
    sections: list[HeadingSpec] = field(default_factory=list)
    subheadings: list[HeadingSpec] = field(default_factory=list)
    skip: list[str] = field(default_factory=list)  # paragraphs to drop (title-page lines etc.)
    number_pattern: str | None = None  # for unit="numbered": regex whose group 1 is the number
    cut_start: str | None = None  # fetch only: first line of the work
    cut_start_occurrence: int = 1
    cut_end: str | None = None  # fetch only: first line after the work

    @property
    def filename(self) -> str:
        return f"{self.work_id}.txt"


def _heading(raw: dict) -> HeadingSpec:
    return HeadingSpec(**raw)


def load_manifest(path: Path) -> list[WorkSpec]:
    data = json.loads(path.read_text(encoding="utf-8"))
    works = []
    for raw in data["works"]:
        raw = dict(raw)
        raw["source"] = Source(**raw["source"])
        raw["sections"] = [_heading(h) for h in raw.get("sections", [])]
        raw["subheadings"] = [_heading(h) for h in raw.get("subheadings", [])]
        works.append(WorkSpec(**raw))
    return works
