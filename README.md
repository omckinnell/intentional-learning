# Intentional Learning Platform _(working name)_

A reading app for curious college students. Read real sources with an AI guide, see how ideas connect across history, politics, philosophy and economics, and keep what matters in a personal notebook.

**Status:** in development. The core features are built, and the next step is a private beta with students. See the [roadmap](docs/ROADMAP.md).

![Home screen with three ways in: Explore, Understand and Reflect](docs/images/home.png)

## What it does

**Read the real thing, with help.** The library has 11 works, from Plato's *Republic* to Keynes. Each one is broken into short steps with a guide's note under the text. The author's words and the AI's explanation are always kept visibly separate.

![Hobbes's Leviathan, with a guide's note under the passage](docs/images/reader.png)

**See how ideas connect.** A map links 60 ideas through 87 connections, such as how the French Revolution ties into politics, war and money.

![Map of 60 ideas and their connections](docs/images/map.png)

**Know what to trust.** Idea pages label each claim and cite the source under it.

![Idea page on social contract theory with labelled, cited claims](docs/images/idea.png)

**Stop when you're done.** Reading sessions have an end. There's no endless feed and no leaderboard.

## How it's built

| Part | Tools |
|---|---|
| [Backend](apps/api/README.md) | Python, FastAPI, SQLAlchemy, PostgreSQL |
| [Web app](apps/web/README.md) | Next.js, TypeScript, Tailwind CSS |
| AI guide | Claude API, with quotes checked against the source text |
| Sign-in | Supabase |
| [Idea map data](content/paper-graph/README.md) | Hand-built CSV files, checked by a script |

**Testing.** The backend has 389 automated test cases, which run on every pull request along with checks on the web app and the content.

**Measuring the AI.** [Test sets](content/evals/README.md) score the guide on things like whether its quotes are real and whether it admits when a text doesn't answer the question. The results were used to choose between models on quality and cost.

**How it's made.** I set the direction, make the product decisions and review the work, and Claude Code writes the code in small pull requests. The [decision log](docs/DECISIONS.md) records what was decided and why.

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
