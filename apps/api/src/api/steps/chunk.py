"""Cutting a part into steps (D-064).

A step is what one screen shows: roughly 150-300 words. Passages vary from a three-word line
of dialogue to a 5,000-character paragraph, so short ones are grouped, and a long one stands
alone. Steps never cross parts, and never split a passage: citations stay whole.
"""

from collections.abc import Sequence

MIN_WORDS = 150  # keep adding passages until a step has at least this many words...
MAX_WORDS = 320  # ...unless the next passage would take it past this
TAIL_WORDS = 60  # a last step shorter than this joins the one before


def words(text: str) -> int:
    return len(text.split())


def chunk(passages: Sequence[tuple[str, str]]) -> list[list[str]]:
    """Group a part's passages, given in reading order as (ref, body), into steps of refs."""
    steps: list[list[str]] = []
    current: list[str] = []
    size = 0
    for ref, body in passages:
        n = words(body)
        if current and (size >= MIN_WORDS or size + n > MAX_WORDS):
            steps.append(current)
            current, size = [], 0
        current.append(ref)
        size += n
    if current:
        if steps and size < TAIL_WORDS:
            steps[-1].extend(current)
        else:
            steps.append(current)
    return steps
