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

| Work | Candidates | Judge included (published) | Generated |
|---|---|---|---|
| burke_reflections | 10 | 5 | 2026-11-03 |
| declaration_independence | 2 | 2 | 2026-11-03 |
| epictetus_enchiridion | 0 | 0 | 2026-11-03 |
| gettysburg_address | 0 | 0 | 2026-11-03 |
| hobbes_leviathan | 9 | 6 | 2026-11-03 |
| keynes_ecp | 4 | 1 | 2026-11-03 |
| locke_second_treatise | 4 | 2 | 2026-11-03 |
| machiavelli_prince | 1 | 1 | 2026-11-03 |
| marcus_meditations | 5 | 5 | 2026-11-03 |
| plato_republic | 1 | 1 | 2026-11-03 |
| thucydides_history | 1 | 1 | 2026-11-03 |

All eleven works cost $0.43 on Haiku 5.5: 251 reading calls ($0.39) and 108 judge calls ($0.05). Most of what the reading found was already in the paper graph.
