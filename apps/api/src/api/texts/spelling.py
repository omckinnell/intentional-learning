"""The optional modern-spelling view (D-028).

Spelling only: each listed word is swapped for its modern spelling, keeping the original's
capitalization. Nothing else in the text changes, so the result can never say something the
source doesn't. The original is always what gets quoted, saved and cited.
"""

import json
import re
from functools import cache
from pathlib import Path

WORD = re.compile(r"[A-Za-z]+(?:-[A-Za-z]+)*")


class SpellingList:
    def __init__(self, words: dict[str, str]):
        self.words = {k.lower(): v for k, v in words.items()}

    def modernize(self, text: str) -> str:
        return WORD.sub(self._replace, text)

    def _replace(self, match: re.Match) -> str:
        original = match.group(0)
        modern = self.words.get(original.lower())
        if modern is None:
            return original
        if original.isupper() and len(original) > 1:
            return modern.upper()
        if original[0].isupper():
            return modern[0].upper() + modern[1:]
        return modern


@cache
def spelling_list(directory: Path, work_id: str) -> SpellingList | None:
    """The work's word list from content/texts/modern-spelling/, or None if it has none."""
    path = directory / f"{work_id}.json"
    if not path.exists():
        return None
    return SpellingList(json.loads(path.read_text(encoding="utf-8"))["words"])
