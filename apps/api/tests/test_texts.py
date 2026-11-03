"""Regression tests over the committed texts in content/texts.

Passage counts catch parsing changes; the quotations check that citations used in the project's
docs, wireframes and paper graph point at real passages.
"""

from functools import cache

import pytest

from api.config import Settings
from api.ingest.manifest import WorkSpec, load_manifest
from api.ingest.parse import ParsedPassage, parse_text

TEXTS = Settings().content_dir / "texts"
SPECS = {w.work_id: w for w in load_manifest(TEXTS / "manifest.json")}

EXPECTED_COUNTS = {
    "marcus_meditations": 487,  # Long's numbering; Book V has 36 sections
    "epictetus_enchiridion": 52,
    "plato_republic": 4308,
    "machiavelli_prince": 205,
    "hobbes_leviathan": 1371,
    "locke_second_treatise": 243,  # every one of Locke's numbered sections
    "thucydides_history": 999,
    "keynes_ecp": 544,
    "burke_reflections": 429,
    "declaration_independence": 33,
    "gettysburg_address": 1,
}


@cache
def passages(work_id: str) -> tuple[ParsedPassage, ...]:
    spec: WorkSpec = SPECS[work_id]
    return tuple(parse_text((TEXTS / spec.filename).read_text(encoding="utf-8"), spec))


def test_every_manifest_work_has_a_saved_text():
    assert set(SPECS) == set(EXPECTED_COUNTS)
    for spec in SPECS.values():
        assert (TEXTS / spec.filename).exists(), spec.filename


@pytest.mark.parametrize(("work_id", "count"), sorted(EXPECTED_COUNTS.items()))
def test_passage_counts(work_id: str, count: int):
    assert len(passages(work_id)) == count


@pytest.mark.parametrize(
    ("work_id", "ref", "phrase"),
    [
        ("marcus_meditations", "4.41", "little soul bearing about a corpse"),
        ("marcus_meditations", "1.17", "Among the Quadi"),
        ("epictetus_enchiridion", "1", "Of things some are in our power"),
        ("epictetus_enchiridion", "5", "Men are disturbed not by the things"),
        ("hobbes_leviathan", "13.9", "solitary, poore, nasty, brutish, and short"),
        ("hobbes_leviathan", "13.6", "three principall causes of quarrel"),
        ("hobbes_leviathan", "17.7", "Bees, and Ants"),
        ("hobbes_leviathan", "review.17", "disorders of the present time"),
        ("locke_second_treatise", "27", "mixed his labour"),
        ("locke_second_treatise", "123", "lives, liberties and estates"),
        ("machiavelli_prince", "15.1", "never been known or seen"),
        ("thucydides_history", "5.126", "the strong do what they can"),
        ("burke_reflections", "138", "age of chivalry is gone"),
        ("declaration_independence", "3", "We hold these truths to be self-evident"),
        ("gettysburg_address", "1", "Four score and seven years ago"),
    ],
)
def test_known_quotations_are_where_we_cite_them(work_id: str, ref: str, phrase: str):
    by_ref = {p.ref: p for p in passages(work_id)}
    assert phrase in by_ref[ref].body


def test_gutenberg_boilerplate_never_reaches_saved_texts():
    for spec in SPECS.values():
        text = (TEXTS / spec.filename).read_text(encoding="utf-8")
        assert "Project Gutenberg" not in text, spec.work_id
