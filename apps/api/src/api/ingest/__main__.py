"""Command line for text ingestion. Run from apps/api:

    .venv/bin/python -m api.ingest fetch [WORK_ID ...] [--from-dir DIR]
    .venv/bin/python -m api.ingest check [WORK_ID ...]
    .venv/bin/python -m api.ingest load  [WORK_ID ...]

fetch downloads Gutenberg sources and saves the cut text to content/texts/ (manual sources are
skipped; they're saved by hand). --from-dir reads already-downloaded pg<ebook>.txt files instead.
check parses saved texts and prints a summary. load writes passages to the database.
"""

import argparse
import sys
from pathlib import Path

from api.config import Settings
from api.ingest.fetch import cut, fetch_gutenberg, strip_gutenberg_boilerplate
from api.ingest.manifest import WorkSpec, load_manifest
from api.ingest.parse import parse_text


def texts_dir(settings: Settings) -> Path:
    return settings.content_dir / "texts"


def select(works: list[WorkSpec], ids: list[str]) -> list[WorkSpec]:
    if not ids:
        return works
    known = {w.work_id: w for w in works}
    unknown = [i for i in ids if i not in known]
    if unknown:
        sys.exit(f"unknown work ids: {', '.join(unknown)}")
    return [known[i] for i in ids]


def cmd_fetch(works: list[WorkSpec], directory: Path, from_dir: Path | None) -> None:
    for spec in works:
        if spec.source.kind != "gutenberg":
            print(f"skip   {spec.work_id} ({spec.source.kind} source)")
            continue
        if from_dir:
            raw = (from_dir / f"pg{spec.source.ebook}.txt").read_text(encoding="utf-8-sig")
            text = cut(strip_gutenberg_boilerplate(raw), spec)
        else:
            text = fetch_gutenberg(spec)
        (directory / spec.filename).write_text(text, encoding="utf-8")
        print(f"saved  {spec.work_id}: {len(text):,} characters")


def cmd_check(works: list[WorkSpec], directory: Path) -> None:
    for spec in works:
        passages = parse_text((directory / spec.filename).read_text(encoding="utf-8"), spec)
        sections = len({p.section for p in passages})
        first, last = passages[0], passages[-1]
        print(
            f"{spec.work_id:28} {len(passages):5} passages {sections:4} sections  "
            f"first {first.ref!r}  last {last.ref!r}"
        )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m api.ingest")
    parser.add_argument("command", choices=["fetch", "check", "load"])
    parser.add_argument("work_ids", nargs="*")
    parser.add_argument("--from-dir", type=Path)
    args = parser.parse_args(argv)

    settings = Settings()
    directory = texts_dir(settings)
    works = select(load_manifest(directory / "manifest.json"), args.work_ids)

    if args.command == "fetch":
        cmd_fetch(works, directory, args.from_dir)
    elif args.command == "check":
        cmd_check(works, directory)
    else:
        from api.ingest.load import load_works

        counts = load_works(settings, works, directory)
        for work_id, n in counts.items():
            print(f"loaded {work_id}: {n} passages")


if __name__ == "__main__":
    main()
