"""Load the hand-built paper graph (content/paper-graph) into the database.

Usage, from apps/api:
    .venv/bin/python -m api.seed.paper_graph

Safe to run repeatedly: rows are inserted or updated by id, never duplicated. The CSVs stay
the source of truth until the review tool replaces them (Phase 4).
"""

import csv
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import Edge, Node, Work
from api.db.session import make_engine, make_sessionmaker

VERDICT_TO_STATUS = {
    "include": "published",
    "reject": "rejected",
    "skip": "proposed",
    "": "proposed",
}


@dataclass(frozen=True)
class SeedResult:
    nodes: int
    works: int
    edges: int


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def blank_to_none(value: str) -> str | None:
    return value or None


def rights_from_text_source(text_source: str) -> str:
    """The CSV records rights in prose, e.g. 'Jowett translation (1871) - public domain'."""
    lowered = text_source.lower()
    if "public domain" in lowered:
        return "public_domain"
    if "open access" in lowered:
        return "open_access"
    return "link_only"


def node_row(row: dict[str, str]) -> dict:
    return {
        "id": row["id"],
        "label": row["label"],
        "type": row["type"],
        "starting_point": row["starting_point"],
        "date_label": blank_to_none(row["date"]),
        "summary": row["summary"],
    }


def work_row(row: dict[str, str]) -> dict:
    return {
        "node_id": row["id"],
        "title": row["label"],
        "original_date": blank_to_none(row["date"]),
        "edition": blank_to_none(row["text_source"]),
        "rights": rights_from_text_source(row["text_source"]),
    }


def edge_row(row: dict[str, str]) -> dict:
    verdict = row["verdict"].lower()
    return {
        "id": row["id"],
        "source_id": row["source"],
        "target_id": row["target"],
        "type": row["type"],
        "explanation": row["explanation"],
        "evidence": row["evidence"],
        "debated": row["debated"] == "yes",
        "debate_note": blank_to_none(row["debate_note"]),
        "confidence": row["confidence"],
        "open_question": blank_to_none(row["open_question"]),
        "status": VERDICT_TO_STATUS[verdict],
        "verdict": blank_to_none(verdict),
        "reject_reason": blank_to_none(row["reject_reason"]),
        "reviewed_by": blank_to_none(row["reviewed_by"]),
        "review_note": blank_to_none(row["review_note"]),
        "provenance": "editor",
    }


def upsert(session: Session, model: type, rows: list[dict], key: str) -> None:
    if not rows:
        return
    stmt = insert(model).values(rows)
    updates = {col: stmt.excluded[col] for col in rows[0] if col != key}
    session.execute(stmt.on_conflict_do_update(index_elements=[key], set_=updates))


def seed_paper_graph(session: Session, graph_dir: Path) -> SeedResult:
    node_csv = read_rows(graph_dir / "nodes.csv")
    edge_csv = read_rows(graph_dir / "edges.csv")

    nodes = [node_row(r) for r in node_csv]
    works = [work_row(r) for r in node_csv if r["type"] == "Work"]
    edges = [edge_row(r) for r in edge_csv]

    upsert(session, Node, nodes, "id")
    upsert(session, Work, works, "node_id")
    upsert(session, Edge, edges, "id")
    return SeedResult(nodes=len(nodes), works=len(works), edges=len(edges))


def main() -> None:
    settings = Settings()
    engine = make_engine(settings)
    with make_sessionmaker(engine).begin() as session:
        result = seed_paper_graph(session, settings.content_dir / "paper-graph")
    engine.dispose()
    print(f"Seeded {result.nodes} nodes, {result.works} works, {result.edges} edges.")


if __name__ == "__main__":
    main()
