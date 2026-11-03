# Intentional Learning Platform _(working name)_

A calm, intentional learning platform: read real sources with an AI companion, discover how ideas connect across disciplines, and keep what matters in a personal commonplace book.

**Status:** Phase 2 — technical foundation. See [docs/ROADMAP.md](docs/ROADMAP.md).

## Code

| Folder | What it is |
|---|---|
| [apps/api](apps/api/README.md) | FastAPI backend (Python 3.12+) |
| [apps/web](apps/web/README.md) | Next.js web app (TypeScript, Tailwind) |
| [content/paper-graph](content/paper-graph/README.md) | Hand-built knowledge graph seed data |
| `scripts/` | Content tooling (paper-graph validator) |

## Local setup (macOS)

One-time installs, with [Homebrew](https://brew.sh):

```bash
brew install node postgresql@17 pgvector
brew services start postgresql@17      # runs Postgres in the background and at login
createdb intentional_learning
createdb intentional_learning_test
psql -d intentional_learning -c "create extension if not exists vector"
psql -d intentional_learning_test -c "create extension if not exists vector"
```

Homebrew's Postgres binaries aren't on the `PATH` by default; add `/opt/homebrew/opt/postgresql@17/bin` to your shell profile to use `psql` directly. To stop the background database: `brew services stop postgresql@17`.

Then follow [apps/api/README.md](apps/api/README.md) for the API and [apps/web/README.md](apps/web/README.md) for the web app.

The hand-built paper graph lives in [content/paper-graph](content/paper-graph/README.md); start with its [review sheet](content/paper-graph/REVIEW.md).

## Docs

| Document | What it holds |
|---|---|
| [docs/PRD.md](docs/PRD.md) | Product requirements: vision, MVP scope, structure, connection and AI architecture |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Decision log — what was decided, why, and the tradeoff |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Phases, exit tests and progress checklists |
| [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md) | Unresolved questions, starting with founder decisions |
| [docs/DESIGN.md](docs/DESIGN.md) | Visual identity, navigation, screen-by-screen design decisions, link to the wireframes |
