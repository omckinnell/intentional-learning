# Threads

Short routes through the graph (D-056). `threads.json` holds each thread's:
- `id`
- `title`
- `premise`: one line on the question it follows
- `stops`: 3–6 node ids, in order

**Rules** (checked by `apps/api/tests/test_threads.py`):
- Each pair of neighbouring stops must be joined by a **published, curated** connection. Its explanation is the step's "why it leads on". The thread adds only the order, the title and the premise.
- There must be at least one **bridge** (first and last stops in different starting points) for every pair of the five starting points (PRD §8).
- No stop may repeat.

If a connection a thread uses is later withdrawn, the app leaves that thread out until it's fixed, and the test fails so someone notices.

**Status:** the first 13 (10 bridges, 3 within a starting point) were drafted by Claude from the curated paper graph on 2026-11-04. The premises were checked against the connections' own explanations. They're awaiting the founder's read.
