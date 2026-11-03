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
migrations/    # Alembic migrations
tests/
```

`create_app()` takes an optional `Settings` so tests can build an app with their own configuration and no environment setup.
