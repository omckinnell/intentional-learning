"""Step notes (D-064), from apps/api:

.venv/bin/python -m api.steps generate --work hobbes_leviathan   # costs money (cents)
"""

import argparse

from sqlalchemy import select

from api.config import Settings
from api.db.models import Passage, Work
from api.db.session import make_engine, make_sessionmaker
from api.steps.generate import NoteError, generate_part
from api.steps.store import new_work, save
from api.summaries.generate import part_keys


def generate(settings: Settings, work_id: str, parts: list[str] | None = None) -> None:
    import anthropic  # only needed for live runs

    if settings.anthropic_api_key is None:
        raise SystemExit("ANTHROPIC_API_KEY isn't set in apps/api/.env")
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key.get_secret_value())
    engine = make_engine(settings)
    sessions = make_sessionmaker(engine)
    directory = settings.content_dir / "steps"
    try:
        with sessions() as session:
            if session.get(Work, work_id) is None:
                raise SystemExit(f"No work {work_id!r} in the database")
            keys = part_keys(session, work_id)
        stored = new_work(work_id, settings.companion_model)
        only = set(parts) if parts else None
        failed = []
        for key in keys:
            if only is not None and (key or "all") not in only:
                continue
            with sessions() as session:
                passages = list(
                    session.scalars(
                        select(Passage)
                        .where(Passage.work_id == work_id, Passage.part_key == key)
                        .order_by(Passage.seq)
                    )
                )
                try:
                    part = generate_part(
                        session,
                        client,
                        session.get(Work, work_id),
                        passages,
                        model=settings.companion_model,
                        effort=settings.companion_effort,
                    )
                    stored.parts[key] = part.steps
                    flagged = sum(1 for s in part.steps if s.flags)
                    print(
                        f"  {key or 'all':8} {len(part.steps)} steps"
                        + (f", {flagged} flagged" if flagged else "")
                    )
                except NoteError as error:
                    failed.append(key)
                    print(f"  {key or 'all':8} failed: {error}")
                session.commit()  # keep the usage row
        print(f"Saved {save(directory, stored)}" + (f"; failed parts: {failed}" if failed else ""))
    finally:
        engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m api.steps")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("generate", help="write step notes for a work (costs money)")
    run.add_argument("--work", required=True)
    run.add_argument("--part", action="append", help="only these parts (a trial run)")
    args = parser.parse_args()
    if args.command == "generate":
        generate(Settings(), args.work, args.part)


if __name__ == "__main__":
    main()
