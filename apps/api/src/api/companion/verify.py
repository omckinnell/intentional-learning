"""Checking that quoted words really are in the passage they cite.

Used by the evaluation harness now, and by the companion itself before an answer is shown.
"""

import re

ELLIPSIS = re.compile(r"\s*(?:\.\.\.|…)\s*")
CURLY = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "—": "-", "–": "-"})


def normalize(text: str) -> str:
    """Ignore differences that aren't wording: whitespace, curly quotes, dash styles."""
    return re.sub(r"\s+", " ", text.translate(CURLY)).strip()


def quote_is_verbatim(quote: str, passage: str) -> bool:
    """True if every piece of the quote (split at ellipses) appears in the passage, in order."""
    haystack = normalize(passage)
    position = 0
    pieces = [p for p in ELLIPSIS.split(normalize(quote).strip("\"'")) if p.strip()]
    if not pieces:
        return False
    for piece in pieces:
        piece = piece.strip()
        found = haystack.find(piece, position)
        if found < 0:
            # Lifting a phrase out of a sentence may change the case of its first letter
            # ("And the life of man" quoted as "and the life of man"); nothing else may differ.
            found = haystack.find(piece[0].swapcase() + piece[1:], position)
        if found < 0:
            return False
        position = found + len(piece)
    return True
