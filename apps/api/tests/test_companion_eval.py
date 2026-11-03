import pytest

from api.companion.answer import BackgroundBlock, CompanionAnswer, InterpretationBlock, QuoteBlock
from api.companion.verify import quote_is_verbatim
from api.config import Settings
from api.evals.companion import THRESHOLDS, evaluate, format_report, load_gold, passage_texts, score
from tests.test_texts import passages

GOLD = load_gold(Settings().content_dir / "evals" / "companion_questions.json")
BY_ID = {q.id: q for q in GOLD}
KINDS = {"locate", "explain", "premise", "gloss", "out_of_scope"}


# --- Verbatim quotes ------------------------------------------------------------------------


PASSAGE = "And the life of man, solitary, poore, nasty, brutish, and short."


@pytest.mark.parametrize(
    "quote",
    [
        "solitary, poore, nasty, brutish, and short",
        "“the life of man, solitary, poore”",  # curly quotes around it are fine
        "the life of man ... brutish, and short",  # an omission marked with an ellipsis
        "And the life of man,\n solitary",  # different line breaks
        "and the life of man",  # first letter's case changed when lifted from the sentence
        "Solitary, poore, nasty",
    ],
)
def test_verbatim_quotes_are_accepted(quote):
    assert quote_is_verbatim(quote, PASSAGE)


@pytest.mark.parametrize(
    "quote",
    [
        "solitary, poor, nasty, brutish, and short",  # modernized spelling is not the source
        "short ... the life of man",  # pieces out of order
        "the life of man is brutish",  # paraphrase
        "and the Life of man",  # case differs beyond the first letter
        "",
    ],
)
def test_non_verbatim_quotes_are_rejected(quote):
    assert not quote_is_verbatim(quote, PASSAGE)


# --- The gold set itself ----------------------------------------------------------------------


def test_gold_questions_are_well_formed():
    assert len({q.id for q in GOLD}) == len(GOLD)
    assert {q.kind for q in GOLD} == KINDS
    for q in GOLD:
        if q.kind == "gloss":  # answered from background: points, but no expected passage
            assert q.must_cover and not q.expected_refs, q.id
        elif q.answerable:
            assert q.expected_refs and q.must_cover, q.id
        else:
            assert not q.expected_refs and not q.must_cover, q.id


@pytest.mark.parametrize("question", [q for q in GOLD if q.expected_refs], ids=lambda q: q.id)
def test_gold_citations_and_points_match_the_texts(question):
    by_ref = {p.ref: p for p in passages(question.work_id)}
    for ref in question.expected_refs:
        assert ref in by_ref, ref
        expected_part = "" if question.part_key == "all" else question.part_key
        assert by_ref[ref].part_key == expected_part, ref
    text = " ".join(by_ref[r].body for r in question.expected_refs).lower()
    for group in question.must_cover:
        assert any(alternative.lower() in text for alternative in group), group


# --- Scoring ---------------------------------------------------------------------------------


def reference_answer(question) -> CompanionAnswer:
    """What a faithful answer looks like: the passage itself, then points in the guide's words."""
    if not question.answerable:
        return CompanionAnswer(answerable=False, blocks=[])
    if question.kind == "gloss":
        return CompanionAnswer(
            answerable=True, blocks=[BackgroundBlock(text=f"{question.must_cover[0][0]}.")]
        )
    ref = question.expected_refs[0]
    points = "; ".join(group[0] for group in question.must_cover)
    return CompanionAnswer(
        answerable=True,
        blocks=[
            QuoteBlock(ref=ref, text=passage_texts(question.work_id)[ref]),
            InterpretationBlock(text=f"In short: {points}.", refs=[ref]),
        ],
    )


def test_reference_answers_pass_every_threshold():
    report = evaluate(GOLD, reference_answer)

    assert len(report.scores) == len(GOLD)
    assert all(report.passes().values()), format_report(report)


def test_an_invented_quote_is_caught():
    question = BY_ID["lev-02"]
    answer = CompanionAnswer(
        answerable=True,
        blocks=[QuoteBlock(ref="13.9", text="the life of man is a war of all against all")],
    )

    result = score(question, answer)

    assert result.unverified_quotes == ["13.9"]
    assert not result.citations_valid


def test_a_made_up_citation_is_caught():
    answer = CompanionAnswer(
        answerable=True, blocks=[InterpretationBlock(text="Competition.", refs=["13.99"])]
    )
    assert score(BY_ID["lev-01"], answer).invalid_refs == ["13.99"]


def test_out_of_scope_must_decline_without_quoting():
    question = BY_ID["med-05"]
    declined = CompanionAnswer(
        answerable=False,
        blocks=[InterpretationBlock(text="The Meditations don't discuss social media.")],
    )
    quoted_anyway = CompanionAnswer(
        answerable=False, blocks=[QuoteBlock(ref="4.41", text="Thou art a little soul")]
    )

    assert score(question, declined).abstained
    assert not score(question, quoted_anyway).abstained


def test_declining_an_answerable_question_counts_against_it():
    report = evaluate([BY_ID["lev-01"]], lambda q: CompanionAnswer(answerable=False, blocks=[]))

    assert report.metric("max_false_abstention_rate") == 1.0
    assert not report.passes()["max_false_abstention_rate"]


def test_coverage_counts_required_points():
    answer = CompanionAnswer(
        answerable=True,
        blocks=[InterpretationBlock(text="Competition and glory.", refs=["13.6"])],
    )
    assert score(BY_ID["lev-01"], answer).coverage == pytest.approx(2 / 3)


def test_thresholds_were_set_up_front():
    assert THRESHOLDS["citation_validity"] == 1.0
    assert THRESHOLDS["abstention_accuracy"] == 1.0


def test_a_long_answer_to_a_simple_question_counts_against_it():
    gloss = BY_ID["thuc-g1"]
    short = CompanionAnswer(answerable=True, blocks=[BackgroundBlock(text="The Spartans.")])
    long = CompanionAnswer(
        answerable=True, blocks=[BackgroundBlock(text="Sparta " + "and more " * 40)]
    )

    assert evaluate([gloss], lambda q: short).metric("short_gloss_rate") == 1.0
    assert evaluate([gloss], lambda q: long).metric("short_gloss_rate") == 0.0
    assert score(gloss, short).cited_expected is None  # no passage is expected


def test_declining_a_simple_question_counts_against_it():
    report = evaluate([BY_ID["thuc-g1"]], lambda q: CompanionAnswer(answerable=False, blocks=[]))
    assert report.metric("short_gloss_rate") == 0.0
    assert report.metric("max_false_abstention_rate") == 1.0
