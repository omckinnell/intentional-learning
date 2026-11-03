"""Levelled summaries (D-038), from apps/api:

.venv/bin/python -m api.summaries generate --work marcus_meditations   # costs money
.venv/bin/python -m api.summaries review   # rewrite content/summaries/REVIEW.md
.venv/bin/python -m api.summaries load     # load what readers may see into the database
"""

import argparse

from api.config import Settings
from api.db.models import Work
from api.db.session import make_engine, make_sessionmaker
from api.evals.companion import passage_texts
from api.summaries import review
from api.summaries.generate import SummaryError, generate_part, part_keys
from api.summaries.load import load_summaries
from api.summaries.store import load_all, new_work, save


def generate(settings: Settings, work_id: str) -> None:
    import anthropic  # only needed for live runs

    if settings.anthropic_api_key is None:
        raise SystemExit("ANTHROPIC_API_KEY isn't set in apps/api/.env")
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key.get_secret_value())
    engine = make_engine(settings)
    sessions = make_sessionmaker(engine)
    try:
        with sessions() as session:
            work = session.get(Work, work_id)
            if work is None:
                raise SystemExit(f"No work {work_id!r} in the database")
            keys = part_keys(session, work_id)
        summaries = new_work(work_id, settings.companion_model, settings.companion_effort)
        failed = []
        for key in keys:
            with sessions() as session:
                try:
                    part = generate_part(
                        session,
                        client,
                        session.get(Work, work_id),
                        key,
                        model=settings.companion_model,
                        effort=settings.companion_effort,
                    )
                    summaries.add(part)
                    removed = sum(len(r.removed_quotes) for r in part.levels.values())
                    flags = {lvl: r.flags(lvl) for lvl, r in part.levels.items() if r.flags(lvl)}
                    print(
                        f"  {key or 'all':8} done"
                        + (f", {removed} quote(s) removed" if removed else "")
                        + (f", flagged {flags}" if flags else "")
                    )
                except SummaryError as error:
                    failed.append(key)
                    print(f"  {key or 'all':8} failed: {error}")
                session.commit()  # keep the usage row
    finally:
        engine.dispose()
    if failed:
        raise SystemExit(f"Not saved: parts {failed} failed. Re-run to try again.")
    summaries.draw_sample()
    path = save(settings.content_dir / "summaries", summaries)
    print(f"Saved {len(summaries.orientations)} orientations to {path}")


def write_review(settings: Settings) -> None:
    summaries_dir = settings.content_dir / "summaries"
    works = load_all(summaries_dir)
    texts = {w.work_id: passage_texts(w.work_id) for w in works}
    (summaries_dir / "REVIEW.md").write_text(review.render(works, texts), encoding="utf-8")
    print(f"Wrote {summaries_dir / 'REVIEW.md'}")


def load(settings: Settings) -> None:
    engine = make_engine(settings)
    try:
        with make_sessionmaker(engine)() as session:
            loaded = load_summaries(session, settings.content_dir / "summaries")
            session.commit()
    finally:
        engine.dispose()
    for work_id, count in loaded.items():
        print(f"  {work_id}: {count} orientations shown to readers")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m api.summaries")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser(
        "generate", help="generate a work's orientations (costs money)"
    ).add_argument("--work", required=True)
    commands.add_parser("review", help="rewrite the review sheet")
    commands.add_parser("load", help="load reviewed orientations into the database")
    args = parser.parse_args()
    settings = Settings()
    if args.command == "generate":
        generate(settings, args.work)
    elif args.command == "review":
        write_review(settings)
    else:
        load(settings)


if __name__ == "__main__":
    main()
