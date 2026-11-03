import pytest

from api.ingest.fetch import FetchError, cut, strip_gutenberg_boilerplate
from api.ingest.manifest import HeadingSpec, Source, WorkSpec
from api.ingest.parse import ParseError, parse_text, roman_to_int


def spec(**overrides) -> WorkSpec:
    fields = {
        "work_id": "test_work",
        "source": Source(kind="manual", url="https://example.org", retrieved="2026-11-02"),
        "author": "Anon",
        "translator": None,
        "citation_scheme": "test",
        "notes": "",
        "unit": "paragraph",
        "ref": "{section}.{n}",
        "sections": [HeadingSpec(pattern=r"^BOOK ([IVX]+)\.$", key="{roman:1}", label="Book {1}")],
    }
    return WorkSpec(**(fields | overrides))


@pytest.mark.parametrize(("numeral", "value"), [("I", 1), ("IV", 4), ("IX", 9), ("XLVII", 47)])
def test_roman_to_int(numeral, value):
    assert roman_to_int(numeral) == value


def test_paragraph_unit_numbers_within_each_section():
    text = "BOOK I.\n\nFirst para\nwraps here.\n\nSecond.\n\nBOOK II.\n\nThird."

    passages = parse_text(text, spec())

    assert [(p.ref, p.section, p.body) for p in passages] == [
        ("1.1", "Book I", "First para wraps here."),
        ("1.2", "Book I", "Second."),
        ("2.1", "Book II", "Third."),
    ]
    assert [p.seq for p in passages] == [1, 2, 3]


def test_numbered_unit_uses_the_texts_own_numbers():
    text = (
        "BOOK IV.\n\n40. Forty.\n\n41. Thou art a little soul.\n\nContinued.\n\n50.\n\nVerse line."
    )

    passages = parse_text(text, spec(unit="numbered", number_pattern=r"^(\d+)\.(?:\s+|$)"))

    assert [(p.ref, p.body) for p in passages] == [
        ("4.40", "Forty."),
        ("4.41", "Thou art a little soul.\n\nContinued."),
        ("4.50", "Verse line."),
    ]


def test_numbered_unit_treats_unnumbered_opening_as_item_one():
    text = "BOOK II.\n\nBegin the morning.\n\n2. Whatever this is."

    passages = parse_text(text, spec(unit="numbered", number_pattern=r"^(\d+)\.\s+"))

    assert [p.ref for p in passages] == ["2.1", "2.2"]


def test_section_unit_joins_paragraphs_under_each_heading():
    section_spec = spec(
        unit="section",
        ref="{section}",
        sections=[HeadingSpec(pattern=r"^([IVX]+)\.$", key="{roman:1}", label="Section {1}")],
    )

    passages = parse_text("I.\n\nOf things.\n\nMore.\n\nII.\n\nNext.", section_spec)

    assert [(p.ref, p.body) for p in passages] == [("1", "Of things.\n\nMore."), ("2", "Next.")]


def test_titles_and_subheadings_label_passages():
    titled = spec(
        sections=[
            HeadingSpec(pattern=r"^BOOK ([IVX]+)$", key="{roman:1}", label="Book {1}"),
        ],
        subheadings=[
            HeadingSpec(pattern=r"^CHAPTER ([IVX]+)$", label="Chapter {1}", title_after=True)
        ],
    )
    text = "BOOK V\n\nCHAPTER XVII\n\nThe Melian Conference\n\nThe Athenians spoke."

    (passage,) = parse_text(text, titled)

    assert passage.ref == "5.1"
    assert passage.section == "Book V · Chapter XVII: The Melian Conference"


def test_footnotes_italics_and_skips_are_removed():
    text = "BOOK I.\n\nTITLE PAGE\n\nAn _italic_ word.[1]\n\n[1] A footnote.\n\n[Illustration]"

    (passage,) = parse_text(text, spec(skip=["^TITLE PAGE$"]))

    assert passage.body == "An italic word."


def test_duplicate_refs_are_an_error():
    text = "BOOK I.\n\n1. One.\n\n1. One again."
    with pytest.raises(ParseError, match="duplicate refs"):
        parse_text(text, spec(unit="numbered", number_pattern=r"^(\d+)\.\s+"))


GUTENBERG = (
    "Header\n*** START OF THE PROJECT GUTENBERG EBOOK X ***\n"
    "Contents\nBOOK I.\n\nBOOK I.\nText.\nAPPENDIX\nMore.\n"
    "*** END OF THE PROJECT GUTENBERG EBOOK X ***\nLicence"
)


def test_strip_and_cut_keep_only_the_work():
    body = strip_gutenberg_boilerplate(GUTENBERG)
    work = spec(cut_start=r"^BOOK I\.$", cut_start_occurrence=2, cut_end=r"^APPENDIX$")

    assert cut(body, work) == "BOOK I.\nText.\n"


def test_missing_markers_are_an_error():
    with pytest.raises(FetchError):
        strip_gutenberg_boilerplate("no markers here")
