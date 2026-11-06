"""The commonplace book (Phase 5d, D-055): what the reader keeps, in their own overlay (D-007).

Three kinds of entry:
- **passage:** a passage, or words highlighted in one, with an optional note. Highlights are
  checked against the text, so a saved quote is always the source's words (PRD principle 6);
- **idea:** an idea or a connection from the graph, with an optional note; or, with neither,
  an **idea to carry**: one sentence in the reader's words, written at the end of a session (5f);
- **note:** the reader's own words alone;
- **question:** an open question from a connection (D-021), usually with the passage it was
  asked about and the reader's thoughts, kept from Reflect (6b).

Everything here is private to the reader, can be exported as Markdown, and can be deleted one
entry at a time or all at once.
"""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from api.accounts import ensure_user
from api.auth import CurrentUserId
from api.companion.explain import MAX_HIGHLIGHT_CHARS
from api.companion.verify import quote_is_verbatim
from api.config import Settings
from api.db.models import CommonplaceEntry, Edge, Node, Passage
from api.deps import app_settings, db_session
from api.progress import record_activity
from api.routes.connections import VERBS
from api.routes.works import api_key, spelling_dir
from api.texts.spelling import spelling_list

router = APIRouter(prefix="/me/commonplace", tags=["commonplace"])

SessionDep = Annotated[Session, Depends(db_session)]

MAX_NOTE_CHARS = 2000


class EntryIn(BaseModel):
    kind: Literal["passage", "idea", "note", "question"]
    work_id: str | None = None  # passage: which work
    ref: str | None = None  # passage: which passage
    highlight: str | None = Field(None, max_length=MAX_HIGHLIGHT_CHARS)  # passage: words in it
    node_id: str | None = None  # idea: an idea
    edge_id: str | None = None  # idea: or a connection; question: the one asking it
    body: str | None = Field(None, max_length=MAX_NOTE_CHARS)  # the reader's note


class SavedPassage(BaseModel):
    work_id: str
    work_title: str
    ref: str
    part_key: str
    text: str  # the whole passage, from the source
    highlight: str | None
    modern_spelling: bool  # the highlight is from the modern-spelling view (D-028)


class SavedIdea(BaseModel):
    id: str
    label: str
    type: str


class SavedConnection(BaseModel):
    id: str
    source: SavedIdea
    verb: str
    target: SavedIdea


class Entry(BaseModel):
    id: uuid.UUID
    kind: str
    body: str | None
    created_at: datetime
    passage: SavedPassage | None
    idea: SavedIdea | None
    connection: SavedConnection | None
    question: str | None  # for a question entry: the connection's open question


def unprocessable(detail: str) -> HTTPException:
    return HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail)


def idea_of(node: Node) -> SavedIdea:
    return SavedIdea(id=node.id, label=node.label, type=node.type)


def entry_out(session: Session, entry: CommonplaceEntry) -> Entry:
    passage = connection = idea = question = None
    if entry.passage_id is not None:
        p = session.get(Passage, entry.passage_id)
        passage = SavedPassage(
            work_id=p.work_id,
            work_title=p.work.title,
            ref=p.ref,
            part_key=api_key(p.part_key),
            text=p.body,
            highlight=entry.highlight,
            modern_spelling=entry.modern_spelling,
        )
    if entry.node_id is not None:
        idea = idea_of(session.get(Node, entry.node_id))
    if entry.edge_id is not None:
        e = session.get(Edge, entry.edge_id)
        connection = SavedConnection(
            id=e.id, source=idea_of(e.source), verb=VERBS[e.type], target=idea_of(e.target)
        )
        if entry.kind == "question":
            question = e.open_question
    return Entry(
        id=entry.id,
        kind=entry.kind,
        body=entry.body,
        created_at=entry.created_at,
        passage=passage,
        idea=idea,
        connection=connection,
        question=question,
    )


def entries_of(session: Session, user_uuid: uuid.UUID) -> list[CommonplaceEntry]:
    return list(
        session.scalars(
            select(CommonplaceEntry)
            .where(CommonplaceEntry.user_id == user_uuid)
            .order_by(CommonplaceEntry.created_at.desc(), CommonplaceEntry.id)
        )
    )


@router.get("", response_model=list[Entry])
def list_entries(user_id: CurrentUserId, session: SessionDep) -> list[Entry]:
    """Everything kept, newest first. Entries whose idea or passage has since left the library
    keep only the reader's note; ones left with nothing aren't shown."""
    entries = [entry_out(session, e) for e in entries_of(session, uuid.UUID(str(user_id)))]
    return [e for e in entries if e.body or e.passage or e.idea or e.connection]


@router.post("", response_model=Entry, status_code=status.HTTP_201_CREATED)
def save(
    body: EntryIn,
    user_id: CurrentUserId,
    session: SessionDep,
    settings: Annotated[Settings, Depends(app_settings)],
) -> Entry:
    note = (body.body or "").strip() or None
    entry = CommonplaceEntry(kind=body.kind, body=note)

    if body.kind == "question":
        edge = session.get(Edge, body.edge_id) if body.edge_id else None
        if edge is None or edge.status != "published" or not edge.open_question:
            raise unprocessable("A question entry needs a connection with an open question")
        entry.edge_id = edge.id

    if body.kind == "passage" or (body.kind == "question" and body.work_id):
        if not (body.work_id and body.ref):
            raise unprocessable("Say which passage")
        passage = session.scalars(
            select(Passage).where(Passage.work_id == body.work_id, Passage.ref == body.ref)
        ).first()
        if passage is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No such passage")
        entry.passage_id = passage.id
        if body.highlight and body.highlight.strip():
            highlight = " ".join(body.highlight.split())
            if quote_is_verbatim(highlight, passage.body):
                entry.highlight = highlight
            else:
                spelling = spelling_list(spelling_dir(settings), passage.work_id)
                if not (
                    spelling and quote_is_verbatim(highlight, spelling.modernize(passage.body))
                ):
                    raise unprocessable("Those words aren't in that passage")
                entry.highlight, entry.modern_spelling = highlight, True

    elif body.kind == "idea":
        if body.node_id and body.edge_id:
            raise unprocessable("Save an idea or a connection, not both")
        if not (body.node_id or body.edge_id or note):
            raise unprocessable("Save an idea, a connection, or an idea to carry")
        if body.node_id and session.get(Node, body.node_id) is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No such idea")
        edge = session.get(Edge, body.edge_id) if body.edge_id else None
        if body.edge_id and (edge is None or edge.status != "published"):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No such connection")
        entry.node_id, entry.edge_id = body.node_id, body.edge_id

    elif body.kind == "note" and note is None:
        raise unprocessable("A note needs some words")

    user_uuid = ensure_user(session, user_id)
    if body.kind == "idea" and (entry.node_id or entry.edge_id):
        # Keeping the same idea twice adds nothing; return the one already kept.
        kept = session.scalars(
            select(CommonplaceEntry).where(
                CommonplaceEntry.user_id == user_uuid,
                CommonplaceEntry.node_id == entry.node_id
                if entry.node_id
                else CommonplaceEntry.edge_id == entry.edge_id,
            )
        ).first()
        if kept is not None:
            return entry_out(session, kept)
    entry.user_id = user_uuid
    session.add(entry)
    record_activity(session, user_uuid)
    session.commit()
    session.refresh(entry)
    return entry_out(session, entry)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove(entry_id: uuid.UUID, user_id: CurrentUserId, session: SessionDep) -> None:
    entry = session.get(CommonplaceEntry, entry_id)
    if entry is None or entry.user_id != uuid.UUID(str(user_id)):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such entry")
    session.delete(entry)
    session.commit()


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def remove_all(user_id: CurrentUserId, session: SessionDep) -> None:
    """Delete the whole commonplace book. The reader confirms this on the page first."""
    session.execute(
        delete(CommonplaceEntry).where(CommonplaceEntry.user_id == uuid.UUID(str(user_id)))
    )
    session.commit()


def as_markdown(entries: list[Entry]) -> str:
    lines = ["# My commonplace book", ""]
    for e in entries:
        lines.append(f"## {e.created_at:%d %B %Y}")
        lines.append("")
        if e.passage:
            words = e.passage.highlight or e.passage.text
            lines += [f"> {words}", ">", f"> {e.passage.work_title}, {e.passage.ref}"]
            if e.passage.modern_spelling:
                lines.append("> (modern spelling, not the original text)")
            lines.append("")
        if e.idea:
            lines += [f"**{e.idea.label}** ({e.idea.type})", ""]
        if e.question:
            lines += [f"**Open question:** {e.question}", ""]
        elif e.connection:
            c = e.connection
            lines += [f"**{c.source.label}** {c.verb} **{c.target.label}**", ""]
        if e.body:
            carried = e.kind == "idea" and not (e.idea or e.connection)
            lines += [f"**Idea to carry:** {e.body}" if carried else e.body, ""]
    return "\n".join(lines).rstrip() + "\n"


@router.get("/export")
def export(user_id: CurrentUserId, session: SessionDep) -> Response:
    """The whole book as one Markdown file, oldest first: the reader's to keep (PRD §13)."""
    entries = list(reversed(list_entries(user_id, session)))
    return Response(
        as_markdown(entries),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="commonplace-book.md"'},
    )
