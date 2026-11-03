# API

FastAPI backend (D-012). Python 3.12+.

## Setup

```bash
cd apps/api
python3.12 -m venv .venv
.venv/bin/pip install -e ".[dev]"
cp .env.example .env   # optional local overrides
```

## Run

```bash
.venv/bin/uvicorn api.main:app --reload
```

Then open http://localhost:8000/health, or http://localhost:8000/docs for the interactive API docs.

## Database

Needs the local Postgres from the [repository README](../../README.md#local-setup-macos). The URL comes from `API_DATABASE_URL` (default `postgresql+psycopg://localhost/intentional_learning`).

```bash
.venv/bin/alembic upgrade head              # create or update the schema
.venv/bin/python -m api.seed.paper_graph    # load the paper graph (safe to re-run)
.venv/bin/python -m api.ingest load         # load the primary texts as passages (safe to re-run)
```

Text sources, editions and citation rules are documented in [content/texts](../../content/texts/README.md).

## Reading endpoints

| Endpoint | Returns |
|---|---|
| `GET /works` | Works that have text, with passage counts and whether a modern-spelling view exists |
| `GET /works/{work_id}` | Source metadata (edition, rights, citation scheme, notes) and the work's parts in reading order |
| `GET /works/{work_id}/parts/{part_key}?offset=&limit=` | One book or chapter's passages, plus previous and next parts |

A reader moves one part at a time with explicit previous and next links, not an endless scroll. A long part (Burke's *Reflections* is one 429-paragraph part) is paged with `offset`/`limit`. Single-part works use the key `all`.

Where a work has a modern-spelling list (`content/texts/modern-spelling/`, D-028), each passage also carries `modern_body`: the same text with listed words respelled. It's for display only; quotes and citations always use `body`.

Interactive docs: http://localhost:8000/docs while the API is running.

After changing a model in `src/api/db/models.py`:

```bash
.venv/bin/alembic revision --autogenerate -m "describe the change"
```

Then **read the generated file** in `migrations/versions/` before committing; autogenerate misses some things, such as renames. A test fails if models and migrations drift apart.

Tests use a separate database, `intentional_learning_test` (or `API_TEST_DATABASE_URL`), whose schema is wiped at the start of each run. Locally, database tests are skipped if it isn't reachable; in CI they fail.

### Schema at a glance

| Layer | Tables |
|---|---|
| Shared graph (D-003) | `nodes`, `edges`, `works`, `passages` |
| Personal overlay | `users`, `user_starting_points`, `user_preferences`, `user_node_states`, `user_edges`, `commonplace_entries` |

Vocabularies (node types, connection types, starting points…) live in `src/api/db/vocab.py` and are enforced with CHECK constraints.

## The reader companion

`POST /works/{work_id}/parts/{part_key}/ask` with `{"question": "..."}` (needs sign-in) returns a cited answer: `quote`, `interpretation` and `disagreement` blocks, plus `checks` saying what verification removed (D-031, D-033). It needs `ANTHROPIC_API_KEY` in `.env`; without it the endpoint returns 503.

```bash
.venv/bin/python -m api.evals.companion --live answers.json   # ask all 27 gold questions (~3¢ on Haiku 5.5)
.venv/bin/python -m api.evals.companion --answers answers.json  # re-score saved answers, free
.venv/bin/python -m api.evals.faithfulness --answers answers.json --save grades.json  # grade explanations (~$0.50–1.25 on Opus)
.venv/bin/python -m api.evals.faithfulness --grades grades.json  # re-read saved grades, free
```

`POST /works/{work_id}/parts/{part_key}/explain` with `{"ref": "4.3", "text": "..."}` (needs sign-in) explains highlighted words. The words must appear in that passage (or its modern-spelling view), or it returns 422 (D-040). Score it on the highlight gold set with `--gold ../../content/evals/explain_highlights.json`.

## Levelled summaries

`GET /works/{work_id}/parts/{part_key}/summary?level=beginner|intermediate|advanced` returns a reviewed orientation to read before the part, in the companion's block shape, or 404 if none is reviewed yet (D-038). Open to everyone, like reading: summaries are generated offline, so serving them costs nothing.

```bash
.venv/bin/python -m api.summaries generate --work marcus_meditations  # costs money (well under 1¢ a part on Haiku)
.venv/bin/python -m api.summaries review   # rewrite content/summaries/REVIEW.md
.venv/bin/python -m api.summaries load     # load reviewed orientations into the database
```

See [content/summaries](../../content/summaries/README.md) for the review process.

## Review tool

`GET /review/next` and `POST /review/{edge_id}` with `{"verdict": "include" | "reject" | "skip", "reason": ...}` back the web app's `/review` page (D-046). Only accounts in `API_REVIEWERS` (in `.env`, user id → name) can use them. The judge's verdict is returned only after a decision, so review stays blind.

## AI usage and cost

Every model call must be logged (D-030):

```python
from api.ai.tokens import TokenUsage
from api.ai.usage import record_usage

record_usage(
    session,
    feature="companion",  # one of api.db.vocab.AI_FEATURES
    model="claude-opus-5-5",
    usage=TokenUsage.from_response_usage(response.usage),
    user_id=reader_id,  # or None
    latency_ms=elapsed_ms,
    request_id=response_request_id,
)
```

Costs come from `src/api/ai/pricing.py`, whose header gives the source page and the date the prices were checked. Update both when prices change or a new model is used.

```bash
.venv/bin/python -m api.ai.report --days 30   # cost by feature and model, per reader
```

## Check

```bash
.venv/bin/ruff check . && .venv/bin/ruff format --check . && .venv/bin/pytest
```

CI runs the same three commands on every pull request.

## Layout

```
src/api/
  main.py      # create_app(): the application factory
  config.py    # Settings, read from API_* environment variables
  deps.py      # shared FastAPI dependencies
  routes/      # one module per area of the API
  db/          # models, vocabularies, engine and sessions
  seed/        # loaders for content (the paper graph)
  ingest/      # fetch, parse and load primary texts
  texts/       # reading-time helpers (modern-spelling view)
  ai/          # AI usage logging, prices and the cost report
  companion/   # answer shape, retrieval, the Claude call, verbatim checks
  evals/       # scoring AI features against gold sets
  summaries/   # levelled orientations: generate, review sheet, load
migrations/    # Alembic migrations
tests/
```

`create_app()` takes an optional `Settings` so tests can build an app with their own configuration and no environment setup.
