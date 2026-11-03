import csv

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import Edge, Node, Passage, Work
from api.seed.paper_graph import rights_from_text_source, seed_paper_graph

GRAPH_DIR = Settings().content_dir / "paper-graph"


def csv_rows(name: str) -> list[dict[str, str]]:
    with (GRAPH_DIR / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def count(session: Session, model: type) -> int:
    return session.scalar(select(func.count()).select_from(model))


def test_seed_loads_every_row(session: Session):
    nodes, edges = csv_rows("nodes.csv"), csv_rows("edges.csv")

    result = seed_paper_graph(session, GRAPH_DIR)

    assert result.nodes == count(session, Node) == len(nodes)
    assert result.works == count(session, Work) == sum(r["type"] == "Work" for r in nodes)
    assert result.edges == count(session, Edge) == len(edges)


def test_seed_is_idempotent(session: Session):
    seed_paper_graph(session, GRAPH_DIR)
    seed_paper_graph(session, GRAPH_DIR)

    assert count(session, Node) == len(csv_rows("nodes.csv"))
    assert count(session, Edge) == len(csv_rows("edges.csv"))


def test_verdicts_become_statuses(session: Session):
    seed_paper_graph(session, GRAPH_DIR)
    rows = csv_rows("edges.csv")

    statuses = dict(session.execute(select(Edge.status, func.count()).group_by(Edge.status)).all())

    assert statuses.get("published", 0) == sum(r["verdict"] == "include" for r in rows)
    assert statuses.get("rejected", 0) == sum(r["verdict"] == "reject" for r in rows)


def test_neighbours_query(session: Session):
    """The query the Map screen needs: an idea's live connections in both directions."""
    seed_paper_graph(session, GRAPH_DIR)

    neighbours = session.scalars(
        text(
            "SELECT CASE WHEN source_id = :n THEN target_id ELSE source_id END "
            "FROM edges WHERE status = 'published' AND :n IN (source_id, target_id)"
        ),
        {"n": "hobbes_leviathan"},
    ).all()

    assert {"thucydides_history", "english_civil_war", "aristotle_politics"} <= set(neighbours)


@pytest.mark.parametrize(
    ("text_source", "rights"),
    [
        ("Jowett translation (1871) - public domain", "public_domain"),
        ("Original English (1919) - public domain in the US", "public_domain"),
        ("In copyright - link out only", "link_only"),
    ],
)
def test_rights_from_text_source(text_source: str, rights: str):
    assert rights_from_text_source(text_source) == rights


def seeded_edge(**overrides) -> Edge:
    fields = {
        "id": "T1",
        "source_id": "plato_republic",
        "target_id": "aristotle_ethics",
        "type": "contrasts_with",
        "explanation": "x",
        "evidence": "x",
        "confidence": "high",
        "status": "published",
    }
    return Edge(**(fields | overrides))


@pytest.mark.parametrize(
    "overrides",
    [
        {"type": "related_to"},  # not a connection type
        {"target_id": "plato_republic"},  # a node connected to itself
        {"debated": True},  # debated without a note
        {"confidence": "certain"},
    ],
)
def test_database_rejects_invalid_edges(session: Session, overrides: dict):
    seed_paper_graph(session, GRAPH_DIR)
    session.add(seeded_edge(**overrides))
    with pytest.raises(IntegrityError):
        session.flush()


def test_same_live_connection_cannot_exist_twice(session: Session):
    seed_paper_graph(session, GRAPH_DIR)
    session.add(seeded_edge(id="T1"))
    session.add(seeded_edge(id="T2"))
    with pytest.raises(IntegrityError):
        session.flush()


def test_rejected_duplicate_is_allowed(session: Session):
    seed_paper_graph(session, GRAPH_DIR)
    session.add(seeded_edge(id="T1"))
    session.add(seeded_edge(id="T2", status="rejected"))
    session.flush()


def test_passages_are_keyword_searchable(session: Session):
    seed_paper_graph(session, GRAPH_DIR)
    session.add(
        Passage(
            work_id="hobbes_leviathan",
            ref="13.9",
            seq=9,
            section="Chapter XIII",
            body="and the life of man, solitary, poor, nasty, brutish, and short.",
        )
    )
    session.flush()

    found = session.scalars(
        select(Passage.ref).where(
            Passage.search.op("@@")(func.plainto_tsquery("english", "brutish"))
        )
    ).all()

    assert found == ["13.9"]
