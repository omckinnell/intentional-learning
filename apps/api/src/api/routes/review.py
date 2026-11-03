"""The internal review tool: one proposed connection at a time (D-016, D-046).

Only reviewers listed in API_REVIEWERS may use it. Review is blind: the judge's verdict is
shown only after the reviewer has decided, so the founder's labels stay independent and
judge-founder agreement (4e) means something.
"""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from api.auth import CurrentUserId
from api.config import Settings
from api.connections.agreement import measure
from api.connections.judge import TYPE_MEANINGS
from api.db.models import Edge, Node, Passage
from api.deps import app_settings, db_session
from api.routes.works import api_key

router = APIRouter(prefix="/review", tags=["review"])

Reason = Literal["keyword-only", "wrong type", "factually wrong", "too obvious", "other"]


class ReviewNode(BaseModel):
    id: str
    label: str
    type: str
    summary: str


class EvidenceLink(BaseModel):
    """Where the quoted passage is in the reader."""

    work_id: str
    part_key: str
    ref: str


class ReviewItem(BaseModel):
    id: str
    source: ReviewNode
    type: str
    type_meaning: str
    target: ReviewNode
    explanation: str
    evidence: str
    evidence_link: EvidenceLink | None


class AgreementOut(BaseModel):
    """How often the judge has agreed with human reviewers so far (D-047)."""

    decisions: int
    rate: float | None
    judge_include_human_reject: int
    automation_ready: bool


class ReviewQueue(BaseModel):
    item: ReviewItem | None  # None when the queue is empty
    remaining: int  # including the item shown
    reviewed: int
    agreement: AgreementOut


class Decision(BaseModel):
    verdict: Literal["include", "reject", "skip"]
    reason: Reason | None = None  # optional, for a rejection


class DecisionResult(BaseModel):
    """The judge's view, revealed now that the reviewer has decided."""

    edge_id: str
    verdict: str
    judge_verdict: str | None
    judge_reason: str | None
    judge_rationale: str | None


SessionDep = Annotated[Session, Depends(db_session)]


def reviewer_name(
    user_id: CurrentUserId, settings: Annotated[Settings, Depends(app_settings)]
) -> str:
    name = settings.reviewers.get(str(user_id))
    if name is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only reviewers can use the review tool")
    return name


Reviewer = Annotated[str, Depends(reviewer_name)]


def in_queue():
    """AI-proposed connections no reviewer has included or rejected yet."""
    return (
        Edge.provenance == "ai",
        Edge.status == "proposed",
        func.coalesce(Edge.verdict, "") != "include",
        func.coalesce(Edge.verdict, "") != "reject",
    )


def node_out(node: Node) -> ReviewNode:
    return ReviewNode(id=node.id, label=node.label, type=node.type, summary=node.summary)


def evidence_link(session: Session, edge: Edge) -> EvidenceLink | None:
    if not (edge.evidence_work_id and edge.evidence_ref):
        return None
    part_key = session.scalar(
        select(Passage.part_key).where(
            Passage.work_id == edge.evidence_work_id, Passage.ref == edge.evidence_ref
        )
    )
    if part_key is None:
        return None
    return EvidenceLink(
        work_id=edge.evidence_work_id, part_key=api_key(part_key), ref=edge.evidence_ref
    )


@router.get("/next", response_model=ReviewQueue)
def next_item(reviewer: Reviewer, session: SessionDep) -> ReviewQueue:
    """The next connection to review: unseen ones first, then skipped ones."""
    edge = session.scalars(
        select(Edge)
        .where(*in_queue())
        .order_by(case((Edge.verdict == "skip", 1), else_=0), Edge.created_at, Edge.id)
        .limit(1)
    ).first()
    remaining = session.scalar(select(func.count()).select_from(Edge).where(*in_queue())) or 0
    reviewed = (
        session.scalar(
            select(func.count())
            .select_from(Edge)
            .where(Edge.provenance == "ai", Edge.verdict.in_(("include", "reject")))
        )
        or 0
    )
    item = None
    if edge is not None:
        item = ReviewItem(
            id=edge.id,
            source=node_out(edge.source),
            type=edge.type,
            type_meaning=TYPE_MEANINGS[edge.type],
            target=node_out(edge.target),
            explanation=edge.explanation,
            evidence=edge.evidence,
            evidence_link=evidence_link(session, edge),
        )
    a = measure(session)
    agreement = AgreementOut(
        decisions=a.decisions,
        rate=a.rate,
        judge_include_human_reject=a.judge_include_human_reject,
        automation_ready=a.automation_ready,
    )
    return ReviewQueue(item=item, remaining=remaining, reviewed=reviewed, agreement=agreement)


@router.post("/{edge_id}", response_model=DecisionResult)
def decide(
    edge_id: str, decision: Decision, reviewer: Reviewer, session: SessionDep
) -> DecisionResult:
    edge = session.scalars(select(Edge).where(Edge.id == edge_id, *in_queue())).first()
    if edge is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "No connection waiting for review with that id"
        )
    edge.verdict = decision.verdict
    edge.reviewed_by = reviewer  # D-022
    if decision.verdict == "include":
        edge.status, edge.reject_reason = "published", None
    elif decision.verdict == "reject":
        edge.status, edge.reject_reason = "rejected", decision.reason
    session.commit()
    return DecisionResult(
        edge_id=edge.id,
        verdict=decision.verdict,
        judge_verdict=edge.judge_verdict,
        judge_reason=edge.judge_reason,
        judge_rationale=edge.judge_rationale,
    )
