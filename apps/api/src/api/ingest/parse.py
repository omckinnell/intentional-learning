"""Split a saved text into passages with stable, human-readable citations."""

import re
from collections import Counter
from dataclasses import dataclass

from api.ingest.manifest import HeadingSpec, WorkSpec

FOOTNOTE_MARKER = re.compile(r"\[\d+\]")
FOOTNOTE_TEXT = re.compile(r"^\[\d+\]\s")  # a footnote's own paragraph, e.g. "[3] In 1913 ..."
ILLUSTRATION = re.compile(r"^\[Illustration")
ITALICS = re.compile(r"_([^_\n]+)_")  # Gutenberg plain text marks italics as _word_
TEMPLATE_FIELD = re.compile(r"\{(roman:)?(\d+)\}")
TITLE_MAX_CHARS = 250

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


class ParseError(ValueError):
    pass


@dataclass(frozen=True)
class ParsedPassage:
    ref: str
    seq: int
    section: str | None  # full heading label, including any subheading
    body: str
    part_key: str = ""  # the top-level section (book or chapter) this passage belongs to
    part_label: str | None = None


def roman_to_int(numeral: str) -> int:
    total = 0
    for i, ch in enumerate(numeral):
        value = ROMAN[ch]
        total += -value if i + 1 < len(numeral) and ROMAN[numeral[i + 1]] > value else value
    return total


def fill(template: str, match: re.Match) -> str:
    def replace(m: re.Match) -> str:
        group = match.group(int(m.group(2))) or ""
        return str(roman_to_int(group)) if m.group(1) else group

    return TEMPLATE_FIELD.sub(replace, template)


def paragraphs(text: str) -> list[str]:
    """Blank-line-separated blocks, each reflowed onto one line."""
    blocks = re.split(r"\n\s*\n", text)
    return [" ".join(line.strip() for line in b.splitlines() if line.strip()) for b in blocks]


def clean_body(paragraph: str) -> str:
    text = FOOTNOTE_MARKER.sub("", paragraph)
    text = ITALICS.sub(r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def _match(specs: list[HeadingSpec], paragraph: str) -> tuple[HeadingSpec, re.Match] | None:
    for spec in specs:
        m = re.match(spec.pattern, paragraph)
        if m:
            return spec, m
    return None


def parse_text(text: str, spec: WorkSpec) -> list[ParsedPassage]:
    skips = [re.compile(p) for p in spec.skip]
    number_re = re.compile(spec.number_pattern) if spec.number_pattern else None
    if spec.unit == "numbered" and number_re is None:
        raise ParseError(f"{spec.work_id}: unit 'numbered' needs a number_pattern")

    passages: list[dict] = []
    section_key = ""
    section_label: str | None = None
    heading_label: str | None = None  # section label plus any subheading
    n = 0
    expect_title = False
    passage_open = False  # whether continuation paragraphs join the last passage

    def ref_for(number: int | None) -> str:
        ref = spec.ref.replace("{section}", section_key).replace("{n}", str(number or 0))
        return ref.strip(".")

    def add(ref: str, body: str) -> None:
        passages.append(
            {
                "ref": ref,
                "section": heading_label,
                "body": body,
                "part_key": section_key,
                "part_label": section_label,
            }
        )

    def append(body: str) -> None:
        last = passages[-1]
        last["body"] = f"{last['body']}\n\n{body}" if last["body"] else body

    for para in paragraphs(text):
        if not para or any(s.match(para) for s in skips):
            continue
        if FOOTNOTE_TEXT.match(para) or ILLUSTRATION.match(para):
            continue

        found = _match(spec.sections, para)
        if found:
            heading, m = found
            section_key, section_label = fill(heading.key, m), fill(heading.label, m)
            heading_label, n, passage_open = section_label, 0, False
            expect_title = heading.title_after
            continue
        found = _match(spec.subheadings, para)
        if found:
            heading, m = found
            sub = fill(heading.label, m)
            heading_label = f"{section_label} · {sub}" if section_label else sub
            expect_title = heading.title_after
            continue
        if expect_title and len(para) <= TITLE_MAX_CHARS:
            heading_label = f"{heading_label}: {clean_body(para)}" if heading_label else para
            expect_title = False
            continue
        expect_title = False

        body = clean_body(para)
        if not body:
            continue

        if spec.unit == "paragraph":
            n += 1
            add(ref_for(n), body)
        elif spec.unit == "section":
            if passage_open:
                append(body)
            else:
                add(ref_for(None), body)
                passage_open = True
        elif spec.unit == "numbered":
            m = number_re.match(body)
            if m:
                n = int(m.group(1))
                add(ref_for(n), body[m.end() :].strip())  # may be empty: "50." on its own line
                passage_open = True
            elif passage_open:
                append(body)
            else:
                # Unnumbered text opening a section is its first item (some editions omit the
                # "1."). If a "1." follows anyway, the duplicate-ref check below catches it.
                n = 1
                add(ref_for(n), body)
                passage_open = True
        else:
            raise ParseError(f"{spec.work_id}: unknown unit {spec.unit!r}")

    counts = Counter(p["ref"] for p in passages)
    duplicates = sorted(r for r, c in counts.items() if c > 1)
    if duplicates:
        raise ParseError(f"{spec.work_id}: duplicate refs {duplicates[:5]}")
    empty = [p["ref"] for p in passages if not p["body"]]
    if empty:
        raise ParseError(f"{spec.work_id}: empty passages {empty[:5]}")
    return [ParsedPassage(seq=i, **p) for i, p in enumerate(passages, start=1)]
