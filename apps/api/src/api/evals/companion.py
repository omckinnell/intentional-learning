"""Scoring the reader companion against the gold questions (D-031).

    .venv/bin/python -m api.evals.companion --answers answers.json

``answers.json`` maps question ids to companion answers. Once the companion exists, the same
scoring runs on its live answers. These checks are automatic and free; a model-graded check of
whether interpretations are supported by their passages is added with the companion.

Thresholds were set before any answer was scored, so results can't move the goalposts.
"""

import argparse
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

from api.companion.answer import CompanionAnswer, QuoteBlock
from api.companion.verify import quote_is_verbatim
from api.config import Settings
from api.ingest.manifest import load_manifest
from api.ingest.parse import parse_text

# What "good enough to show readers" means for Phase 3's exit test.
THRESHOLDS = {
    "citation_validity": 1.00,  # every cited ref exists and every quote is verbatim
    "expected_passage_rate": 0.85,  # answerable questions citing at least one expected passage
    "mean_coverage": 0.80,  # share of required points an answer covers, on average
    "abstention_accuracy": 1.00,  # out-of-scope questions answered "not in the text", no quotes
    "max_false_abstention_rate": 0.05,  # answerable questions wrongly declined
    # Simple questions (what a word means, who a name is) answered briefly (D-041).
    "short_gloss_rate": 0.75,
}

GLOSS_MAX_WORDS = 60  # in the whole answer, quotes included


@dataclass(frozen=True)
class GoldQuestion:
    id: str
    kind: (
        str  # locate, explain, premise, gloss, out_of_scope; or highlight (explain_highlights.json)
    )
    work_id: str
    part_key: str
    question: str
    expected_refs: list[str]
    must_cover: list[list[str]]

    @property
    def answerable(self) -> bool:
        return self.kind != "out_of_scope"


@dataclass(frozen=True)
class QuestionScore:
    question_id: str
    kind: str
    invalid_refs: list[str]
    unverified_quotes: list[str]  # refs of quotes not found verbatim
    cited_expected: bool | None  # None when no passage is expected (out of scope, glosses)
    coverage: float | None
    abstained: bool
    words: int = 0

    @property
    def citations_valid(self) -> bool:
        return not self.invalid_refs and not self.unverified_quotes


@dataclass
class EvalReport:
    scores: list[QuestionScore] = field(default_factory=list)

    def metric(self, name: str) -> float:
        answerable = [s for s in self.scores if s.kind != "out_of_scope"]
        out_of_scope = [s for s in self.scores if s.kind == "out_of_scope"]

        def share(items, test) -> float:
            return sum(1 for s in items if test(s)) / len(items) if items else 1.0

        if name == "citation_validity":
            return share(self.scores, lambda s: s.citations_valid)
        if name == "expected_passage_rate":
            return share(
                [s for s in answerable if s.cited_expected is not None], lambda s: s.cited_expected
            )
        if name == "mean_coverage":
            values = [s.coverage for s in answerable if s.coverage is not None]
            return sum(values) / len(values) if values else 1.0
        if name == "abstention_accuracy":
            return share(out_of_scope, lambda s: s.abstained and s.citations_valid)
        if name == "max_false_abstention_rate":
            return share(answerable, lambda s: s.abstained)
        if name == "short_gloss_rate":
            glosses = [s for s in self.scores if s.kind == "gloss"]
            return share(glosses, lambda s: not s.abstained and s.words <= GLOSS_MAX_WORDS)
        raise KeyError(name)

    def passes(self) -> dict[str, bool]:
        results = {}
        for name, threshold in THRESHOLDS.items():
            value = self.metric(name)
            results[name] = value <= threshold if name.startswith("max_") else value >= threshold
        return results


def load_gold(path: Path) -> list[GoldQuestion]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [GoldQuestion(**q) for q in data["questions"]]


@cache
def passage_texts(work_id: str) -> dict[str, str]:
    """ref -> text for a work, parsed from the committed texts (no database needed)."""
    texts = Settings().content_dir / "texts"
    spec = {w.work_id: w for w in load_manifest(texts / "manifest.json")}[work_id]
    parsed = parse_text((texts / spec.filename).read_text(encoding="utf-8"), spec)
    return {p.ref: p.body for p in parsed}


def coverage(question: GoldQuestion, answer: CompanionAnswer) -> float | None:
    if not question.must_cover:
        return None
    text = answer.plain_text().lower()
    covered = sum(1 for group in question.must_cover if any(a.lower() in text for a in group))
    return covered / len(question.must_cover)


def score(question: GoldQuestion, answer: CompanionAnswer) -> QuestionScore:
    texts = passage_texts(question.work_id)
    cited = answer.cited_refs()
    return QuestionScore(
        question_id=question.id,
        kind=question.kind,
        invalid_refs=sorted(r for r in cited if r not in texts),
        unverified_quotes=[
            block.ref
            for block in answer.blocks
            if isinstance(block, QuoteBlock)
            and (block.ref not in texts or not quote_is_verbatim(block.text, texts[block.ref]))
        ],
        cited_expected=bool(cited & set(question.expected_refs))
        if question.expected_refs
        else None,
        coverage=coverage(question, answer) if question.answerable else None,
        abstained=not answer.answerable
        and not any(isinstance(b, QuoteBlock) for b in answer.blocks),
        words=len(answer.plain_text().split()),
    )


def evaluate(
    questions: list[GoldQuestion], answer_for: Callable[[GoldQuestion], CompanionAnswer | None]
) -> EvalReport:
    report = EvalReport()
    for question in questions:
        answer = answer_for(question)
        if answer is not None:
            report.scores.append(score(question, answer))
    return report


def format_report(report: EvalReport) -> str:
    lines = [f"Companion eval: {len(report.scores)} answers scored", ""]
    for name, ok in report.passes().items():
        lines.append(
            f"{'PASS' if ok else 'FAIL'}  {name:26} {report.metric(name):6.2f}  "
            f"(threshold {THRESHOLDS[name]:.2f})"
        )
    long_glosses = {
        s.question_id for s in report.scores if s.kind == "gloss" and s.words > GLOSS_MAX_WORDS
    }
    problems = [
        s
        for s in report.scores
        if not s.citations_valid or s.cited_expected is False or s.question_id in long_glosses
    ]
    if problems:
        lines += ["", "Answers to look at:"]
        for s in problems:
            detail = []
            if s.invalid_refs:
                detail.append(f"cites missing refs {s.invalid_refs}")
            if s.unverified_quotes:
                detail.append(f"quotes not verbatim at {s.unverified_quotes}")
            if s.cited_expected is False:
                detail.append("didn't cite an expected passage")
            if s.question_id in long_glosses:
                detail.append(f"{s.words} words for a simple question (most {GLOSS_MAX_WORDS})")
            lines.append(f"  {s.question_id}: {'; '.join(detail)}")
    return "\n".join(lines)


def live_answers(questions: list[GoldQuestion], save_to: Path) -> dict[str, CompanionAnswer]:
    """Ask the real companion every question (paid calls, each logged in ai_usage)."""
    import anthropic  # only needed for live runs

    from api.companion.ask import CompanionError, ask
    from api.companion.explain import explain
    from api.db.session import make_engine, make_sessionmaker
    from api.routes.works import spelling_dir
    from api.texts.spelling import spelling_list

    settings = Settings()
    if settings.anthropic_api_key is None:
        raise SystemExit("ANTHROPIC_API_KEY isn't set in apps/api/.env")
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key.get_secret_value())
    engine = make_engine(settings)
    answers: dict[str, CompanionAnswer] = {}
    try:
        for question in questions:
            with make_sessionmaker(engine)() as session:
                part_key = "" if question.part_key == "all" else question.part_key
                common = dict(model=settings.companion_model, effort=settings.companion_effort)
                try:
                    if question.kind == "highlight":  # explain_highlights.json (D-040)
                        result = explain(
                            session,
                            client,
                            work_id=question.work_id,
                            part_key=part_key,
                            ref=question.expected_refs[0],
                            highlight=question.question,
                            spelling=spelling_list(spelling_dir(settings), question.work_id),
                            **common,
                        )
                    else:
                        result = ask(
                            session,
                            client,
                            work_id=question.work_id,
                            part_key=part_key,
                            question=question.question,
                            **common,
                        )
                    answers[question.id] = result.answer
                    note = (
                        f"removed {len(result.removed_quotes)} quote(s)"
                        if result.removed_quotes
                        else ""
                    )
                    print(f"  {question.id:10} answered {note}")
                except CompanionError as error:
                    print(f"  {question.id:10} failed: {error}")
                session.commit()  # keep the usage rows
    finally:
        engine.dispose()
    save_to.write_text(
        json.dumps({qid: a.model_dump() for qid, a in answers.items()}, indent=2), encoding="utf-8"
    )
    print(f"Saved {len(answers)} answers to {save_to}\n")
    return answers


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m api.evals.companion")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--answers", type=Path, help="score saved answers: question id -> answer")
    source.add_argument(
        "--live", type=Path, metavar="SAVE_TO", help="ask the real companion (costs money), save"
    )
    parser.add_argument(
        "--gold", type=Path, default=Settings().content_dir / "evals" / "companion_questions.json"
    )
    args = parser.parse_args()
    questions = load_gold(args.gold)

    if args.live:
        answers = live_answers(questions, args.live)
    else:
        saved = json.loads(args.answers.read_text(encoding="utf-8"))
        answers = {qid: CompanionAnswer.model_validate(a) for qid, a in saved.items()}
    report = evaluate(questions, lambda q: answers.get(q.id))
    print(format_report(report))
    raise SystemExit(0 if all(report.passes().values()) else 1)


if __name__ == "__main__":
    main()
