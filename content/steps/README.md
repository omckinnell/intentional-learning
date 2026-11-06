# Step notes

The step-by-step reader shows a part a few passages at a time, about 150–300 words per step, each with a short **Guide's note** (D-064).

`<work_id>.json` holds each part's steps:
- each step's passage refs
- its note: one or two sentences, 35 words at most
- any flags

A step's boundaries are stored with its note, so a note always sits beside the passages it was written for. A note flagged by its checks (empty, or over 60 words) is never shown; its step still is.

**Generate** (from `apps/api`; costs money, a few cents per long work):

```
.venv/bin/python -m api.steps generate --work hobbes_leviathan
.venv/bin/python -m api.steps generate --work hobbes_leviathan --part 13   # a trial on one part
```

Each step is one small Haiku request: the step, plus the step before it for continuity. A request for a whole part's notes at once came back with the wrong number of notes too often.

Works without a file are still read step by step, without notes.

**Status (2026-11-05):** all 11 works generated, at the founder's go-ahead. That's 3,536 steps, 1 flagged, averaging about 41 words, for $0.77 in total including the pilot. A spot-check of four notes against their passages found them accurate. Still worth doing: grade a sample with the faithfulness grader (D-036).
