# Reflect prompts

`prompts.json` pairs a passage in the library with an **open question** from a curated connection (D-059). Each prompt has:
- `id`
- `work_id` and `ref`: the passage
- `excerpt`: a short, verbatim span of it. The page adds "…" where it starts or ends mid-sentence.
- `connection`: an edge id. Its `open_question` is the question asked.

Only the pairing is authored. The words are the source's, and the question is the reviewed graph's.

**Checked by `apps/api/tests/test_reflect.py`:**
- every excerpt is verbatim from its passage
- every connection is curated and has an open question
- the connection touches the work, or something one connection away from it

**Status:** the first 12 were chosen by Claude on 2026-11-04, across all five starting points. They're awaiting the founder's read.
