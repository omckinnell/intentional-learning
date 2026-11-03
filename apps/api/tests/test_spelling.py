"""The modern-spelling view may change listed words' spelling and nothing else (D-028)."""

import json
import re

import pytest

from api.config import Settings
from api.texts.spelling import WORD, SpellingList, spelling_list
from tests.test_texts import passages

SPELLING_DIR = Settings().content_dir / "texts" / "modern-spelling"
LISTED_WORKS = sorted(p.stem for p in SPELLING_DIR.glob("*.json"))


def test_keeps_capitalization_and_leaves_other_words_alone():
    spelling = SpellingList({"warre": "war", "common-wealth": "commonwealth"})

    assert spelling.modernize("Warre, warre, WARRE.") == "War, war, WAR."
    assert spelling.modernize("The Common-wealth hath Power.") == "The Commonwealth hath Power."


@pytest.mark.parametrize("work_id", LISTED_WORKS)
def test_modern_view_changes_only_listed_words(work_id: str):
    spelling = spelling_list(SPELLING_DIR, work_id)
    listed = spelling.words

    for passage in passages(work_id):
        modern = spelling.modernize(passage.body)
        # Same text between words: punctuation, spacing and order are untouched.
        assert WORD.split(modern) == WORD.split(passage.body), passage.ref
        for old, new in zip(WORD.findall(passage.body), WORD.findall(modern), strict=True):
            if old != new:
                assert old.lower() in listed and new.lower() == listed[old.lower()], (old, new)


@pytest.mark.parametrize("work_id", LISTED_WORKS)
def test_word_lists_are_lowercase_single_words(work_id: str):
    words = json.loads((SPELLING_DIR / f"{work_id}.json").read_text())["words"]
    for old, new in words.items():
        assert old == old.lower() and re.fullmatch(WORD, old), old
        assert re.fullmatch(WORD, new), new


def test_leviathan_famous_line_in_modern_spelling():
    spelling = spelling_list(SPELLING_DIR, "hobbes_leviathan")
    by_ref = {p.ref: p for p in passages("hobbes_leviathan")}

    assert "solitary, poor, nasty, brutish, and short" in spelling.modernize(by_ref["13.9"].body)


def test_works_without_a_list_have_no_modern_view():
    assert spelling_list(SPELLING_DIR, "burke_reflections") is None
