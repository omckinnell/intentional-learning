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
tests/
```

`create_app()` takes an optional `Settings` so tests can build an app with their own configuration and no environment setup.
