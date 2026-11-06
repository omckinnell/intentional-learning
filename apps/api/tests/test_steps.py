"""Step-by-step reading: cutting parts into steps, and each step's short note (D-064)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config import Settings
from api.db.models import AiUsage, Passage, Work
from api.deps import db_session
from api.ingest.load import load_work
from api.main import create_app
from api.seed.paper_graph import seed_paper_graph
from api.steps.chunk import MAX_WORDS, chunk
from api.steps.generate import flags_for, generate_part, step_message
from api.steps.store import StepNote, WorkSteps, load, save
from tests.test_companion_ask import FakeClaude
from tests.test_ingest_load import SPECS, text_of


def words(n: int) -> str:
    return " ".join(["word"] * n)


def test_short_passages_are_grouped_and_long_ones_stand_alone():
    passages = [("1", words(40)), ("2", words(40)), ("3", words(40)), ("4", words(40))]
    passages += [("5", words(900)), ("6", words(100)), ("7", words(100))]
    assert chunk(passages) == [["1", "2", "3", "4"], ["5"], ["6", "7"]]


def test_a_tiny_last_step_joins_the_one_before():
    assert chunk([("1", words(200)), ("2", words(20))]) == [["1", "2"]]
    assert chunk([("1", words(200)), ("2", words(80))]) == [["1"], ["2"]]


def test_steps_keep_every_passage_once_and_in_order():
    passages = [(str(i), words((i * 37) % 260 + 3)) for i in range(60)]
    steps = chunk(passages)
    assert [r for step in steps for r in step] == [r for r, _ in passages]
    sizes = [sum(len(dict(passages)[r].split()) for r in step) for step in steps]
    # Only a single long passage, or a merged tail, may run past the limit.
    assert all(
        size <= MAX_WORDS or len(step) == 1 or step is steps[-1]
        for size, step in zip(sizes, steps, strict=True)
    )
    assert chunk([]) == []


def test_notes_are_flagged_when_empty_or_too_long():
    assert flags_for("Hobbes imagines life without a government.") == []
    assert flags_for("  ") == ["empty"]
    assert flags_for(words(61)) == ["too_long"]


@pytest.fixture
def leviathan(session: Session) -> Session:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    return session


def chapter(session: Session, key: str = "13") -> list[Passage]:
    return list(
        session.scalars(
            select(Passage)
            .where(Passage.work_id == "hobbes_leviathan", Passage.part_key == key)
            .order_by(Passage.seq)
        )
    )


def test_every_step_gets_its_own_request_and_note(leviathan: Session):
    passages = chapter(leviathan)
    count = len(chunk([(p.ref, p.body) for p in passages]))
    client = FakeClaude({"note": "Hobbes starts from equality."})
    work = leviathan.get(Work, "hobbes_leviathan")
    part = generate_part(
        leviathan, client, work, passages, model="claude-haiku-5-5", effort="low", workers=1
    )

    assert len(part.steps) == count and len(client.requests) == count
    assert all(s.note == "Hobbes starts from equality." and not s.flags for s in part.steps)
    assert [r for s in part.steps for r in s.refs] == [p.ref for p in passages]
    first, second = (r["messages"][0]["content"] for r in client.requests[:2])
    assert "Step 1 of" in first and "<before>" not in first
    assert "Step 2 of" in second and "<before>" in second  # the step before, for continuity
    assert len(leviathan.scalars(select(AiUsage)).all()) == count  # each one paid for, logged


def test_a_refused_or_garbled_note_is_flagged_not_shown(leviathan: Session):
    passages = chapter(leviathan)[:2]
    work = leviathan.get(Work, "hobbes_leviathan")
    refused = generate_part(
        leviathan,
        FakeClaude(None, stop_reason="refusal"),
        work,
        passages,
        model="claude-haiku-5-5",
        effort="low",
        workers=1,
    )
    assert all(s.flags == ["empty"] and s.shown is None for s in refused.steps)


def test_the_message_holds_the_step_and_its_refs(leviathan: Session):
    passages = chapter(leviathan)[:3]
    text = step_message(
        leviathan.get(Work, "hobbes_leviathan"), "Chapter XIII", 0, 9, passages, None
    )
    assert "Part: Chapter XIII" in text and "Step 1 of 9" in text
    assert all(f"[{p.ref}]" in text for p in passages)


def test_stored_steps_survive_a_round_trip(tmp_path):
    stored = WorkSteps(
        "w",
        "claude-haiku-5-5",
        "2026-11-05",
        {"1": [StepNote(["1.1"], "A note."), StepNote(["1.2"], words(70), ["too_long"])]},
    )
    save(tmp_path, stored)
    back = load(tmp_path, "w")
    assert back.parts["1"][0].shown == "A note."
    assert back.parts["1"][1].shown is None  # flagged notes are never shown
    assert load(tmp_path, "missing") is None


def client_for(session: Session, content_dir) -> TestClient:
    app = create_app(Settings(content_dir=content_dir))
    app.dependency_overrides[db_session] = lambda: session
    return TestClient(app)


def test_without_notes_a_part_is_still_read_in_steps(leviathan: Session, tmp_path):
    client = client_for(leviathan, tmp_path)
    first = client.get("/works/hobbes_leviathan/parts/13/steps/0").json()
    assert first["index"] == 0 and first["total"] > 1 and first["note"] is None
    assert first["passages"][0]["ref"] == "13.1"
    assert first["next_part"]["key"] == "14"
    last = client.get(f"/works/hobbes_leviathan/parts/13/steps/{first['total'] - 1}")
    assert last.status_code == 200
    assert client.get(f"/works/hobbes_leviathan/parts/13/steps/{first['total']}").status_code == 404
    assert client.get("/works/hobbes_leviathan/parts/nope/steps/0").status_code == 404


def test_stored_notes_and_their_steps_are_served(leviathan: Session, tmp_path):
    (tmp_path / "steps").mkdir()
    refs = [p.ref for p in chapter(leviathan)]
    save(
        tmp_path / "steps",
        WorkSteps(
            "hobbes_leviathan",
            "claude-haiku-5-5",
            "2026-11-05",
            {
                "13": [
                    StepNote(refs[:2], "Hobbes starts from equality."),
                    StepNote(refs[2:], None, ["empty"]),
                ]
            },
        ),
    )
    client = client_for(leviathan, tmp_path)
    first = client.get("/works/hobbes_leviathan/parts/13/steps/0").json()
    assert first["total"] == 2
    assert [p["ref"] for p in first["passages"]] == refs[:2]
    assert (first["note"], first["note_model"]) == (
        "Hobbes starts from equality.",
        "claude-haiku-5-5",
    )
    assert client.get("/works/hobbes_leviathan/parts/13/steps/1").json()["note"] is None


def test_a_passage_can_be_found_by_its_step(leviathan: Session, tmp_path):
    client = client_for(leviathan, tmp_path)
    total = client.get("/works/hobbes_leviathan/parts/13/steps/0").json()["total"]
    found = client.get("/works/hobbes_leviathan/parts/13/steps", params={"ref": "13.9"}).json()
    assert 0 <= found["index"] < total
    page = client.get(f"/works/hobbes_leviathan/parts/13/steps/{found['index']}").json()
    assert "13.9" in [p["ref"] for p in page["passages"]]
    missing = client.get("/works/hobbes_leviathan/parts/13/steps", params={"ref": "99.9"})
    assert missing.status_code == 404
