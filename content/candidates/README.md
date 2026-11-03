# Candidate connections

Connections proposed by reading the texts (D-045), waiting for the founder's review. One file per work, from `apps/api`:

```bash
.venv/bin/python -m api.connections.candidates generate --work hobbes_leviathan   # costs money (about 10¢ for Leviathan)
.venv/bin/python -m api.connections.candidates load   # add them to the review queue as proposed edges
```

Each candidate has:
- a source, type and target, at least one of them the work
- an explanation
- the passage `ref` it rests on, with a `quote` checked to be verbatim
- the judge's verdict (D-044)

`dropped` counts what was filtered out before judging, and why. Loading publishes what the judge includes and rejects the rest, labelled AI-reviewed (D-048). Set `API_TRUST_JUDGE=false` to send candidates to `/review` instead.

| Work | Candidates | Judge included | Generated |
|---|---|---|---|
| hobbes_leviathan | 9 | 6 | 2026-11-03 |
| keynes_ecp | 4 | 1 | 2026-11-03 |
