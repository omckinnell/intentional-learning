"""Choosing the passages an answer may draw on (D-032: keyword search, no vectors yet).

The reader's current part comes first: all of it when it's short, otherwise its best keyword
matches. The work's best matches elsewhere are added, so "where else does he say this?" works.
Everything is capped by length, which keeps the cost of each answer predictable.
"""

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from api.db.models import Passage

WHOLE_PART_MAX_CHARS = 20_000  # a short part (e.g. Leviathan ch. 13) is sent in full
CONTEXT_MAX_CHARS = 40_000  # roughly 10,000 tokens
MATCHES_IN_PART = 10
MATCHES_IN_WORK = 8
NEIGHBOURS_OF_TOP = 4  # the best few work-wide matches bring the passage either side

# Any of the question's words may match ("|"), ranked by how many and how close: requiring every
# word ("&") misses most passages, since questions are worded differently from the text.
ANY_WORD_QUERY = text(
    "to_tsquery('english', replace(plainto_tsquery('english', :question)::text, '&', '|'))"
)


def keyword_matches(
    session: Session, work_id: str, question: str, part_key: str | None, limit: int
):
    query = ANY_WORD_QUERY.bindparams(question=question)
    statement = (
        select(Passage)
        .where(Passage.work_id == work_id, Passage.search.op("@@")(query))
        .order_by(func.ts_rank_cd(Passage.search, query).desc(), Passage.seq)
        .limit(limit)
    )
    if part_key is not None:
        statement = statement.where(Passage.part_key == part_key)
    return list(session.scalars(statement))


def neighbours_of(session: Session, work_id: str, passages: list[Passage]) -> list[Passage]:
    seqs = {p.seq + offset for p in passages for offset in (-1, 1)} - {p.seq for p in passages}
    if not seqs:
        return []
    return list(
        session.scalars(select(Passage).where(Passage.work_id == work_id, Passage.seq.in_(seqs)))
    )


def retrieve(session: Session, work_id: str, part_key: str, question: str) -> list[Passage]:
    """Passages for the answer, in reading order, within the length cap."""
    part = list(
        session.scalars(
            select(Passage)
            .where(Passage.work_id == work_id, Passage.part_key == part_key)
            .order_by(Passage.seq)
        )
    )
    if sum(len(p.body) for p in part) <= WHOLE_PART_MAX_CHARS:
        chosen = part
    else:
        chosen = keyword_matches(session, work_id, question, part_key, MATCHES_IN_PART)
        if not chosen:  # nothing matched: fall back to the start of the part
            chosen = part[:MATCHES_IN_PART]

    elsewhere = keyword_matches(session, work_id, question, None, MATCHES_IN_WORK)
    # In dialogue and speeches the speaker is often named in the paragraph next to their words,
    # so a match brings its immediate neighbours with it.
    neighbours = neighbours_of(session, work_id, elsewhere[:NEIGHBOURS_OF_TOP])
    seen = {p.id for p in chosen}
    candidates = chosen
    for passage in elsewhere + neighbours:
        if passage.id not in seen:
            candidates.append(passage)
            seen.add(passage.id)

    kept, size = [], 0
    for passage in candidates:  # current part first, so it survives the cap
        if size + len(passage.body) > CONTEXT_MAX_CHARS:
            continue
        kept.append(passage)
        size += len(passage.body)
    return sorted(kept, key=lambda p: p.seq)
