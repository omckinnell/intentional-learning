"""Download a Project Gutenberg text and cut it down to the work itself.

Gutenberg's licence asks that texts redistributed without its header, footer and trademark be
stripped of all references to Project Gutenberg; the saved file keeps only the work's own text.
"""

import re
import urllib.request

from api.ingest.manifest import WorkSpec

GUTENBERG_TEXT_URL = "https://www.gutenberg.org/cache/epub/{ebook}/pg{ebook}.txt"
START_MARKER = re.compile(r"^\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG EBOOK.*$", re.M)
END_MARKER = re.compile(r"^\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG EBOOK.*$", re.M)


class FetchError(RuntimeError):
    pass


def download(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "intentional-learning-ingest"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8-sig")


def strip_gutenberg_boilerplate(raw: str) -> str:
    start, end = START_MARKER.search(raw), END_MARKER.search(raw)
    if not start or not end:
        raise FetchError("Gutenberg start/end markers not found")
    return raw[start.end() : end.start()]


def cut(text: str, spec: WorkSpec) -> str:
    """Keep lines from the cut_start match (nth occurrence) up to, not including, cut_end."""
    lines = text.replace("\r\n", "\n").split("\n")
    start = 0
    if spec.cut_start:
        hits = [i for i, line in enumerate(lines) if re.match(spec.cut_start, line)]
        if len(hits) < spec.cut_start_occurrence:
            raise FetchError(f"{spec.work_id}: cut_start {spec.cut_start!r} not found")
        start = hits[spec.cut_start_occurrence - 1]
    end = len(lines)
    if spec.cut_end:
        hits = [i for i, line in enumerate(lines) if i > start and re.match(spec.cut_end, line)]
        if not hits:
            raise FetchError(f"{spec.work_id}: cut_end {spec.cut_end!r} not found")
        end = hits[0]
    return "\n".join(lines[start:end]).strip() + "\n"


def fetch_gutenberg(spec: WorkSpec) -> str:
    if spec.source.kind != "gutenberg" or spec.source.ebook is None:
        raise FetchError(f"{spec.work_id}: not a Gutenberg source")
    raw = download(GUTENBERG_TEXT_URL.format(ebook=spec.source.ebook))
    return cut(strip_gutenberg_boilerplate(raw), spec)
