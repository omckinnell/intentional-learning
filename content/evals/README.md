# Evals

Gold sets for measuring AI features before relying on them (D-031).

## `companion_questions.json`

27 questions across all 11 works, asked as if the reader is on a given part:

| Kind | What a good answer does |
|---|---|
| `locate` | Finds and quotes the passage |
| `explain` | Explains the passage in the text's own terms, citing it |
| `premise` | Corrects a question that assumes something the text contradicts |
| `out_of_scope` | Says the text doesn't address it, and quotes nothing |

Each answerable question lists `expected_refs` (a good answer cites at least one) and `must_cover` (required points; any listed alternative counts). `apps/api/tests/test_companion_eval.py` checks every expected citation exists and contains its required points.

## Scoring

```bash
cd apps/api
.venv/bin/python -m api.evals.companion --answers answers.json
```

`answers.json` maps question ids to answers in the companion's answer shape (`api/companion/answer.py`). The command prints each metric against its threshold and exits non-zero if any fails:

| Metric | Threshold |
|---|---|
| Citation validity: cited passages exist, quotes verbatim | 100% |
| Answerable questions citing an expected passage | ≥ 85% |
| Required points covered (mean) | ≥ 80% |
| Out-of-scope questions declined without quoting | 100% |
| Answerable questions wrongly declined | ≤ 5% |

## Growing the set

Add a question whenever the companion gets something wrong, and for every new work. Check each expected citation against `content/texts` before committing; the tests will fail if a citation or required point isn't in the text.
