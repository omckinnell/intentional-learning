"""Asking the reader companion about the part being read, or to explain a highlight."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.accounts import ensure_user
from api.auth import CurrentUserId
from api.companion.answer import CompanionAnswer
from api.companion.ask import CompanionError, ask
from api.companion.explain import MAX_HIGHLIGHT_CHARS, HighlightNotInPassage, explain
from api.config import Settings
from api.deps import app_settings, db_session
from api.routes.works import db_key, spelling_dir
from api.texts.spelling import spelling_list

router = APIRouter(tags=["companion"])


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class ExplainRequest(BaseModel):
    ref: str = Field(min_length=1, max_length=40)
    text: str = Field(min_length=1, max_length=MAX_HIGHLIGHT_CHARS)


class AnswerChecks(BaseModel):
    """What the verification step removed before the answer was shown."""

    quotes_removed: int
    citations_removed: int
    passages_used: int


class AskResponse(BaseModel):
    answer: CompanionAnswer
    checks: AnswerChecks


@router.post("/works/{work_id}/parts/{part_key}/ask", response_model=AskResponse)
def ask_companion(
    work_id: str,
    part_key: str,
    body: AskRequest,
    request: Request,
    user_id: CurrentUserId,  # each question costs money, so asking needs an account
    session: Annotated[Session, Depends(db_session)],
    settings: Annotated[Settings, Depends(app_settings)],
) -> AskResponse:
    client = request.app.state.anthropic_client
    if client is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "The companion isn't set up")
    # The usage log links to the reader's row, which may not exist yet on a first visit.
    ensure_user(session, user_id)
    try:
        result = ask(
            session,
            client,
            work_id=work_id,
            part_key=db_key(part_key),
            question=body.question.strip(),
            model=settings.companion_model,
            effort=settings.companion_effort,
            user_id=user_id,
        )
    except LookupError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No work {work_id!r}") from None
    except CompanionError:
        session.commit()  # the request was still paid for; keep its usage row
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY, "The companion couldn't answer that just now"
        ) from None
    session.commit()
    return response_for(result)


def response_for(result) -> AskResponse:
    return AskResponse(
        answer=result.answer,
        checks=AnswerChecks(
            quotes_removed=len(result.removed_quotes),
            citations_removed=len(result.removed_refs),
            passages_used=result.passages_sent,
        ),
    )


@router.post("/works/{work_id}/parts/{part_key}/explain", response_model=AskResponse)
def explain_highlight(
    work_id: str,
    part_key: str,
    body: ExplainRequest,
    request: Request,
    user_id: CurrentUserId,  # paid, like asking
    session: Annotated[Session, Depends(db_session)],
    settings: Annotated[Settings, Depends(app_settings)],
) -> AskResponse:
    """Explain words the reader highlighted in one passage (D-040)."""
    client = request.app.state.anthropic_client
    if client is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "The companion isn't set up")
    ensure_user(session, user_id)
    try:
        result = explain(
            session,
            client,
            work_id=work_id,
            part_key=db_key(part_key),
            ref=body.ref,
            highlight=body.text,
            model=settings.companion_model,
            effort=settings.companion_effort,
            spelling=spelling_list(spelling_dir(settings), work_id),
            user_id=user_id,
        )
    except LookupError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No passage {body.ref!r} here") from None
    except HighlightNotInPassage:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY, "The highlighted words aren't in that passage"
        ) from None
    except CompanionError:
        session.commit()
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY, "The companion couldn't explain that just now"
        ) from None
    session.commit()
    return response_for(result)
