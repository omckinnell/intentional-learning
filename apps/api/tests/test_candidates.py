"""Candidate connections from the texts (Phase 4c), with a scripted model: no network, no cost."""

import json
from contextlib import nullcontext
from types import SimpleNamespace

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config import Settings
from api.connections.candidates import (
    EXTRACT_PROMPT,
    WINDOW_CHARS,
    Candidate,
    checked,
    generate,
    load_candidates,
    save,
    windows_of,
)
from api.connections.judge import JUDGE_PROMPT
from api.db.models import AiUsage, Edge, Passage
from api.ingest.load import load_work
from api.seed.paper_graph import seed_paper_graph
from tests.test_ingest_load import SPECS, text_of

NEW = {  # a link the paper graph doesn't have
    "other": "might_makes_right",
    "direction": "from_work",
    "type": "shares_premise_with",
    "explanation": "Without a common power there is no law and so no injustice.",
    "ref": "13.13",
    "quote": "where no Law, no Injustice",
}
KNOWN = {  # the paper graph's E18: Leviathan critiques Aristotle's Politics
    **NEW,
    "other": "aristotle_politics",
    "type": "critiques",
    "ref": "17.7",
    "quote": "by Aristotle numbred amongst Politicall creatures",
}
MISQUOTED = {**NEW, "other": "social_contract", "quote": "life is a war of all against all"}
INVENTED = {**NEW, "other": "no_such_idea"}

INCLUDE = {
    "rationale": "The passage states it.",
    "verdict": "include",
    "reason": "none",
    "contested": False,
    "confidence": "high",
}


class ScriptedModel:
    """Answers extraction calls with the ``proposals`` whose passage is in the window, and judge
    calls with an include."""

    def __init__(self, proposals: list[dict]):
        self.proposals = proposals
        self.requests: list[dict] = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.requests.append(kwargs)
        message = kwargs["messages"][0]["content"]
        if kwargs["system"] == JUDGE_PROMPT:
            payload = INCLUDE
        else:  # each proposal comes back from the window that holds its passage
            payload = {
                "proposals": [p for p in self.proposals if f'<passage ref="{p["ref"]}"' in message]
            }
        return SimpleNamespace(
            model=kwargs["model"],
            stop_reason="end_turn",
            content=[SimpleNamespace(type="text", text=json.dumps(payload))],
            usage=SimpleNamespace(
                input_tokens=10_000,
                output_tokens=200,
                cache_read_input_tokens=0,
                cache_creation_input_tokens=0,
                cache_creation=None,
            ),
            _request_id="req",
        )


@pytest.fixture
def leviathan(session: Session) -> Session:
    seed_paper_graph(session, Settings().content_dir / "paper-graph")
    load_work(session, SPECS["hobbes_leviathan"], text_of("hobbes_leviathan"))
    return session


def passages_of(session: Session) -> list[Passage]:
    return list(
        session.scalars(
            select(Passage).where(Passage.work_id == "hobbes_leviathan").order_by(Passage.seq)
        )
    )


def run(session: Session, proposals: list[dict]):
    client = ScriptedModel(proposals)
    result = generate(
        lambda: nullcontext(session),
        client,
        "hobbes_leviathan",
        model="claude-haiku-5-5",
        effort="medium",
        judge_model="claude-haiku-5-5",
    )
    return result, client


# --- Windows and checks --------------------------------------------------------------------


def test_windows_stay_within_a_part_and_a_size(leviathan: Session):
    windows = windows_of(passages_of(leviathan))

    assert all(len({p.part_key for p in w}) == 1 for w in windows)
    assert all(sum(len(p.body) for p in w) <= WINDOW_CHARS or len(w) == 1 for w in windows)
    assert sum(len(w) for w in windows) == len(passages_of(leviathan))


def test_proposals_must_name_a_real_idea_cite_the_window_and_quote_exactly(leviathan: Session):
    window = next(w for w in windows_of(passages_of(leviathan)) if any(p.ref == "13.13" for p in w))
    ids = {"might_makes_right", "social_contract"}

    good = checked(NEW, "hobbes_leviathan", window, ids)
    assert isinstance(good, Candidate) and good.triple == (
        "hobbes_leviathan",
        "shares_premise_with",
        "might_makes_right",
    )
    assert checked(INVENTED, "hobbes_leviathan", window, ids) == "unknown idea"
    assert checked(MISQUOTED, "hobbes_leviathan", window, ids) == "quote not verbatim"
    assert checked({**NEW, "ref": "1.1"}, "hobbes_leviathan", window, ids) == (
        "cites a passage not in the window"
    )


def test_direction_decides_which_end_the_work_is():
    window = [SimpleNamespace(ref="13.13", body="where no Law, no Injustice", part_key="13")]
    shaped_by = checked(
        {**NEW, "direction": "to_work", "type": "influenced"},
        "hobbes_leviathan",
        window,
        {"might_makes_right"},
    )
    assert shaped_by.source_id == "might_makes_right" and shaped_by.target_id == "hobbes_leviathan"


def test_the_prompt_asks_for_grounded_links_only():
    assert "because a word or name happens to match" in EXTRACT_PROMPT
    assert '"authored"' not in EXTRACT_PROMPT and '"part_of"' not in EXTRACT_PROMPT


# --- End to end ----------------------------------------------------------------------------


def test_generate_keeps_new_verified_links_and_judges_them(leviathan: Session):
    result, client = run(leviathan, [NEW, KNOWN, MISQUOTED, INVENTED, NEW])

    assert [c.triple for c in result.candidates] == [
        ("hobbes_leviathan", "shares_premise_with", "might_makes_right")
    ]
    assert result.dropped == {
        "pair already in the graph": 1,
        "quote not verbatim": 1,
        "unknown idea": 1,
        "duplicate": 1,
    }
    assert result.candidates[0].judge["verdict"] == "include"
    features = [u.feature for u in leviathan.scalars(select(AiUsage))]
    assert features.count("connection_judge") == 1
    assert features.count("connections") == result.windows


def test_one_candidate_reaches_review_per_pair(leviathan: Session):
    # Two types for the same pair: only one goes to the founder.
    contrasts = {**NEW, "type": "contrasts_with", "ref": "13.13"}
    result, _ = run(leviathan, [NEW, contrasts])

    assert len(result.candidates) == 1
    assert result.dropped["another type for the same pair"] == 1


def test_trusting_the_judge_publishes_its_includes_as_ai_reviewed(leviathan: Session, tmp_path):
    result, _ = run(leviathan, [NEW])
    save(tmp_path, result)

    load_candidates(leviathan, tmp_path, trust_judge=True)

    edge = leviathan.scalars(select(Edge).where(Edge.provenance == "ai")).one()
    assert edge.status == "published" and edge.verdict == "include"
    assert edge.reviewed_by == "judge (claude-haiku-5-5)"


def test_loading_adds_proposed_ai_edges_once(leviathan: Session, tmp_path):
    result, _ = run(leviathan, [NEW])
    save(tmp_path, result)

    assert load_candidates(leviathan, tmp_path) == {"hobbes_leviathan": 1}
    load_candidates(leviathan, tmp_path)  # again: no duplicate

    edge = leviathan.scalars(select(Edge).where(Edge.provenance == "ai")).one()
    assert edge.status == "proposed" and edge.verdict is None
    assert edge.judge_verdict == "include" and edge.judge_model == "claude-haiku-5-5"
    assert "13.13" in edge.evidence and "where no Law, no Injustice" in edge.evidence
