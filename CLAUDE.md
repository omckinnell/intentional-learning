# CLAUDE.md

Guidance for Claude when working in this repository.

## What this is
An intentional learning and connection-discovery platform. Read [docs/PRD.md](docs/PRD.md) before proposing features or architecture. The core loop is **Read → Connect → Keep**; Explore, Understand and Reflect are entry points into it.

## Keeping the docs current
These docs are the project's memory across sessions. Update them as part of the work, not afterwards:

- **New or changed decision** → add or supersede an entry in `docs/DECISIONS.md` (never renumber or delete).
- **Feature completed or phase progress** → tick it in `docs/ROADMAP.md` and update "Current phase."
- **Question raised or answered** → `docs/OPEN_QUESTIONS.md`.
- **Scope change** → `docs/PRD.md`, with the "Last updated" date.

## Working rules
- The founder knows code well, especially Python, and reviews every build but doesn't have time to write it (D-019). Work in small, focused branches with tests and a short what-and-why description. Explain architecture and product reasoning, not language basics.
- The first user is a ~20-year-old college student (D-017): phone-first, short sessions, and a companion that explains and cites but never drafts graded work.
- Don't add dependencies, paid services or infrastructure without saying so and recording a decision.
- Never blur source text and AI interpretation. Never trade source accuracy for a better-sounding explanation.
- Personal progress, milestones and streaks are welcome (D-066); comparison with other people is not: no leaderboards, public counts or social pressure. Still no infinite scroll, artificial urgency, push notifications, engagement-ranked feeds or guilt for a day off.
- AI components may propose actions; only the user performs them.
- Challenge assumptions and offer alternatives when something in the plan looks wrong.
