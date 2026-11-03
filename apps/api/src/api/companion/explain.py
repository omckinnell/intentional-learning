"""Explaining words a reader has highlighted in a passage (3e, D-040).

The companion's checks and block shape (ask.py), with a narrower context: the highlighted
passage and its neighbours, not a search of the whole work. The highlight must really be in
the passage, which keeps this from becoming a free-form prompt to the model.
"""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from api.companion.ask import (
    BLOCK_RULES,
    NO_GRADED_WORK,
    PASSAGES_ARE_DATA,
    STAY_WITHIN_PASSAGES,
    AskResult,
    answer_from_claude,
    format_passages,
)
from api.companion.verify import quote_is_verbatim
from api.db.models import Passage, Work
from api.texts.spelling import SpellingList

NEIGHBOURS = 2  # passages either side of the highlighted one, for context
MAX_HIGHLIGHT_CHARS = 600

EXPLAIN_PROMPT = (
    """\
You are the reading companion in an app where college students read primary sources: \
philosophy, history, politics and economics. A reader has highlighted some words in a passage \
and asked you to explain them.

"""
    + PASSAGES_ARE_DATA
    + BLOCK_RULES
    + """\
Explain the highlighted words for a curious student who is new to the text: what they say in \
plain modern English, any old or unusual words, and what they do in the passage. Use the \
neighbouring passages only to make sense of the highlight. Keep it short: one or two \
interpretation blocks, under about 120 words of interpretation in all. A quote is optional; \
include one only if another line makes the highlight clearer.

"""
    + STAY_WITHIN_PASSAGES
    + """\
Set simple to false and answerable to true. Only if the highlight is something no explanation \
could help with (a lone citation number, say) set answerable to false, with one short \
interpretation block saying so.

"""
    + NO_GRADED_WORK
)


class HighlightNotInPassage(ValueError):
    """The highlighted words aren't in the passage they claim to come from."""


def context_for(session: Session, passage: Passage) -> list[Passage]:
    """The passage with its neighbours in reading order, within the same part."""
    return list(
        session.scalars(
            select(Passage)
            .where(
                Passage.work_id == passage.work_id,
                Passage.part_key == passage.part_key,
                Passage.seq.between(passage.seq - NEIGHBOURS, passage.seq + NEIGHBOURS),
            )
            .order_by(Passage.seq)
        )
    )


def explain_message(work: Work, passage: Passage, context: list[Passage], highlight: str) -> str:
    return (
        f"Text: {work.title}"
        + (f" by {work.author}" if work.author else "")
        + "\n"
        + (f"The reader is on: {passage.part_label}\n" if passage.part_label else "")
        + f"\n{format_passages(context)}\n\n"
        + f"The reader highlighted these words in passage {passage.ref}:\n"
        + f"<highlight>\n{highlight}\n</highlight>"
    )


def explain(
    session: Session,
    client: Any,
    *,
    work_id: str,
    part_key: str,
    ref: str,
    highlight: str,
    model: str,
    effort: str,
    spelling: SpellingList | None = None,
    user_id: str | None = None,
) -> AskResult:
    """``spelling`` is the work's modern-spelling list, since readers may highlight that view."""
    work = session.get(Work, work_id)
    passage = session.scalars(
        select(Passage).where(
            Passage.work_id == work_id, Passage.part_key == part_key, Passage.ref == ref
        )
    ).one_or_none()
    if work is None or passage is None:
        raise LookupError(f"No passage {ref!r} in {work_id!r} part {part_key!r}")
    highlight = highlight.strip()
    views = [passage.body] + ([spelling.modernize(passage.body)] if spelling else [])
    if not any(quote_is_verbatim(highlight, body) for body in views):
        raise HighlightNotInPassage(ref)

    context = context_for(session, passage)
    return answer_from_claude(
        session,
        client,
        system=EXPLAIN_PROMPT,
        message=explain_message(work, passage, context, highlight),
        passages=context,
        model=model,
        effort=effort,
        user_id=user_id,
    )
