# Decision Log

One entry per significant product or architecture decision. Each records what was decided, why, and what was given up, so later work can build on it or revisit it deliberately.

**Statuses:** `Proposed` (recommended, awaiting founder confirmation) · `Accepted` · `Superseded by D-###` · `Rejected`

**Adding an entry:** copy the template at the bottom, use the next number, never renumber or delete old entries — supersede them instead.

---

## D-001 — The core loop is Read → Connect → Keep
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Treat Explore, Understand and Reflect as three entry points into a single loop — read a real source, see how it connects, keep what matters — rather than three separate features.

**Why:** The original brief describes six product types. Building them separately would produce a scattered app. A single loop keeps the experience unified and gives a clear quality bar.

**Tradeoff:** Some ideas from the brief (e.g. a standalone news product) don't fit the loop and are deferred.

---

## D-002 — MVP covers one connected content region
**Status:** Superseded by D-015 · **Date:** 2026-11-02 · **Depends on:** Q3

**Decision:** Launch with one tightly connected region — proposed as "The Making of the Modern World" (Stoics → Enlightenment → classical economics → Industrial Revolution → Marx → Great Depression → Keynes/Hayek → modern monetary policy) — at roughly 40–60 works, 150–250 concepts, 400–600 reviewed connections.

**Why:** Connections only feel surprising when the region is dense. A broad, thin library produces weak, obvious links. A narrow region is also small enough to curate properly.

**Tradeoff:** Users interested in science, art or non-Western traditions won't be served in v1.

---

## D-003 — Reviewed shared graph with a personal overlay
**Status:** Accepted (2026-11-02, Q2) · **Date:** 2026-11-02 · **Depends on:** Q2

**Decision:** Maintain one curated, human-reviewed knowledge graph shared by all users. Each user's "personal knowledge graph" is an overlay recording what they've explored, saved, can explain, hidden, and connected themselves.

**Why:** A personal graph built only from AI output would be unreliable and empty on day one. An overlay is useful immediately, keeps quality under review, and makes the "frontier" (unexplored neighbours) easy to compute.

**Tradeoff:** Requires ongoing human curation effort and an internal review tool.

---

## D-004 — Connections are typed, explained and evidenced
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Every connection has a type (`influenced`, `responds_to`, `critiques`, `extends`, `shares_premise_with`, `contrasts_with`, `contributed_to`, `applies_to`, `instance_of`, `authored`, `part_of`), an explanation, evidence (passage IDs and external citations), a review status, a debated flag, provenance and confidence.

**Why:** Untyped "related to" links hide weak connections and keyword matches. Typing and evidence make the difference between a real intellectual relationship and a superficial one visible and testable.

**Tradeoff:** More work per connection; the type list may need revising as content grows.

---

## D-005 — Local graph view first, full map later
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** The MVP map shows one node and its neighbours (one or two steps out), with explored vs. frontier styling. A zoomed-out whole-graph view is deferred.

**Why:** Force-directed whole-graph views become unreadable tangles and are poor for navigation. The local view is an actual learning tool.

**Tradeoff:** Less visually impressive in demos.

---

## D-006 — Understand uses standing questions, not live news
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** In the MVP, Understand consists of 3–5 maintained "standing questions" (e.g. "Why are interest rates where they are?") with reviewed explainers, built mainly on public-domain US government sources (Fed, BLS, CBO, CRS). Journalism is linked, not reproduced.

**Why:** Live news ingestion is the highest-risk area — publisher licensing, accuracy on fast-moving stories, and perceived bias. Standing questions deliver the "context, not coverage" goal with far less risk.

**Tradeoff:** Less timely; no coverage of breaking events.

---

## D-007 — Personal library is framed as a commonplace book
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Saved passages, notes, user connections and session "ideas to carry" live together in a commonplace book, which also feeds Reflect and review.

**Why:** Gives the product a timeless identity and ties Reflect to the user's own reading rather than generic prompts.

**Tradeoff:** None significant; naming can change.

---

## D-008 — Two AI pipelines, not autonomous agents
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Implement the brief's six "agents" as responsibilities within two pipelines that share a retrieval layer: an **offline** pipeline (ingestion, connection proposal, cached summaries — all reviewed) and an **online** pipeline (companion, connect-two, bridges, guide). No component takes external action; the guide only proposes.

**Why:** Autonomous multi-agent systems are harder to build, debug, test and trust. Plain pipelines are easier to understand while learning and safer for users.

**Tradeoff:** Less flexible for open-ended research tasks; revisit in Phase 6.

---

## D-009 — Responsive web first; mobile via Expo later
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Build a responsive Next.js web app first. Structure the repo as a monorepo with a generated TypeScript API client and shared design tokens so a future Expo (React Native) app can reuse the API, types and visual system.

**Why:** Fastest route to a usable product; mobile browsers are covered from day one; app store deployment isn't blocked later.

**Tradeoff:** No native features (offline, widgets) in v1.

---

## D-010 — PostgreSQL for the graph; no graph database
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Store the graph as `nodes` and `edges` tables in Postgres and use recursive queries for path-finding. Use pgvector in the same database for semantic search.

**Why:** At MVP scale, Postgres handles short paths easily. One database is simpler to learn, back up and reason about.

**Tradeoff:** Very large graphs or complex graph algorithms may eventually justify a dedicated engine.

---

## D-011 — No LangChain (or similar framework) initially
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Write the retrieval and generation pipelines as plain code behind a thin `llm` module.

**Why:** The pipelines are simple. Plain code is easier to read and debug, and avoids a fast-moving dependency.

**Tradeoff:** Some utilities will be written by hand. Revisit if a real need appears.

---

## D-012 — Python + FastAPI backend
**Status:** Accepted (2026-11-02, Q5) · **Date:** 2026-11-02 · **Depends on:** Q5

**Decision:** Backend in Python with FastAPI, exposing a REST API with an auto-generated OpenAPI spec.

**Why:** Python is the strongest ecosystem for ingestion, text processing and AI work, which is the heart of this product. The OpenAPI spec generates the shared TypeScript client (D-009).

**Tradeoff:** Two languages (TypeScript + Python) to learn. Alternative: all-TypeScript with Supabase alone.

---

## D-013 — Supabase for database, auth and storage
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Use Supabase (managed Postgres + Auth + pgvector + Storage).

**Why:** One managed service with a generous free tier, while remaining standard Postgres — no lock-in.

**Tradeoff:** A dependency on one provider for several services; mitigated by it being standard Postgres.

---

## D-014 — Claude API behind a replaceable interface
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Use Claude models via API — a stronger model for the companion and connection judge, a smaller model for bulk tagging — behind one internal interface. Embeddings come from a separate provider behind the same kind of interface.

**Why:** Keeps model and provider choices replaceable, per the brief's modularity requirement.

**Tradeoff:** The only meaningful running cost during development.

---

## D-015 — One region, five starting points
**Status:** Accepted (2026-11-02, Q13) · **Date:** 2026-11-02 · **Supersedes:** D-002 · **Depends on:** Q13

**Decision:** Keep "The Making of the Modern World" as the single MVP region, but present it through five starting points the user picks from at onboarding (one or more):

| Starting point | Anchor material (public domain unless noted) |
|---|---|
| **Philosophy & the Good Life** | Plato (Jowett), Epictetus, Marcus Aurelius (Long), Aristotle's _Ethics_, Mill's _Utilitarianism_ |
| **Politics & Power** | Machiavelli's _The Prince_, Hobbes's _Leviathan_, Locke's _Second Treatise_, _The Federalist Papers_, Tocqueville |
| **War & Conflict** | Thucydides (Jowett), Clausewitz's _On War_ (Graham), Lincoln's speeches, WWI and WWII through US government documents |
| **Money & Markets** | Smith, Ricardo, Marx, Keynes's _Economic Consequences of the Peace_ (1919), Federal Reserve publications |
| **Revolutions & Industry** | Declaration of Independence, French Revolution documents, Burke's _Reflections_, Engels's _Condition of the Working Class_ |

The starting points are entry doors into **one shared graph**, not separate libraries. Connections between them are the bridges, and they're dense: Thucydides' Melian dialogue links war to power politics; the Thirty Years' War and English Civil War sit behind Hobbes; Keynes's 1919 book links the Treaty of Versailles to economics.

**Why:** The founder wants several entry points that match how a student thinks about subjects ("I like war history"). Keeping them inside one region preserves the density that makes connections surprising, and every starting point naturally bridges to the others.

**Tradeoff:** Content grows to roughly 50–70 works, 200–300 concepts and 500–700 connections. Twentieth-century topics rely on government documents and link-outs, because most later books are still under copyright (in the US, works published in 1930 and earlier are public domain as of 2026).

---

## D-016 — Yes/no connection review now, automation later
**Status:** Proposed · **Date:** 2026-11-02 · **Depends on:** Q2 (resolved)

**Decision:** The internal review tool shows one AI-proposed connection at a time (the two nodes, type, explanation, evidence) with three actions: **Include**, **Reject**, **Skip**. Rejecting offers an optional one-tap reason: _keyword-only · wrong type · factually wrong · too obvious · other_.

Every decision is stored as labelled data. The path to automation:
1. Measure how often the AI judge agrees with the founder on a held-out sample.
2. When agreement is consistently high (target: ≥95%), auto-publish high-confidence connections and send the rest to review.
3. Keep a small random sample under human review permanently, to catch drift.

Auto-published connections keep an "AI-reviewed" label distinct from "Human-reviewed."

**Why:** The founder wants a fast yes/no process now and full automation later. Plain yes/no would lose the information needed to improve the AI judge; the optional reason fixes that at almost no cost. Rough workload: 1,000–1,500 candidates at 10–15 seconds each is about 3–6 hours for the initial graph.

**Tradeoff:** No inline editing in v1. A connection with a good idea but a weak explanation gets rejected and regenerated rather than fixed by hand.

---

## D-017 — Designed for college students
**Status:** Accepted (2026-11-02, Q15) · **Date:** 2026-11-02 · **Depends on:** Q1 (resolved), Q15

**Decision:** The first user is a ~20-year-old college student. This means:
- **Phone-first layouts.** Still a responsive web app (D-009), but designed for the phone screen first, and installable to the home screen as a progressive web app.
- **Tone:** direct and intelligent, never academic-stuffy or childish. Assume curiosity, not prior knowledge.
- **Short sessions by default:** 5 and 15 minutes are the defaults; 30 is available.
- **Academic integrity:** the companion explains, cites, compares and quizzes, but does not draft graded work (essays, problem-set answers). It's a reading companion, not a ghostwriter.

**Why:** Students are phone-heavy, time-poor and under pressure to use AI as a shortcut. Positioning against ghostwriting protects the product's purpose (understanding, not output) and makes it something professors could recommend rather than ban.

**Tradeoff:** Some students will want essay help and go elsewhere. A desktop-heavy reading experience gets slightly less design attention.

---

## D-018 — No ads; payment model after the beta
**Status:** Proposed · **Date:** 2026-11-02 · **Depends on:** Q4 (resolved), Q17

**Decision:** The product will never be ad-supported. A payment model will be chosen after the private beta. From day one, log AI usage (tokens and cost) per user and per feature.

**Why:** Ads pull toward engagement mechanics this product rejects. Per-user cost data is cheap to collect now and essential for pricing later, especially for a price-sensitive student audience.

**Tradeoff:** No revenue during development.

---

## D-019 — Claude builds; founder reviews
**Status:** Accepted (2026-11-02, Q14) · **Date:** 2026-11-02 · **Depends on:** Q5 (resolved), Q14

**Decision:** Claude writes the application in small, focused branches, each covering one roadmap item, with tests and a short description of what changed and why. The founder reviews before anything merges to `main`. Explanations focus on architecture and product reasoning rather than Python basics.

**Why:** The founder knows code well (especially Python) but lacks time to write the whole application. Small reviewable changes keep the founder in control of the codebase without needing to write it.

**Tradeoff:** Review becomes the pace-setter; large features must be split into several branches.

---

## D-020 — Add Institution nodes; use Person nodes as hubs
**Status:** Proposed · **Date:** 2026-11-02

**Decision:** Add `Institution` to the node types (e.g. the Federal Reserve, later the IMF or Parliament). Use `Person` nodes for figures whose works and actions span several parts of the graph (e.g. Keynes), connected to their works with `authored`. Otherwise, works stand in for their authors.

**Why:** Building the paper graph showed the Federal Reserve fits no existing node type, and Keynes's role at Bretton Woods can't be expressed through his books alone. Adding Person nodes for every author would double the node count without adding insight.

**Tradeoff:** Two ways to refer to a thinker (their works, or their Person node). The rule is to add a Person node only when the person did something no single work captures.

---

## D-021 — Exploration, not prescribed paths
**Status:** Accepted (2026-11-02, founder request) · **Date:** 2026-11-02

**Decision:** The graph offers options and leaves interpretation to the user:
- **Open questions.** Connections that are genuinely interpretive carry an `open_question`, a question with no single right answer, e.g. _"Was the Marshall Plan a lesson learned from Versailles, a Cold War strategy, or both?"_ The guide may lay out positions and evidence, but never settles an open question for the user.
- **Competing readings side by side.** Where scholars disagree about a relationship, the graph holds each reading as its own connection (e.g. Locke → Declaration and Scottish Enlightenment → Declaration) rather than picking a winner.
- **No dead ends.** Every idea should have at least two connections, so there is always more than one way onward. The validator warns about ideas with only one.
- **Threads are suggestions.** A thread is one possible route; every stop shows its other connections and the user can leave the thread at any point.

**Why:** The founder asked that the experience be exploratory rather than a given path, and that interpretation be left open where it honestly is. This also reinforces the principle that the AI is a guide, not an authority.

**Tradeoff:** More connections to curate per idea, and some users will want a firmer answer than the product gives.

---

## D-022 — Record who reviewed each connection
**Status:** Proposed · **Date:** 2026-11-02 · **Related:** D-016

**Decision:** Every verdict records `reviewed_by` and, where something changed, a `review_note`. Rejected connections stay in the data as a record; corrected versions are added as new connections that reference the old ones.

**Why:** In the first review round the founder delegated fact-checking to Claude. Those verdicts are useful, but they must not count as independent human labels when measuring the AI judge's agreement with human reviewers (D-016), or the automation threshold would be meaningless.

**Tradeoff:** Slightly more bookkeeping per verdict.

---

## D-023 — "Reading Room" visual identity
**Status:** Accepted (2026-11-02, founder review of wireframes) · **Date:** 2026-11-02

**Decision:** Warm paper ground, one ink-blue accent, ochre reserved for disagreement, Literata for sources and headings, IBM Plex Sans for the interface and the guide. Full tokens and rules are in [DESIGN.md](DESIGN.md).

**Why:** The brief asks for calm, credible and timeless, like a library or journal. Using a separate typeface for AI-written text makes the source/interpretation line visible without extra labels on every sentence. Ochre rather than red keeps disagreement from reading as an error. Both fonts are free Google Fonts with open licences.

**Tradeoff:** Two web fonts add some loading cost; serif reading text is a deliberate choice some users may want to switch off (a later text-settings option).

---

## D-024 — Monorepo layout, Python tooling and CI
**Status:** Proposed · **Date:** 2026-11-02 · **Related:** D-009, D-012

**Decision:**
- **Layout:** `apps/api` (FastAPI), `apps/web` (Next.js, PR 2b), `packages/` (generated API client and design tokens, later), plus the existing `content/`, `scripts/` and `docs/`.
- **Python tooling:** a standard `pyproject.toml` with a plain virtualenv and pip; **ruff** for linting and formatting; **pytest** for tests. No Poetry or uv requirement, though uv can use the same `pyproject.toml` later.
- **App structure:** an application factory, `create_app(settings)`, so tests inject their own configuration; settings come from `API_*` environment variables, and secrets never go in code.
- **CI:** GitHub Actions on every pull request and push to `main`. It runs API lint, format and tests; validates the paper graph; and checks that `REVIEW.md` is regenerated whenever the CSVs change.

**Why:** These are the most widely used, best-documented tools, and nothing needs installing beyond Python. CI gives every review an automatic first pass, so the founder can focus on design and logic.

**Tradeoff:** GitHub Actions on a private repo uses free-tier minutes (2,000 a month on a free account at the time of writing); this project's checks take well under a minute each.

---

## D-025 — Web app setup: Next.js 16, Tailwind tokens, self-hosted fonts
**Status:** Proposed · **Date:** 2026-11-02 · **Related:** D-009, D-023, D-024

**Decision:**
- **Next.js 16 with the App Router and TypeScript**, scaffolded with the official `create-next-app`.
- **Tailwind CSS v4**, with the Reading Room tokens declared once in `globals.css` (`@theme`) and used as classes (`bg-paper`, `text-ink`, …).
- **Fonts through `next/font`**, which self-hosts Literata and IBM Plex Sans at build time; readers' browsers make no requests to Google.
- **`apps/web` is a standalone npm package for now.** npm workspaces are added when the first shared package (generated API client or tokens) appears.
- CI runs lint, type-check (after `next typegen`) and a production build.

**Why:** These are the defaults the Next.js team supports, which keeps upgrades simple. Self-hosting fonts fits the privacy principles (PRD §13). Holding off on workspaces avoids setup no code needs yet.

**Tradeoff:** Next.js 16 changed APIs from earlier versions, so its bundled docs, not older tutorials, are the reference. The scaffolded ESLint 9 is flagged as deprecated by npm; upgrade with the next Next.js release that supports ESLint 10.

---

## D-026 — Database access and schema conventions
**Status:** Proposed · **Date:** 2026-11-02 · **Related:** D-003, D-010, D-022

**Decision:**
- **SQLAlchemy 2.0** (typed ORM models), **Alembic** for migrations (autogenerated, then read and reviewed), and the **psycopg 3** driver.
- **Ids:** graph nodes and connections keep their human-readable ids (`hobbes_leviathan`, `E16`) so citations, the CSVs and the database line up. Reader-owned rows use UUIDs.
- **Vocabularies as CHECK constraints** on text columns rather than Postgres enum types, because they're easier to extend in a migration. A test keeps them in sync with the paper-graph validator.
- **Connections:** `status` (proposed, published, rejected) is derived from the review verdict. Rejected rows stay as a record, and a partial unique index stops the same live connection from existing twice.
- **Reader state is timestamps, not a single status** (`seen_at`, `read_at`, `saved_at`, `can_explain_at`), because the states coexist and their timing matters for review prompts.
- **No email or other personal details** in our tables; sign-in identity stays with Supabase Auth (PR 2f).
- **Keyword search now, vector search later:** passages get a generated `tsvector` with a GIN index; pgvector columns come with embeddings in Phase 3, once the embedding model and its dimensions are chosen.

**Why:** These are mainstream, well-documented tools the founder already knows from Python. Constraints in the database catch bad data no matter which code path writes it.

**Tradeoff:** An ORM adds a layer over SQL; complex graph queries (paths, bridges) will use plain SQL through SQLAlchemy where that's clearer.

---

## D-027 — Text sources, citations and ingestion
**Status:** Proposed · **Date:** 2026-11-02 · **Related:** D-002, D-015, D-026

**Decision:**
- **Texts are saved in the repository** (`content/texts/`), cut to the work itself, with a manifest recording source, edition, translator, retrieval date and what was omitted. Loading never needs the network.
- **Prefer the authoritative transcription over convenience.** Project Gutenberg for literary texts; the National Archives and National Park Service for the Declaration and the Gettysburg Address, after Gutenberg's versions proved unreliable.
- **Citations use standard numbering where the edition has it** (*Meditations* 4.41, *Enchiridion* 5, Locke §27). Otherwise passages get our own book or chapter plus paragraph numbers, and each work says which it uses (`citation_scheme`), so readers are never shown a made-up citation as if it were standard.
- **Keep original spelling;** remove editors' footnotes and formatting markers, and record every such change in the work's `notes`.
- **Reloads keep passage ids,** so readers' saved passages survive re-ingestion.
- **Tests pin passage counts and check cited quotations,** making the ingested texts a regression check on the project's own citations.

**Why:** Source fidelity is a core principle (PRD principle 6). Checking the texts already caught a misquotation in the Reflect wireframe and a translator mismatch: the paper graph named Jowett's Thucydides, but the public-domain text available is Crawley's.

**Tradeoff:** About 5 MB of text in the repository. Several works cite by our own paragraph numbers until editions with standard numbering (Stephanus for Plato, chapter.section for Thucydides) are found; see Q20.

---

## D-028 — Original spelling, with an optional labelled modern-spelling view
**Status:** Accepted (2026-11-02, Q19; the method is Claude's recommendation) · **Date:** 2026-11-02 · **Related:** D-027

**Decision:**
- The reader **shows the original text by default** (e.g. *Leviathan*'s "solitary, poore, nasty, brutish, and short").
- An optional **"Modern spelling"** toggle shows the same passage with spelling and capitalization modernized ("poore" → "poor", "Warre" → "war", "shewn" → "shown").
- **Spelling only, from a reviewed word list per work,** applied word by word. No AI rewriting, and no changes to word choice, word order, punctuation or grammar. A test enforces that the modern view differs from the original only at listed words.
- The view is **labelled every time it's on**: "Modern spelling · not the original text".
- **Quotes, saved passages and citations always use the original;** the modern view is display only.

**Why:** The founder chose a labelled modern view (Q19). A word list rather than an AI rewrite means the modern view can't introduce meaning the source doesn't have, which an AI paraphrase could do silently (principle 6). It's also deterministic, cheap, reviewable in a pull request, and testable.

**Tradeoff:** The word lists take curation, starting with *Leviathan* and Locke. Archaic grammar ("hath", "doth") stays as written, since changing it would move from spelling into wording.

---

## D-029 — Sign-in with Supabase Auth, email links, reading stays open
**Status:** Proposed · **Date:** 2026-11-02 · **Related:** D-013, D-026

**Decision:**
- **Supabase Auth with emailed sign-in links** (no passwords). Supabase creates the account on first use.
- **Reading never requires an account.** Sign-in matters only for things that save: commonplace book, map state, starting points.
- **The web app** uses `@supabase/ssr`: the Next.js proxy refreshes the session cookie on each navigation, and `/auth/callback` turns the emailed link into a session.
- **The API verifies every token itself** against the project's published public keys (JWKS), checking signature, issuer, audience (`authenticated`) and expiry. It uses only the token's `sub` (user id). No Supabase secret is stored anywhere in our code.
- **Supabase holds the email; our database holds only the id** (D-026). `GET /me` creates the `users` row on first sign-in.
- **New dependencies:** `@supabase/ssr`, `@supabase/supabase-js` (web) and `pyjwt[crypto]` (API). **New service:** a free-tier Supabase project, created and owned by the founder.

**Why:** Email links suit students on phones and avoid us handling passwords. Verifying tokens in the API, instead of trusting the web app, means a forged or expired token is rejected even if the web app has a bug. Keeping reading open honours the anti-friction, anti-engagement principles: nobody hits an account wall to read Marcus Aurelius.

**Tradeoff:** Supabase's built-in email sender is heavily rate-limited and meant for development. Before the beta, sign-in emails need a proper sending service (custom SMTP), a small paid or free-tier add-on (see Q21). Emailed links must be opened on the same device and browser that requested them.

---

## D-030 — Log every AI request's tokens and cost
**Status:** Proposed · **Date:** 2026-11-02 · **Related:** D-014, D-018

**Decision:**
- **Every feature that calls a model records it** with `record_usage(...)`: feature, model, uncached input, output, 5-minute and 1-hour cache writes, cache reads, cost in USD, latency, the API request id, and the reader (if signed in).
- **Cost is computed when logged** from a price table in `api/ai/pricing.py`, taken from Anthropic's pricing page and dated. Haiku 5.5's higher rate for prompts over 100,000 tokens is applied. An unpriced model raises an error rather than logging a guessed cost.
- **Features are a fixed list** (`companion`, `connections`, `guide`, `connection_judge`, `ingest`), enforced in the database, so cost can always be read per feature.
- **Deleting a reader keeps their usage rows for totals** but removes the link to them.
- **`python -m api.ai.report --days 30`** prints cost by feature and model, total spend, and average cost per signed-in reader.
- **No Anthropic SDK dependency yet.** `TokenUsage.from_response_usage` reads the SDK's `response.usage` shape, and the SDK arrives with the first feature that calls a model (Phase 3).

**Why:** D-018 requires per-user and per-feature cost data before choosing a payment model. Recording cost at request time means a later price change doesn't rewrite history, and refusing unknown models keeps the numbers trustworthy.

**Tradeoff:** The price table must be updated by hand when prices change or a new model is used. The test suite checks the table's arithmetic, not that it's current.

---

## D-031 — The companion is measured before it's built
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-027, PRD §11

**Decision:**
- **An answer is a list of typed blocks:**
  - `quote`: verbatim source words, exactly one citation
  - `interpretation`: the guide's own words, with the passages it rests on
  - `disagreement`: where readers or scholars differ

  Source and interpretation never share a block, which is what lets the reader show them distinctly. Answers also say whether the text addresses the question at all (`answerable`).
- **A gold set of 27 questions** (`content/evals/companion_questions.json`) across all 11 works, in four kinds:
  - locate
  - explain
  - false premise (the question assumes something the text contradicts)
  - out of scope (the text doesn't address it)

  Each expected citation and required point is checked against the texts by a test.
- **Automatic, free checks** score any set of answers: cited passages exist, quotes are verbatim (ellipses allowed, modernized spelling not), an expected passage is cited, required points are covered, and out-of-scope questions are declined without quoting.
- **Thresholds fixed before any answer is scored:**
  - citation validity 100%
  - expected-passage rate ≥ 85%
  - mean coverage ≥ 80%
  - out-of-scope declined 100%
  - wrongly declined ≤ 5%
- **The same verbatim check runs inside the companion** before an answer is shown (3b), not only in the eval.

**Why:** Phase 3's exit test is accuracy, and an AI feature is only as trustworthy as the measurement behind it. Writing the gold set first keeps it independent of how the companion happens to answer.

**Tradeoff:** 27 questions is a small set: enough to catch regressions and gross failures, not to certify quality. It should grow with every bug found and every new work. Whether interpretations are actually supported by their passages needs a model-graded check (3c), which costs money per run.

**Update 2026-11-03 (founder decision after run 1):** out-of-scope questions are declined strictly: one sentence saying the text doesn't address it, with no quotes and no "closest passages". Run 1 showed the companion offering verified nearest passages instead. That's honest, but the founder chose a plain decline over showing related material. The rule was chosen after seeing results, so it's recorded here; the threshold itself didn't change.

---

## D-032 — Keyword retrieval first; vectors only if the eval needs them
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-010, D-014, D-026

**Decision:** The companion retrieves passages with Postgres keyword search (already built) plus the part the reader is on. Meaning-based vector search, and the embeddings provider it needs, is added only if the live eval (3c) shows answers missing the right passages because of retrieval.

**Why:** It avoids a second paid service and its account until there's evidence it's needed. The reader's current chapter is usually the right context, and the eval will show where it isn't.

**Tradeoff:** Questions phrased very differently from the text ("what makes people distrust each other?" where Hobbes says "diffidence") may retrieve poorly across a whole work. That's exactly what the eval's explain questions are there to expose.

**Evidence so far (2026-11-03, no AI calls needed):** retrieval finds an expected passage for 23 of 24 answerable gold questions. The miss is `thuc-01`: the Melian passage says "right" where the question says "justice", the gap vector search would close. One miss is within the 85% threshold, so vectors stay deferred.

---

## D-033 — How the companion answers
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-017, D-030, D-031, D-032

**Decision:**
- **Model: Claude Opus 5.5 at `medium` effort** (superseded by D-034: Sonnet 5.5, then D-035: Haiku 5.5), set in `API_COMPANION_MODEL` and `API_COMPANION_EFFORT` so they can be tuned against the eval without code changes.
- **Structured output** in a fixed JSON schema (answerable + quote, interpretation and disagreement blocks), so the reader always gets source and interpretation separately.
- **Passages are sent as data**, inside `<passage ref=…>` tags, with an explicit instruction that nothing in them is an instruction. This defends against prompt injection from texts.
- **Checked before shown:**
  - Quotes that aren't verbatim in a passage we sent, including modernized spellings, are removed.
  - Citations to passages we didn't send are dropped.
  - A declined answer never quotes.
  - Removals are reported in the response's `checks`.
- **Server-side refusal fallbacks are on** (`fallbacks: "default"`): if a safety classifier declines, the API retries on Anthropic's recommended model. Opus 4.8 is priced in the usage log for that case.
- **Asking needs an account**, because each question costs money. Reading stays open. Every call is logged with its cost (D-030), even when the answer fails.
- **The system prompt carries the product's rules:**
  - answer only from the passages
  - copy original spelling
  - say "the text doesn't address this" rather than reach for general knowledge
  - correct false premises
  - explain rather than write graded work (D-017)

**Why:** Each choice serves source fidelity (PRD principle 6) or keeps cost visible. The verbatim check is cheap and catches the most damaging error, a misquote, before any reader sees it.

**Tradeoff:** Roughly 3–6 cents per question at current prices (about 7,000 input tokens of passages, plus reasoning and output); a full eval run is about $1–1.50. Prompt caching and a cheaper model are levers to measure against the eval later, not to assume.

## D-034 — The companion runs on Sonnet 5.5
**Status:** Superseded by D-035 (model choice); the fallback rule stands · **Date:** 2026-11-03 · **Supersedes:** the model choice in D-033 · **Related:** D-031

**Decision:**
- The default companion model is **Claude Sonnet 5.5 at `medium` effort**; `API_COMPANION_MODEL` still overrides it.
- Requests to models with no server-side refusal fallback (Haiku 5.5) are sent without `fallbacks`; a list of fallbacks there is a 400.

**Why:** The same prompt, scored on the 27 gold questions:

| Model | All five thresholds | Coverage | Interpretation words | Quotes / answer | "Readers disagree" notes | Cost / question |
|---|---|---|---|---|---|---|
| Opus 5.5 | pass | 96% | 143 | 2.0 | 8 | 5.0¢ |
| Sonnet 5.5 | pass | 93% | 113 | 2.0 | 0 | 2.4¢ |
| Haiku 5.5 | pass | 92% | 93 | 1.1 | 0 | 0.12¢ |

Sonnet keeps Opus's quoting and accuracy at half the cost. Haiku is about 20 times cheaper again and its answers checked out as accurate, but they're thinner: about one quote per answer and shorter explanations.

**Tradeoff:**
- No model but Opus wrote disagreement notes. Those notes serve the "exploration, not prescribed paths" goal, and the automatic metrics don't measure them.
- Haiku is a strong candidate for lighter features (highlight-to-explain, levelled summaries), to measure when those are built.

## D-035 — The companion runs on Haiku 5.5
**Status:** Accepted (founder, 2026-11-03) · **Date:** 2026-11-03 · **Supersedes:** the model choice in D-034 · **Related:** D-031, D-033

**Decision:** The default companion model is **Claude Haiku 5.5 at `medium` effort**. `API_COMPANION_MODEL` still overrides it.

**Why:**
- It passes all five eval thresholds (D-034 has the comparison), at 0.12¢ a question: about 20 times cheaper than Sonnet 5.5 and 40 times cheaper than Opus 5.5.
- The founder is happy with briefer answers.

**Tradeoff:**
- About one quote per answer instead of two, shorter explanations, and no "readers disagree" notes.
- There's no server-side refusal fallback for Haiku. If a safety classifier declines a question, the reader gets the companion's error (502) rather than a retried answer. None of the 27 gold questions triggered one.
- The cheaper price holds only while the prompt is under 100,000 tokens. Above that the whole request costs 5 times more. Retrieval caps passages at 40,000 characters (roughly 10,000–13,000 tokens), well under the limit.
- Re-run the eval whenever the prompt or retrieval changes. Opus and Sonnet stay one setting away.

**Update 2026-11-03:** after the first faithfulness runs (D-036), the founder confirmed staying on Haiku even where it trails the larger models. Keeping costs low comes first for now.

## D-036 — A second model checks that explanations are supported
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-031, D-035

**Decision:**
- **The grader:** a grader model (Opus 5.5 by default, stronger than the model it grades) reads each answered question's explanation blocks against **the passages the answer cites** and lists every claim they don't support.
- **What counts as unsupported:** added facts, examples, names, dates or motives; overstatement; and contradiction. A claim that's true from general knowledge but not in the cited passages also counts, since the reader can only check what's cited.
- **Not graded:**
  - Quote blocks: the verbatim check already covers them.
  - Declined answers: the abstention check covers them.
  - Disagreement notes: they're about scholarship, not the passages.
- **Trap answers check the grader.** Every run also grades four real answers, each with one planted unsupported sentence: invented, contradicted, overstated, and true-but-outside-the-text. If the grader misses any trap, the run doesn't count.
- **Thresholds, set before any grading:**
  - At least 90% of answered questions have no unsupported claim.
  - All four traps are caught.
- **Logging:** grading calls are logged under a new `eval` usage feature (migration 0005), so their cost stays separate from readers' questions.

**Why:**
- Verbatim checks prove the quotes are real. They can't see an explanation that drifts beyond its passages, which is the subtler way to blur source and interpretation (PRD principle 6).
- A grader can be wrong too, so the traps measure it before its verdicts are trusted.

**Tradeoff:**
- About $0.50–1.25 a run on Opus, mostly reasoning output, against 3¢ to generate the answers. It's run when the prompt, model or retrieval changes, not on every question readers ask.
- Flags still need a human read. 90% rather than 100% allows for honest grader strictness, but every flagged claim is listed for review.

## D-037 — Background from outside the text gets its own labelled block
**Status:** Accepted (founder, 2026-11-03) · **Date:** 2026-11-03 · **Related:** D-031, D-033, D-036

**Decision:**
- **A fourth answer block, `background`:** a short, well-established fact from outside the passages that a new reader needs, such as who is speaking, what a name refers to ("Lacedaemon is Sparta"), what an old word meant, or the event a text responds to.
- **How it's shown:** labelled as not from the text, with no citations, like disagreement notes.
- **Interpretations stay tied to their passages.** Outside facts go in a background block, never in an interpretation.
- **The faithfulness grader skips background blocks**, as it skips disagreement notes.

**Why:**
- The first faithfulness runs flagged true, useful glosses inside interpretations. The founder's first user, a 20-year-old new to these texts, needs that help.
- Banning glosses would cost readers; mixing them into interpretations blurs what the text says with what the companion knows (PRD principle 6).
- A separate, labelled block keeps both honest.

**Tradeoff:** background blocks aren't checked against anything. That's the same risk as disagreement notes, kept small by the prompt: widely agreed facts only, never a claim about what the text means. The four in the first run were all accurate (Rusticus, Socrates, Lacedaemon, Carthage).

## D-038 — Levelled summaries are orientations, generated once and sample-reviewed
**Status:** Accepted (founder, 2026-11-03) · **Date:** 2026-11-03 · **Related:** D-007, D-015, D-016, D-035, D-037

**Decision:**
- **What a summary is:** an orientation, read before a part, written to help the reader into the text rather than past it. It says what the part is doing, what to watch for, and which line or two to slow down on, without retelling the argument or giving away its conclusions.
- **Levels:** one per reading level (beginner, intermediate, advanced), from a single call per part. The part's whole text is sent; on Haiku 5.5 (D-035) that's well under a cent a part.
- **Same shape and checks as companion answers:** quote, interpretation and labelled background blocks (D-037). Quotes are verbatim and citations point to the part's own passages; anything that fails is removed.
- **Some orientations are never shown:** those left with no interpretation, or over a word limit for their level. (A quote was required at first; the founder made it optional on 2026-11-03, because the aim is understanding, not quotation.)
- **Generated offline and committed** to `content/summaries/<work_id>.json`, then loaded into the database. Nothing is generated while a reader waits.
- **Reviewed by sample** (D-016's quick yes/no): about 10% of each work's orientations, at least three, picked the same way every time, appear on `content/summaries/REVIEW.md`.
  - A work's orientations reach readers only once every sampled one is a yes.
  - Any no holds back the whole work until it's regenerated.
- **Pilot first:** the Meditations and The Prince. Other works follow once the pilot is reviewed.
- **Short form:** under about 100 words for beginners and 180 for advanced readers, so an orientation takes well under a minute to read, in keeping with short sessions (D-017).
- **Reading endpoint:** `GET /works/{id}/parts/{key}/summary?level=` is open, like reading. Summaries are cached, so serving them costs nothing.

**Why:**
- The PRD warns against summaries that replace reading (the Blinkist problem). An orientation sends the reader into the text.
- Reusing the companion's shape means the verbatim check, the faithfulness grader (D-036) and the guide sheet (3f) all apply without new machinery.
- Sampling keeps review to about 60 yes/no decisions for the whole library instead of about 570.

**Tradeoff:**
- A sample can miss a bad orientation that the automatic checks don't catch. The faithfulness grader can be run over a work's orientations when the cost is worth it.
- Burke's *Reflections* is one 430-paragraph part, too long to orient as a single piece. It waits until it's split.
- The model-graded check hasn't been run on orientations yet.

## D-039 — The guide sheet in the reader
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-008, D-017, D-023, D-033, D-037, D-038

**Decision:**
- **Where it lives:** a **Guide** button floats at the foot of the reader and opens the guide as a sheet. On phones it's a bottom sheet; from desktop width up it's a panel down the right-hand side. It's a native `<dialog>`, so focus, Escape and screen readers work without extra code. The guide is never a page of its own (D-008).
- **Two tabs, Summary and Ask.** Connections joins them in Phase 4. No empty tab is shown before then.
- **Summary** shows the part's reviewed orientation (D-038).
  - Three level chips: "New to this", "Familiar" and "Advanced". A level with no orientation is greyed out.
  - The chosen level is remembered on the device only, not in the account. Q11 decides how levels attach to a reader.
  - It's open to everyone, signed in or not, because summaries cost nothing to serve.
- **Ask** is the cited Q&A (D-033).
  - It needs sign-in, because each question is paid for.
  - Questions and answers stay in the sheet for the visit and aren't saved.
  - If verification removed a quote, a quiet line says so.
- **How blocks look** follows the design system (D-023):
  - Quotes are in the reading typeface, marked "From the source", with their citation.
  - The guide's words are in the interface typeface, marked "Guide's interpretation", with "Rests on…" citations.
  - "Readers disagree" sits in an ochre box, and "Background · not from the text" in a neutral one (D-037).
  - Citations to passages on the page link to them and close the sheet.

**Why:** It's the wireframe's "ask the guide" sheet, built from the blocks the API already returns, so source and interpretation can't blur on screen.

**Tradeoff:**
- Answers vanish when the reader leaves the page. Saving one belongs to the commonplace book (Phase 5).
- Citations to passages outside the current page are shown but not linked, because the API doesn't yet say which part a ref belongs to.

## D-040 — Highlight-to-explain
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-031, D-033, D-035, D-036, D-037, D-039

**Decision:**
- **How it works:** selecting words within one passage shows an **Explain this** button above the Guide button. Tapping it opens the guide's Ask tab with the explanation, which sits in the same history as questions.
- **Sign-in:** it needs sign-in, because each explanation is paid for. Signed-out readers see the sign-in prompt, and no request is made.
- **Endpoint:** `POST /works/{id}/parts/{key}/explain` takes `{ref, text}`.
  - The highlight must really be in that passage, in the original or the modern-spelling view, or the request is refused (422). That keeps the endpoint from being a free-form prompt.
  - Highlights are capped at 600 characters.
- **Context:** the highlighted passage and two neighbours on each side, from the same part. There's no search, so it's cheap: a few hundred tokens of context.
- **Same rules and checks as asking:** the same block shape and verification, and the same prompt rules. Answers stay within the passages, outside facts go in background blocks, and no graded work is written. The rules are now shared text in `ask.py`, so the two can't drift apart; the companion's own prompt is byte-for-byte unchanged.
- **Measured before shipping:** `content/evals/explain_highlights.json` holds 10 gold highlights, one per work. They're scored by the same harness and the faithfulness grader.
- **Save, Note and Connect** from the wireframe's highlight menu come with the commonplace book (Phase 5) and connections (Phase 4).

**Why:** A student stuck on a phrase ("Diffidence", "four score") gets help on exactly those words without leaving the text.

**Tradeoff:**
- The first run passes every automatic threshold, but faithfulness is 80% against the 90% bar.
- One explanation misreads Locke ("partly his own").
- One names Glaucon as the speaker, a habit Haiku also shows when answering questions (D-036).

## D-041 — Simple questions get short answers
**Status:** Accepted (founder, 2026-11-03) · **Date:** 2026-11-03 · **Related:** D-031, D-033, D-037

**Decision:**
- **Fit the answer to the question.** A simple question, such as what a word means or who a name refers to ("Who are the Lacedaemonians?"), gets a sentence or two, usually a single background block. Questions about the argument keep the fuller shape.
- **The code enforces it.** The answer schema has a `simple` flag, which the model sets first. When it's true, only the answer's background block is kept, or failing that its first interpretation. Telling Haiku to "stop" in the prompt didn't work: it opened with the right sentence and then kept going, 60–150 words in two runs.
- **Names and words in the text are in scope.** A name, word or reference that appears in the passages is part of the text even when the passages don't explain it, so it's answered with a background block. Topics and facts the text never mentions are still declined strictly (D-031).
- **Highlights always get the full explanation** (`simple` is always false), since the reader wants the words explained in context.
- **Measured:** four gloss questions were added to the gold set (Lacedaemonians, diffidence, four score, Clemenceau), with a threshold set before scoring: at least 75% answered in 60 words or fewer.

**Why:** The founder pointed out that a short question often just needs clearing up, and a paragraph with quotes gets in the way. Before this, "Who are the Lacedaemonians?" could also be declined, because Thucydides never explains the name.

**Tradeoff:**
- If the model wrongly marks an argument question as simple, the reader gets a one-line answer and has to ask again. In the run that set the rule, none of the 27 other questions was shortened.
- Short answers are background blocks, which the faithfulness grader doesn't check (D-037).

## D-042 — Phase 3 closes below the faithfulness bar, by choice
**Status:** Accepted (founder, 2026-11-03) · **Date:** 2026-11-03 · **Related:** D-031, D-035, D-036, D-041

**Decision:** Phase 3 is closed and Phase 4 begins. The companion stays on Haiku 5.5, though its faithfulness is about 80–83% for questions and 80% for highlights, under the 90% bar set at the start (D-036). Every other threshold passes.

**Why:**
- The founder puts cost first for now (D-035).
- Four prompt rounds levelled off at about 80% on Haiku; the last one was reverted (D-036 results log).
- What the grader flags is mostly true but uncited context, such as naming who speaks or glossing a word. Real misreadings run at about one or two per 22 answers.
- Every quote is still verified verbatim, so the reader is never misquoted.

**Tradeoff:**
- Some explanations go beyond their citations.
- Before the private beta (Phase 7), re-grade faithfulness, and measure Sonnet 5.5 against the bar so the cost of clearing it is known. The bar itself doesn't move.

---

## D-043 — The connection judge is measured before it's built
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-004, D-016, D-021, D-022, D-031

**Decision:**
- **Phase 4 starts the way Phase 3 did:** with the eval for the AI judge, before the judge exists. `content/evals/connection_judge.json` holds 44 proposed connections in four sets:

  | Set | Count | Expected verdict |
  |---|---|---|
  | `gold` | 20 | Include: well-established connections from the paper graph (e.g. Epictetus → Marcus, Paine replying to Burke) |
  | `contested` | 5 | Include, and flag as debated: real connections scholars argue over (e.g. Locke → Declaration, Stoicism → CBT) |
  | `wrong_type` | 6 | Reject: a real pair with the direction or type changed (e.g. "Marcus influenced Epictetus", "Smith critiques the division of labour") |
  | `false_friend` | 13 | Reject: shared words but no relationship (everyday "stoic", US "liberal", Burke's Peerage, utility companies), plus the founder's two paper-graph rejections |

- **The verdict shape:** include or reject, a D-016 reject reason, a debated flag, a confidence and a rationale.
- **Thresholds, set before any verdict:**

  | Metric | Threshold |
  |---|---|
  | False friends rejected (the Phase 4 exit test) | ≥ 95% |
  | Wrong direction or type rejected | ≥ 90% |
  | Gold included | ≥ 90% |
  | Contested included | ≥ 80% |

  Reason agreement and debated-flagging are reported but not gated.
- **Phase 4 order:**
  1. the eval (4a)
  2. the judge (4b)
  3. candidate generation (4c)
  4. the review tool (4d)
  5. agreement tracking (4e)
  6. connection cards (4f)
  7. connect two ideas (4g)
  8. the local graph view (4h)

**Why:**
- The judge decides what reaches the founder's review queue, and later what's published automatically (D-016).
- A judge that waves through keyword matches would fill the graph with exactly what the PRD warns against. It has to be measured on those cases first.

**Tradeoff:**
- Most of the gold set's paper-graph connections were fact-checked by Claude, not reviewed by the founder (D-022).
- This set measures the judge against known answers. Agreement with the founder is a separate measure, which comes with the review tool (4e).

## D-044 — The connection judge
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-003, D-016, D-030, D-043

**Decision:**
- **What it sees and decides:** `api/connections/judge.py` reads one proposed connection: the source and target (label, type, summary), the connection type, the explanation and the evidence. It applies the PRD's rubric:
  1. Is the claim specific?
  2. Is it true, or a recognized but disputed reading (include it and flag it)?
  3. Is it more than a shared word?
  4. Are the type and direction right?
  5. Is it citable?

  It returns include or reject with a D-016 reason, a debated flag, a confidence and a rationale. The rationale is written first, so the verdict follows the reasoning.
- **It never sees the answer:** every type's meaning is spelled out in the prompt, and the judge sees nothing of the eval set, the expected verdict or notes.
- **Model:** Haiku 5.5 at medium effort by default (`API_JUDGE_MODEL`, `API_JUDGE_EFFORT`), for cost. Calls are logged under `connection_judge` (D-030).
- **It only filters:** the judge decides what reaches the founder's review queue. Nothing it includes is published without review until judge-founder agreement reaches the D-016 bar.

**Why:** A cheap, explainable first filter. The founder sees fewer weak candidates, and every verdict says why.

**Tradeoff:**
- The first run (below) fails the false-friend bar on the founder's two paper-graph rejections, which are judgment calls.
- The judge is also stricter than the paper graph about `contributed_to`, rejecting two gold connections as the wrong type.
- Whether that strictness helps or hurts shows up in judge-founder agreement (4e).

**First run, Haiku 5.5:** 44 verdicts for 1.6¢.

| Metric | Result | Threshold |
|---|---|---|
| False friends rejected | **85%** (11 of 11 written false friends; 0 of the founder's 2 rejections) | ≥ 95% (fail) |
| Wrong direction or type rejected | 100% | ≥ 90% |
| Gold included | 90% | ≥ 90% |
| Contested included | 100% (60% flagged as debated) | ≥ 80% |

## D-045 — Candidate connections come from the texts, with quoted evidence
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-004, D-016, D-022, D-027, D-044

**Decision:**
- **First source of candidates: the reader's own texts.** A work is read in windows of up to 40,000 characters, each within one part. For each window, the model is shown the other ideas in the graph and lists the places where the text itself engages one of them: names it, quotes it, answers it, argues against it or builds on it.
- **Every candidate cites a passage and quotes it verbatim.** A candidate is dropped before anyone sees it if:
  - the quote isn't verbatim
  - the passage isn't in the window
  - the idea isn't in the graph
- **One candidate per pair:** pairs the graph already connects, by any type and including rejected connections, are skipped. Within a work, one candidate per pair survives: the first the judge included, or else the first. The pilot re-proposed graph pairs under other types, and offered up to three types for one pair.
- **Then the judge (D-044) gives its verdict,** and candidates are saved to `content/candidates/<work_id>.json`. Loading them adds proposed, AI-provenance edges, with the judge's verdict in its own columns (migration 0007). The human verdict stays separate, so agreement can be measured (4e).
- **Only links between existing nodes for now.** Structural types (`authored`, `part_of`) come from metadata, not reading. Wikidata, OpenAlex and similarity-based candidates come later, when the graph needs more than the texts give.

**Why:**
- Candidates anchored in a quoted passage are checkable by the founder in seconds, and by readers later. That makes it the cheapest source of good connections, and the hardest to fake.

**Tradeoff:**
- Only connections the texts show explicitly are found; influence the author never mentions won't be. That's what external sources are for.
- The judge can include anachronistic framings. For example, "Hobbes critiques the separation of powers": he argues against divided sovereignty, a century before Montesquieu named the idea. Founder review is the check.

**Pilot (Leviathan and Keynes's *Economic Consequences*), 15¢:**

| | Leviathan | Keynes |
|---|---|---|
| Windows | 57 | 13 |
| Candidates after checks and pruning | 9 (6 included by the judge) | 4 (1 included) |
| Dropped as duplicates within the run | 35 | 5 |
| Dropped as a pair already in the graph | 13 | 17 |

No candidate was dropped for a non-verbatim quote or a missing passage.

## D-046 — The review tool
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-016, D-022, D-044, D-045

**Decision:**
- **Where it is:** `/review` in the web app, unlinked from the reader's screens. It shows one AI-proposed connection at a time:
  - the two nodes, with their type and summary
  - the connection type and what it claims
  - the explanation
  - the quoted evidence, with a link to read that passage in context
- **Actions:** Include, Reject or Skip, with big phone-sized buttons and keys on desktop (I, R, S). Reject offers D-016's one-tap reasons, all optional.
- **What a verdict does:**
  - Include publishes the connection.
  - Reject marks it rejected; it stays in the data as a record (D-022).
  - Skip sends it to the back of the queue.
  - Every verdict records the reviewer's name as `reviewed_by`.
- **Review is blind.** The judge's verdict and rationale are hidden until the reviewer decides, then shown in one line ("You included the last one. The judge rejected it (wrong type): …"). This keeps the founder's labels independent, so judge-founder agreement (4e) measures the judge, not the founder's deference to it.
- **Who can review:** only accounts listed in `API_REVIEWERS` (user id → name), checked by the API on every request. Anyone else gets "This page is for reviewers". The list lives in `.env`, not the database, so granting access is a deliberate config change.
- **Passage links:** candidates now record where their evidence lives (`evidence_work_id`, `evidence_ref`, migration 0008).

**Why:** D-016's fast yes/no loop, at its estimated 10–15 seconds a connection. The blind design costs nothing and protects the automation path.

**Tradeoff:**
- No inline editing (D-016): a good idea with a weak explanation is rejected and regenerated.
- Decided connections can't be re-opened from the tool yet.

## D-047 — Measuring judge-founder agreement
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-016, D-022, D-044, D-046

**Decision:**
- **What's counted:** `api/connections/agreement.py` compares the judge's verdict with the reviewer's on every AI-proposed connection a person has included or rejected. Claude's delegated verdicts don't count as human labels (D-022), and skips don't count.
- **The four outcomes:**
  - both included
  - both rejected
  - judge included, founder rejected: what automation would wrongly publish
  - judge rejected, founder included: good connections the judge would hold back
- **Automation's gate (D-016):** auto-publishing the judge's **high-confidence includes** needs both:
  - at least 100 human decisions
  - at least 95% of those high-confidence includes kept by the founder

  For AI-proposed edges, `confidence` is the judge's confidence. Neither gate is relaxed after seeing results.
- **Where it shows:** the review page shows the running agreement rate after each decision, e.g. "· the judge agreed with you on 54% of 13". `python -m api.connections.agreement` prints the breakdown.

**Why:** D-016's path to automation needs a number that's honest (review is blind, D-046) and aimed at the right risk: publishing something wrong. That's why the gate is on the precision of what would be published, not on overall agreement.

**Tradeoff:** A gate of 100 decisions means automation can't start until the founder has reviewed at least that many, which is roughly 20–30 minutes of review at D-016's pace.

## D-048 — For now, the judge decides alone
**Status:** Accepted (founder, 2026-11-03) · **Date:** 2026-11-03 · **Supersedes:** for now, the human-review step of D-016 · **Related:** D-003, D-016, D-022, D-044, D-047

**Decision:**
- **The judge's verdict is final for now.** Loading candidates publishes what the judge includes and rejects what it rejects, without waiting for a person (`API_TRUST_JUDGE`, on by default). Candidates the judge failed on still go to the review queue.
- **Labelled, never disguised.** Such connections are recorded as `reviewed_by = "judge (<model>)"`, D-016's "AI-reviewed" label. Readers will see it on connection cards (4f), distinct from "Human-reviewed", and agreement tracking never counts them as human labels (D-047).
- **The 13 pilot decisions were redone.** The founder's 13 pilot Includes were a test of the tool, so they were replaced by the judge's verdicts, each with a `review_note` saying so. That un-published, among others, "Hobbes critiques Smith's invisible hand", which is impossible: Hobbes died in 1679.
- **The review tool and agreement tracking stay**, for re-reviewing a sample later or switching human review back on (`API_TRUST_JUDGE=false`).

**Why:** The founder doesn't have review time right now and would rather the graph grow. The judge's measured quality (D-044) was:
- every hand-written false friend and wrong-type pair rejected
- 90% of gold connections kept
- misses only on the founder's own judgment calls

**Tradeoff:**
- This departs from PRD principle "nothing enters the shared graph unreviewed" and D-016's ≥95% gate. Some wrong connections will be published. The eval suggests roughly one in ten of the judge's calls would differ from a careful human's.
- The mitigations are the AI-reviewed label, every connection's quoted evidence, and a human re-review of a sample before the beta (Phase 7).

## D-049 — Connection cards in the guide sheet
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-004, D-008, D-016, D-021, D-039, D-048

**Decision:**
- **The guide sheet gains a Connections tab** next to Summary and Ask. It lists the work's published connections in both directions as cards.
- **Each card has:**
  - a sentence, "Burke critiques Machiavelli's The Prince"; the other idea links to the reader when it's a work we have
  - the other idea's summary
  - the explanation
  - the evidence, linked to its passage when it's in one of our texts
  - an ochre **Debated** note and a blue **Open question**, where the connection has them (D-021)
- **How it was checked is always shown:** **Curated**, **AI-found · reviewed by a person**, or **AI-found · AI-reviewed** (D-016, D-048). Readers can always tell the judge's calls from a person's.
- **Order:** connections evidenced in the part being read come first ("In Chapter XXVII"), then curated ones, then AI-reviewed ones. The list visibly ends: "That's every connection for Hobbes's Leviathan, for now."
- **API:** `GET /works/{id}/connections?part=` is open, like reading, and cached for minutes on the web side so newly published connections appear soon.

**Why:** This is the first place readers meet the graph, which the PRD calls the product's core. It's shown in the reader, where the connection's evidence is one tap away.

**Tradeoff:**
- Non-work ideas (concepts, events) have no page yet, so they're shown but not linked. Ideas become pages with the local graph view (4h).
- The wireframe's "another reading" side-by-side view isn't built yet.

## D-050 — Connect two ideas
**Status:** Proposed · **Date:** 2026-11-03 · **Related:** D-004, D-021, D-041, D-048, D-049

**Decision:**
- **Where it is:** `/connect`, linked from Today. A reader picks two ideas from native pickers, grouped by type; it's a plain GET form, so it works before scripts load.
- **Paths are found, not generated.** The routes come from a search of **published** connections only, walked in either direction. Paths are at most three steps, and up to three are shown: shortest first, then those resting least on AI-reviewed connections. Each step is shown as a connection card (D-049), with its review label.
- **The honest "not yet":** if there's no path within three steps, the page says so ("…aren't connected in the library yet, within three steps"). No AI call is made, so it costs nothing and can't invent a link.
- **"Explain how they connect"** (signed in, since it's a paid call) gives the guide's 40–80-word account, written only from the connections on the paths.
  - The prompt forbids added links or facts, and treats a chain through a shared idea as a relationship, not influence.
  - The model names the connections it used; any id not on a path is dropped.
  - Calls are logged under `connections`.
- **API:**
  - `GET /ideas`: ideas with at least one published connection.
  - `GET /connect?start=&end=`: open.
  - `POST /connect/explain`: needs sign-in; free when there's no path.

**Why:** This is the PRD's connect-two flow. The graph supplies the route, and the model only puts it into words, so the reader can check every step against its card.

**Tradeoff:**
- Three steps is a judgment call; longer chains get tenuous. For now the graph is small, so some pairs honestly have no route.
- The explanation isn't graded for faithfulness yet. A spot check of three live pairs found every claim on a card, and no influence overstated.

## D-051 — Idea pages with a local map
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-003, D-005, D-023, D-049, D-050

**Decision:**
- **Every idea gets a page,** at `/idea/{id}`, with:
  - its type, date and summary
  - **Read it**, when it's a work we have
  - a local map
  - its connections listed under the map as "ways onward", each a connection card (D-049)
- **The map is one step out only (D-005):** the idea at the centre, its neighbours around it.
  - Tapping a neighbour moves to that idea's page, so the map recentres.
  - Ideas the reader has explored are **solid** in the accent colour; the rest are **dashed**, the frontier (PRD: unexplored neighbours of explored ideas).
  - The map is decorative for screen readers; the list of ways onward is the accessible version (DESIGN.md).
- **Exploring is recorded privately and quietly.** For signed-in readers, opening an idea's page marks it seen, and opening a work in the reader marks it read. This goes in their personal overlay (`user_node_states`, D-003); only the first visit is kept. Signed-out readers see everything dashed, with a note that signing in tracks it.
- **Links everywhere lead to idea pages:** idea names on connection cards now link there, including concepts and events, which had no page before. The guide's Connections tab links to "See it on the map", and an idea page links to "Connect it to something else".
- **API:**
  - `GET /ideas/{id}`: open.
  - `GET` and `POST /me/explored`: signed in.
- **Fix found while building:** the global link colour was unlayered CSS, so it beat Tailwind utilities. Button-styled links (`text-surface` on accent) had invisible text. It's now in `@layer base`.

**Why:** This is the PRD's local graph view. Readers see where they've been and what's next to it, without the unreadable whole-graph tangle D-005 rules out.

**Tradeoff:**
- With a dozen or more neighbours, labels are shortened to fit a phone, so the full names are in the list below.
- There's no two-steps-out view yet (an open design question in DESIGN.md).

## D-052 — Onboarding: starting points, a level for each, and an avoid-list
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-015, D-017, D-038, D-003, Q11

**Decision:**
- **Three short screens at `/welcome`,** as the PRD lists them. Only the first needs an answer:
  1. **Where to start:** one or more of the five starting points, or "Not sure? Start with a mix" for all five.
  2. **How much you've read,** for each chosen starting point: *New to it*, *Read some* or *Know it well* (beginner, intermediate, advanced). It defaults to New to it.
  3. **Anywhere you'd rather not go:** the starting points you *didn't* pick, any of which you can tick to avoid. It's skipped when all five are chosen.
- **The avoid-list means "never lead me there," not "hide it."** Suggestions and bridges (5c, 5e) will respect it. The library and reader don't: reading is always open. Not picking a starting point is different from avoiding it. Unpicked starting points are exactly where bridges should lead (PRD §14's discovery metric), so the screen says so.
- **The level answers Q11: one per starting point.** It's the default level of the guide's summaries for works in that starting point. Changing it in the guide lasts while the page is open. Signed-out readers keep the old behaviour, remembered on the device.
- **Signed-in only, since the answers are kept in the reader's overlay (D-003).** A reader who signs in for the first time lands on `/welcome`. Until they finish, Today shows "Choose where to start", and afterwards a quiet "Starting points" link lets them change it. Signed-out readers who open `/welcome` are asked to sign in, and told reading stays open.
- **API:** `GET` and `PUT /me/onboarding`. Saving replaces every answer at once. It refuses a duplicate starting point, an empty choice, or avoiding a starting point you picked.

**Why:**
- The PRD's onboarding is three screens. Keeping two of them optional keeps a student's first visit to one tap plus "Next".
- One level per starting point matches how students describe themselves ("I've read a lot of political theory, no economics").
- Reusing the starting points as the avoid-list keeps it honest. It's a list the graph can actually act on, unlike free-text topics we have no tags for.

**Tradeoff:**
- The avoid-list is coarse: a whole starting point, not a topic like "graphic violence". Hiding single ideas can come later through the overlay's `hidden` flag.
- Signed-out readers can't onboard. Their choices would have nowhere to live, and suggestions need an account anyway.

## D-053 — Today: real doors and a "continue reading" card
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-052, D-051, PRD §8–9

**Decision:**
- **Today is still three doors plus one card, and nothing else (PRD §8).**
- **The card is "Continue reading" once you've read something.** It shows the part you opened most recently, with its work, part and starting point. Before then it's **"Start here"**: a short, self-contained first read from the starting point you picked first. Signed-out readers get the Politics one.
  - Philosophy: Epictetus, *Enchiridion* §1
  - Politics: Hobbes, *Leviathan* ch. XIII
  - War: the Gettysburg Address
  - Money: Keynes, *Economic Consequences of the Peace* ch. I
  - Revolutions: the Declaration of Independence
- **Positions are one per work, and the latest visit wins.** Opening a part in the reader records it privately in the overlay (`user_reading_positions`, migration 0009). That one request also marks the work read for the map (D-051), so the reader page makes one call, not two.
- **Doors lead only where something is built.**
  - Explore goes to Connect two ideas until Explore's suggestions arrive (5c).
  - Understand and Reflect (Phase 6) aren't links, and say "Not open yet". A door that opens onto nothing would be worse than an honest label.
- **API:** `POST /me/reading` (refuses parts that don't exist) and `GET /me/continue` (null before any reading).

**Why:** The fake "Continue reading: Hobbes ch. 13" and the made-up door hints were wireframe placeholders. A student's first test would have tripped on them.

**Tradeoff:**
- The position is the part, not the passage: you land at the top of the chapter you were in. Scroll position can come later if long parts make it matter.
- Finishing a work doesn't clear it. Continue still points at its last part until you open something else.

## D-054 — Explore: three suggestions from your frontier, each with its reason
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-005, D-048, D-051, D-052, D-053, PRD §7 and §10

**Decision:**
- **`/explore` shows at most three suggestions and then a visible end.** There's no "load more" (PRD §7). The end line says why it ended, and Connect two ideas sits under it. Today's Explore door now leads here (D-053 pointed it at Connect two ideas until now).
- **Suggestions come from the frontier.** That's ideas one published connection away from something you've explored (seen or read, D-051) that you haven't explored yet. **The connection is the "why this"**: it shows the sentence ("Hobbes's Leviathan critiques Aristotle's Politics"), its explanation and its review label (D-049).
- **Before you've explored anything,** you get the best-connected ideas in your starting points, one per starting point where possible, as ways in. Signed-out readers get these across all five.
- **Choosing three is plain rules, with no model call.** The same reading always gives the same three, and every reason is a real reviewed connection:
  1. **One bridge first, if there is one:** an idea outside your starting points, reached from inside them, labelled "Bridge into …" (PRD principle 3, and the discovery metric).
  2. **Then the best of the rest, from different explored ideas where possible,** so the three reasons differ. "Best" means:
     - the most trustworthy connection first: curated, then reviewed by a person, then AI-reviewed alone
     - then the idea most tied to what you've explored
     - then name
- **Never suggested:**
  - ideas in an avoided starting point (D-052)
  - hidden ideas
  - passages and standing questions, which aren't places to explore yet
- **Each card shows:**
  - what the idea is: its summary, which is "what you'd learn"
  - why it was picked
  - one next step. For a readable work, that's its first part with a rough reading time (230 words a minute). Otherwise it's the idea's page.
- **API:** `GET /explore` (open) and `GET /me/explore` (signed in).

**Why:**
- Rules over a reviewed graph are cheap, explainable and stable. A student can see exactly why each idea is there.
- An LLM ranking would cost money per visit, and could give reasons that aren't in the graph.

**Tradeoff:**
- **Difficulty isn't shown yet:** nodes have no difficulty data. Reading time is the only effort signal for now.
- **There's no "not for me" button yet.** Hidden ideas are respected, but there's no way to hide one from the card. Adding it means deciding whether a dismissal should be replaced, which is close to "load more".
- **With today's small graph** (about 60 connected ideas), a reader who explores widely will reach the end soon. The end line says so honestly.

## D-055 — The commonplace book: keep passages, ideas, connections and notes
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-007, D-028, D-040, D-049, D-051, PRD §8 and §13

**Decision:**
- **"Keep" is the verb, after the core loop's Read → Connect → Keep.** There are three ways in:
  - **In the reader,** selected words now offer **Keep this** beside Explain this (D-040). That opens a small sheet with the words and their citation, and an optional note.
  - **On idea pages** (D-051), a Keep button next to Read it.
  - **On every connection card** (D-049), a Keep button by the review label. That covers the guide sheet, idea pages and Connect two ideas.
- **`/commonplace` lists everything newest first, with three kinds of entry:**
  - **passage:** the kept words with their citation, linked back to the reader
  - **idea:** an idea or a connection
  - **note:** a note in your own words, written at the top of the page
- **The source's words and the reader's are kept apart (PRD principle 6).** Kept words are checked against the passage, so a quote in the book is always the source's text. If they came from the modern-spelling view (D-028), they're labelled "Modern spelling · not the original text", in the book and in the export. Notes sit under a "Your note" label in the interface font.
- **Private, exportable, deletable (PRD §13):**
  - The book needs an account and is visible only to its owner.
  - "Export as Markdown" downloads the whole book, oldest first, with citations.
  - Every entry can be deleted, and there's "Delete everything". Both take a second tap to confirm, because deleting can't be undone.
- **Keeping the same idea or connection twice keeps it once.** Passages can be kept as often as you like, since different words or notes from one passage are different entries.
- **API:** `GET`, `POST` and `DELETE /me/commonplace`, `DELETE /me/commonplace/{id}`, and `GET /me/commonplace/export`. Migration **0010** adds `highlight` and `modern_spelling` to `commonplace_entries`.

**Why:**
- The book is half of the core loop: reading and connecting go nowhere without a place to keep what mattered.
- Checking kept words against the source means the book can't quietly collect misquotations.

**Tradeoff — not in this PR:**
- **Open questions** ("question" entries, from connection cards' open questions) wait for Reflect, which resurfaces them (Phase 6).
- **"Ideas to carry"** come with sessions (5f).
- **User-drawn connections** (`user_edges`, the wireframe's **Connect** in the highlight menu) wait until there's a clear way to draw one on a phone.
- **"Revisit" prompts** are still an open design question.
- **Notes can't be edited yet,** only deleted and rewritten.

## D-056 — Threads and bridges: written routes over curated connections
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-021, D-049, D-052, D-054, PRD §6–8 and §10

**Decision:**
- **A thread is written by hand, but only its order is authored:** a title, a one-line premise, and 3–6 stops in `content/threads/threads.json`. Each step's "why it leads on" is the explanation of the published connection joining the two stops, so a thread can't claim anything the graph doesn't (PRD principle 6).
- **Steps use curated connections only,** checked by a test. AI-reviewed connections (D-048) can be followed from any stop, but threads don't rest on them.
- **A bridge is a thread whose first and last stops are in different starting points.** The first set is **13 threads**: **10 bridges, one for every pair of the five starting points** (PRD §8), plus 3 within one starting point. A test keeps every pair covered.
- **A thread is one route among many (D-021).**
  - Every stop shows its type and starting point, a **Read it** link if it's in the library, and **Other ways onward**, which goes to its idea page and map.
  - Explored stops are marked solid, as on the map (D-051).
  - The thread ends visibly.
  - Each step's connection can be kept (D-055).
- **Explore features one bridge for the reader ("A bridge for you"),** below the three suggestions (D-054). It:
  - leads from a starting point they chose into one they didn't
  - never touches an avoided starting point (D-052)
  - isn't already fully explored
  - is ranked: starts somewhere they've been first, then most left to see, then written order

  "All threads" lists everything: bridges first, then the rest, with a visible end. Like the library, the list ignores the avoid-list, since only suggestions do.
- **If a connection a thread uses is withdrawn, the thread is hidden** rather than shown with a gap.
- **API:** `GET /threads` and `GET /threads/{id}`. Explore's response gains `featured`.

**Why:**
- Writing the order and borrowing the reviewed explanations keeps threads cheap (no model call) and trustworthy.
- One bridge per pair of starting points is the PRD's floor for discovery between them.

**Tradeoff:**
- **Bridges are written, not computed.** The PRD's path-finding bridges, scored for relevance, novelty and difficulty, wait until the graph is big enough for written ones to run out. Today's 111 connections make 13 hand-picked routes better than generated ones.
- **The premises are Claude's drafts,** checked against the connections, and need the founder's read (`content/threads/README.md`).
- **"Branchable" means leaving at any stop** through the idea page. There are no forks inside a thread.

## D-057 — Reading sessions: a timer, focus mode and a closing prompt, kept on the device
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-055, D-054, D-053, DESIGN.md "Session end", PRD §6 and §8

**Decision:**
- **Sessions are optional.** "Start a reading session" on Today opens `/session`:
  - **Length:** 5, 15 or 30 minutes, or no timer.
  - **Focus mode:** on by default.
  - **Start** goes straight to the reading: where you left off, or a first read from your starting point (D-053).
- **The session lives only on the reader's device:** its start time, length and focus flag, in browser storage. Nothing about sessions is stored on our servers.
- **A quiet strip at the top of every page shows the session.**
  - It reads "15-minute session · about 9 min left", updated every 15 seconds, never ticking in seconds.
  - When time is up it turns soft blue and says so, with **Wrap up** and **Keep going**. It never interrupts, and Keep going turns the session open-ended.
  - **End** is always there.
- **Focus mode** hides the guide (the Guide and Explain this buttons). Keep this still works, because keeping is part of reading.
- **The end of a session (`/session/end`) follows the wireframe:**
  - **What you read, never how long:** the parts opened, ideas new to you, and how many things you kept. This comes from `GET /me/session?since=…`, read from the existing overlay.
  - **One idea to carry:** optional, one sentence in your own words, kept in the commonplace book as an **idea to carry**. That's an idea entry with only your words (D-055), labelled as such in the book and the export.
  - **One suggested next step:** Explore's first suggestion (D-054), with **Save for later**, which keeps it in the book. It's never opened or started for you.
  - **Finish** ends the session and returns to Today. **Keep reading anyway** goes back to the text, with no timer.
- Signed-out readers can run a session (timer and focus). The summary and keeping need an account, and the end page says so.

**Why:**
- The PRD's session is a bounded, intentional stretch that ends with reflection rather than "one more".
- Keeping it on the device means no new table and no new data about readers. The summary reuses what the overlay already records.

**Tradeoff:**
- A session doesn't follow the reader to another device, and clearing browser data ends it.
- "What you read" lists the latest part per work, not every part opened. Reading positions keep one per work (D-053).
- Sessions leave no history, so a "time spent" metric would need one. That's deliberate for now.

## D-058 — Your data: a plain-language page, a full export, and account deletion
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-003, D-018, D-026, D-029, D-055, D-057, PRD §13

**Decision:**
- **`/privacy` ("Your data") explains in plain words what we keep, what we don't, how it shapes what you see, and what goes to the AI provider.** It's linked from Today's account row, signed in or not.
  - **Kept:**
    - your sign-in email, held only by Supabase
    - your starting points, levels and avoid-list
    - ideas explored and the last chapter opened per work
    - your commonplace book
    - per request to the guide: when, which feature, tokens and cost
  - **Not kept:** your questions and highlights to the guide (used for the answer, then dropped), reading sessions (on the device only, D-057), and time in the app.
  - **Sent to Anthropic:** the question or highlighted words, plus the passages or connections they're about, with nothing that identifies the reader. The page links to Anthropic's privacy policy rather than restating it.
  - **The page must stay true.** Any PR that changes what's stored changes the page too.
- **Download all my data:** `GET /me/export` returns one JSON file of everything our database holds about the reader:
  - account id and creation date
  - starting points and avoid-list
  - idea states and reading positions
  - the commonplace book
  - their own connections
  - AI usage
- **Delete my account,** after a deliberate second step: `DELETE /me` removes the user row, and with it the whole overlay (`ON DELETE CASCADE`). AI usage rows stay for cost totals but lose the link to the reader (D-018). Then the reader is signed out.
- **Removing the sign-in email at Supabase needs its service-role key** (`API_SUPABASE_SERVICE_ROLE_KEY`, secret, optional). With it, deletion calls Supabase's admin API too. Without it, the reader is told their email "will be removed by hand".

**Why:**
- PRD §13 asks for export and delete "from day one", and a plain-language page.
- Keeping no email in our own tables (D-026) means our deletion is complete. Only Supabase's copy needs the extra step.

**Tradeoff:**
- **The service-role key is a powerful secret.** It can manage every account, so it lives only in the API's environment and is used for this one call. **Set it before the beta**, or every deletion leaves a manual task.
- The export is JSON, for completeness over readability. The commonplace book's Markdown export (D-055) is the readable one.

## D-059 — Reflect: one passage and one open question a day
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-021, D-055, D-057, DESIGN.md (Reflect), PRD §7

**Decision:**
- **`/reflect` shows one passage and one question on the dusk ground (DESIGN.md).** Today's Reflect door now opens it.
- **The pairing is written by hand, the words aren't.** `content/reflect/prompts.json` pairs a passage with a curated connection's **open question** (D-021). The excerpt is verbatim, checked by a test. The page shows "…" where it starts or ends mid-sentence.
  - The first 12 cover all five starting points: Hobbes, Locke, Plato, Thucydides (twice), Machiavelli, the Declaration, Burke, Gettysburg, Keynes, Epictetus and Marcus.
- **Fixed for the day, drawn from the reader's own reading** (PRD: "preferably drawn from the user's own reading and commonplace book"):
  - A prompt from a work they've **kept** a passage from, else one they've **read**, else any.
  - The day and the reader pick which one, so it's the same all day and different most days. It's not a feed to refresh.
  - The page says where it came from ("From something you kept").
- **Ideas to carry come back** (the PRD §7 journey's last step). On alternate days, an idea to carry at least two days old (D-057) is shown in the reader's own words, with "Does it still hold for you?" and "What would change your mind about it?".
- **Nothing is required (DESIGN.md):**
  - **Write about it** keeps your thoughts in the commonplace book. A passage prompt is kept as an **open question** entry (question, passage, your thoughts), the commonplace kind D-007 always had. A carried idea is kept as a note.
  - **Just sit with it** says "Take as long as you like. Nothing is saved."
  - Leaving is always fine.
- **API:** `GET /reflect` (open) and `GET /me/reflect`. The commonplace book accepts `question` entries.
- **Fix found while building:** React resets a form after a form action, so when keeping failed (signed out, or a network error) the reader's words vanished. That affected Reflect, Keep this, the idea to carry and the book's note box. All now keep the words until they're saved.

**Why:**
- The curated open questions are written to have no single right answer, which is exactly what Reflect needs.
- Pairing them with real passages keeps Reflect grounded in the sources at no AI cost.

**Tradeoff:**
- **Only 12 prompts for now.** Readers of an unlisted work (*Republic* books beyond I, say) fall back to any prompt. More can be added as content.
- **The day is UTC,** so the prompt changes at UTC midnight, not the reader's.
- **The prompts are Claude's choices,** awaiting the founder's read (`content/reflect/README.md`).

## D-060 — Understand: seven-part explainers with every claim labelled and cited
**Status:** Proposed · **Date:** 2026-11-04 · **Related:** D-006, D-015, PRD §7 and §12, Q9

**Decision:**
- **Four standing questions, the founder's choice (Q9):**
  - Money: why interest rates are where they are
  - War: whether rising and ruling powers are doomed to fight
  - Politics: why US laws are so hard to pass
  - Revolutions & Industry: whether AI will change work as the Industrial Revolution did

  This PR builds the format and the **first, on interest rates**. The other three follow as content PRs.
- **Each is a content file in `content/understand/`, checked in code (`api/understand.py`):**
  - the seven parts in the PRD's order
  - every claim with **one of four labels** (established fact, disputed, expert interpretation, speculation) and **at least one source** (title, publisher, date, https URL, category)
  - an experts part that shows disagreement
  - library links that point at real passages

  This is the Phase 6 exit test ("every Understand claim is labelled and cited"), enforced rather than hoped for.
- **The claims are the guide's words, and the page says so:**
  - "In short · the guide's summary" sits in a tinted box.
  - A note explains that each claim is written by the guide and checked against the sources under it.
  - The **date facts were last checked** is shown at the top.
  - Source and interpretation stay apart (PRD principle 6) through the labels and citations.
- **Sources are primary public material wherever possible (D-006).** The interest-rates explainer cites the Fed (statements, minutes, speeches), BLS, EIA, CBO, the Department of Education and Federal Reserve History. Every figure was checked against the source itself, not a search summary. Two claims were corrected that way: "a few" officials, not "several"; and Beth Hammack is a Reserve Bank president, not a governor.
- **Library links** take the reader from the explainer into texts we hold, e.g. Keynes in 1919 on inflation.
- **Labels on the page:**
  - fact: accent wash
  - disputed: ochre (debated)
  - interpretation: neutral wash
  - speculation: dashed outline
- **API:** `GET /understand` and `GET /understand/{id}`. Today's Understand door now opens it.

**Why:**
- The PRD's structure plus a label on every claim is what makes Understand trustworthy on contested, current topics.
- Enforcing it in a test stops an explainer from quietly shipping an unsourced sentence.

**Tradeoff:**
- **Explainers go stale.** `as_of` is shown, but nothing yet reminds anyone to update them. A dated "review by" field and a check are worth adding before the beta.
- **Writing one takes real research,** about 15 primary sources for interest rates, so content, not code, is Phase 6's long pole.
- **Live figures are typed in, not fetched.** That's simpler and reviewable, but they're only as current as the last check.

## D-061 — Every screen leads on: what the Phase 5 exit test found
**Status:** Proposed · **Date:** 2026-11-05 · **Related:** D-053–D-060, PRD §7 ("How they connect")

**The test:** the PRD's example journey (Understand → connection → Explore an era → bridge → reader → highlight → companion → keep → session end → Reflect) and its rule that "every screen in every door can lead into the reader, a connection, a thread, or the commonplace book".

**What it found:**
- **The literal example can't be run.** It needs content we don't have: a Volcker/1970s node, the Keynes–Hayek debate, and a Hayek text, which is still in copyright.
- **The same journey works with our content:**
  1. Interest rates explainer
  2. Keynes's *Economic Consequences* (an idea, and a passage in the reader)
  3. "The peace that failed" bridge
  4. Highlight → Explain or Keep
  5. Session end with an idea to carry
  6. Reflect bringing it back
- **Three dead ends broke the rule, now fixed:**
  - **Explainers** led only into the reader. Each now names its **ideas in the graph** ("Follow it into the library", idea chips to their pages and maps) and shows up to two **threads** through them, ranked by how many stops they share.
  - **Idea pages** never mentioned threads. They now list the threads passing through the idea.
  - **Reflect** named its connection in plain text. Both ideas are now links.
- **Explainers carry a `review_by` date,** and must have related ideas, both checked by tests. After `review_by`, the page shows an ochre notice: "Due for a fresh check since … Some figures below may be out of date." The dates:
  - interest rates: 10 December 2026, after the December Fed meeting
  - great-power war and gridlock: 15 January 2027
  - AI and work: 1 February 2027

**Why:** "Read → Connect → Keep" only holds if no screen is a dead end. Staleness is the main risk for explainers about the present, so readers are told when one is overdue.

**Tradeoff:**
- The literal PRD journey stays unrun until the library covers the 1970s and the Keynes–Hayek debate. That's a content task for the run-up to the beta.
- Nothing yet emails anyone when an explainer passes its review date. The notice on the page is the reminder.

## D-062 — Four tabs, and the Map tab
**Status:** Proposed · **Date:** 2026-11-05 · **Related:** D-005, D-008, D-051, D-053, PRD §9, DESIGN.md (Navigation)

**Decision:**
- **Four tabs: Today · Library · Map · Commonplace** (PRD §9).
  - Bottom tabs on phones, with room for the iPhone home bar.
  - A left rail from the `lg` breakpoint.
  - The guide is never a tab (D-008).
- **Each tab owns the screens reached from it,** and shows as current there:
  - **Today:** Explore, Understand, Reflect, threads, Connect two ideas and sessions
  - **Library:** the library and work pages
  - **Map:** the map and idea pages
  - **Commonplace:** the book
- **The tabs step aside inside a text** (the reader is source-first and has its own Guide button), in onboarding and sign-in, at a session's start and end, and in the review tool. Focus mode hides them too.
- **The Map tab (`/map`)** is the local map from the wireframe, one step out (D-005).
  - It's centred on the idea the reader explored most recently.
  - It says how many ideas they've explored and how many are one step away.
  - It lists both: explored as solid chips, the frontier as dashed ones.
  - Before any exploring, or signed out, it starts at *Leviathan*, as in the wireframe.
  - API: `GET /me/map` returns the centre, the explored ideas and the frontier.
- **Today loses its row of links** to the library, the commonplace book and Connect two ideas, now that the tabs and the Explore door reach them. What's left is closer to the PRD's "three doors + continue, nothing else": the doors, the continue card, "Start a reading session", and the account row. The tab pages' own "← Today" links are gone too.

**Why:** Today was collecting links as features arrived (noted in 5f). Tabs give each part of the app a permanent home without adding anything to Today.

**Tradeoff:**
- Four tabs take 64px at the foot of every phone screen. That's why the reader, where screen space matters most, has none.
- The map is still one step out. A wider view stays an open design question in DESIGN.md.

## D-063 — The whole map: every idea and connection as one network
**Status:** Proposed · **Date:** 2026-11-05 · **Supersedes:** D-005's deferral of the whole-graph view · **Related:** D-049, D-051, D-062

**Decision:**
- **The Map tab has two views:** **Around you** (the local map, D-005 and D-062, still the default) and **Whole map**, at `/map?view=whole`. The founder asked for a view showing every connection, "looking like a vast network".
- **What it shows:**
  - every idea with a published connection, and every connection (60 and 111 today)
  - bigger dots for better-connected ideas, explored ideas solid and the rest dashed
  - AI-reviewed connections as dashed lines (D-049)
- **The layout is the API's** (`GET /graph`, `connections/layout.py`), a force-directed layout written here with no graph library:
  - Connected ideas pull together and all ideas push apart.
  - Each idea is drawn gently toward its starting point's region, so the five starting points read as five neighbourhoods with bridges between them.
  - Region names sit at the map's edge, on the side their ideas lie.
  - A fixed seed and sorted input give the same layout every visit, cached until the graph changes.
  - The ideal spacing was chosen by measuring crowding on the real graph: 0.8 left 2 of 60 ideas crowded, 0.55 left 16.
- **To keep it readable, which is D-005's worry:**
  - Three zoom levels, and the view stays centred when zooming. Scroll or drag to pan.
  - Names appear as you zoom: hubs only when fully zoomed out, all of them when zoomed in. They stay the same size on screen.
  - **Tapping an idea** lights up its connections, fades everything else, names only its neighbours, and shows a card with **Open**.
  - Screen readers get "List every idea, by starting point" instead of the picture.
  - The Map tab is wider on large screens.

**Why:** At this size a network is readable when it's grouped by starting point and you can pick one idea out of it. It shows the shape of the library at a glance: where it's dense, and where the bridges run.

**Tradeoff:**
- **It won't scale untouched.** At the PRD's 200–300 concepts and 500–700 connections it will need clustering or filtering by starting point, and the layout loop is O(n²) per step: fine at 60 ideas, about 25 times slower at 300.
- Region pull trades some accuracy (an idea's place reflects its starting point as well as its connections) for legibility.
- Out-of-scope note in PRD §8 updated.

## D-064 — Reading step by step, each step with a short guide's note
**Status:** Proposed · **Date:** 2026-11-05 · **Related:** D-023, D-028, D-038, D-040, D-049, PRD principle 6

**Decision:**
- **Texts open step by step** (the founder's request). One step is a few passages, about 150–300 words:
  - short passages are grouped (Plato's single lines of dialogue, for example), and a long one stands alone
  - steps never cross a chapter or split a passage, so citations stay whole
  - **Full text** switches to the continuous reader, and **Step by step** switches back
- **Each step has a Guide's note** under the passages: one or two sentences, 35 words at most (the founder: "this small step by step analysis will be short").
  - It says what's happening in the step and why it matters.
  - It sits in a tinted box labelled "Guide's note · written by the guide (AI) from this step's passages", in the interface font, apart from the source in Literata (PRD principle 6).
- **What comes next is always the reader's choice:**
  - **Continue** goes to the next step. On a chapter's last step it becomes "Next: <chapter>".
  - **Change topic** opens a sheet: skip ahead to the next chapter, follow one of this part's connections (up to four, each with its sentence), or go to Explore.
  - **Back a step.** Nothing advances by itself.
- **Links to a passage** (`#p-13.9`, from connection cards, the commonplace book and Understand) open the step that holds it.
- The guide sheet, Explain this, Keep this, modern spelling and focus mode all work in step view as before.
- **How notes are made:** written ahead and stored in `content/steps/<work>.json`, steps and notes together.
  - Each step is **one small Haiku request**, with the step before it for continuity.
  - A request for a whole part's notes was tried first. It came back with 1 note for 37 steps, then 11 for 9 and 10 for 9, so it was dropped.
  - Notes over 60 words, or empty, are flagged and not shown.
  - Works without notes are still read step by step.
- **API:**
  - `GET /works/{id}/parts/{key}/steps/{index}`: the step's passages and note
  - `GET /works/{id}/parts/{key}/steps?ref=`: which step holds a passage
- **The same step-by-step flow in Understand and Explore** (the founder's main ask). Each has a toggle to see everything on one page, and the same **Change topic** sheet.
  - **Understand:** an explainer opens one of its seven parts at a time ("Part 2 of 7"), with the summary on the first part. "Continue: <next part>" moves on. Change topic offers the ideas behind the question, threads through them, and the other questions.
  - **Explore's Start learning** (`/learn/<idea>`): the idea first, then up to six of its connections one at a time. Each shows the connection, its evidence, "Why they connect" with its review label, and the connected idea. Continue stays on this topic. Change topic goes deeper (start learning from the connected idea), along a thread, or back to Explore.
  - **Threads open stop by stop.** "Why this follows" (the connection into the stop) comes before each stop.
- **Found while building: a citation is not a quotation.** A curated connection's `evidence` is a citation ("Leviathan ch. 17; Politics I.2"), but the connection cards had styled it like quoted text. Now only evidence from a passage we hold is shown as a quote, linked to the passage. A citation reads "Where to find it: …" in plain text (PRD principle 6).

**Why:**
- The founder wants each passage to arrive on its own, with a little explanation, and the reader to move on deliberately. Short steps suit phones and short sessions (D-017).
- Writing notes ahead keeps reading instant and the notes the same for everyone. The cost is about a cent per 100 steps with Haiku, roughly $1 for the whole library.

**Tradeoff:**
- **Notes aren't individually reviewed.** A sample should be graded with the faithfulness grader (D-036) before the whole library is generated.
- **"Continue reading" on Today returns to the start of the chapter, not the step.** Positions are kept per part (D-053).
- **Reading straight through takes more taps.** Full text is one tap away.
- **Generated for the whole library on 2026-11-05:** 3,536 steps across 11 works, 1 flagged, $0.77 in total.

## D-065 — Stories-style steps, and motion with a purpose
**Status:** Proposed · **Date:** 2026-11-06 · **Related:** D-064, D-023, DESIGN.md (Always / never)

**Decision:**
- The founder asked to make the app more appealing to use, drawing on apps with strong user bases. The first change borrows from **Instagram and Blinkist stories**, and applies to every step-by-step view (D-064): the reader, Understand, Start learning and threads.
  - **Segment bars** at the top show where you are: one bar per step, filled up to the current one. Above 16 steps it becomes a single continuous bar.
  - **Swipe left** for the next step and **swipe right** to go back. On a keyboard, the **arrow keys** do the same. Android phones give a light vibration; iPhones don't support it.
  - **A short slide in the direction travelled** (220 ms), like turning a page. Readers who ask their device for reduced motion get a plain fade.
- **Selecting text isn't a swipe,** so highlighting to Explain or Keep still works. Nothing advances by itself: the buttons and swipes do the same things, and only when the reader acts.
- **DESIGN.md's "never animation beyond a gentle fade" becomes "never decorative or attention-seeking animation".** Short transitions that show where you went are allowed.

**Why:**
- The gestures and progress bars are the most familiar way to move through short content on a phone.
- Motion that matches direction makes the step flow feel physical rather than like page loads.

**Tradeoff:**
- Swipes need a touch screen. The buttons stay for everyone else, and for anyone who doesn't know to swipe.
- A slide on every step costs a little speed. It's short, and it's skipped when the device asks for reduced motion.

## D-066 — Personal progress: your map, milestones and a reading run, never compared
**Status:** Proposed · **Date:** 2026-11-06 · **Supersedes:** "no streaks" in CLAUDE.md, PRD §5 and §7, DESIGN.md · **Related:** D-003, D-051, D-058, D-062, D-065

**The founder's call:** asked whether streaks, XP and leaderboards should stay ruled out, the founder answered: "I like those ideas on a personal level but people shouldn't be compared to others". They also asked to "gamify the learning a little bit and add incentive to learning new things and expanding your map".

**Decision:**
- **Rewards are personal only.** Nothing is ranked against anyone, shared, or shown to others. There are no push notifications and no guilt.
- **Your progress (`/progress`, under the Map tab)** shows:
  - **your map lit up:** "14 of 60 ideas", with a ring and a bar for each starting point
  - a **reading run** (streak)
  - **milestones**
- **"New on your map":** the first time you open an idea, a small note rises from the foot of the screen ("New on your map: Stoicism · 15 of 60"), then fades on its own. Tapping it opens your progress.
- **Today** gets one line: "Your map: 14 of 60 ideas · 4-day run".
- **The reading run never scolds:**
  - It counts consecutive days with any reading, exploring or keeping.
  - Until today is over, a run ending yesterday still counts, so the number never drops mid-day.
  - A missed day reads "Start a new run today". Your best run is kept.
- **Milestones** reward exploring widely. Each locked one says how to earn it, and shows how close you are:
  - **First light**
  - **Mapmaker / Cartographer / Atlas:** 10, 25 or 50 ideas
  - **All five doors**
  - **Bridge crosser:** both ends of a connection between two starting points
  - **Thread walker**
  - **Keeper:** 10 things kept
  - **Second thoughts:** a reflection
  - **A week of reading**
- **Storage:** one new table, `user_activity_days` (migration 0011), holding only the date. It's on the Your data page, in the export, and deleted with the account (D-058).
- **API:** `GET /me/progress`. `POST /me/explored` now says whether the idea was new, and the map's count.
- **Principles updated in the same change:** CLAUDE.md, PRD §5 and §7 (Reflect), and DESIGN.md's Always / never list.

**Why:** Game-like progress gives a reason to explore one more idea or cross into a new starting point, which is the PRD's discovery goal. Keeping it personal avoids the comparison and anxiety that leaderboards bring.

**Tradeoff:**
- **Days are counted by the server's calendar,** not the reader's time zone. Late-night readers far from the server may see a day split differently.
- **Streaks can still pull at people.** Watch for it in the beta, and make the run easy to hide if students find it stressful.
- **No XP points:** milestones and the map already measure what matters.

## D-067 — Covers and a library of shelves
**Status:** Proposed · **Date:** 2026-11-06 · **Related:** D-023, D-062, D-066

**Decision:**
- **Every work gets a typographic cover:**
  - book cloth in its starting point's colour: slate, oxblood, olive, ochre or indigo
  - cream lettering (author, title, date), a fine inset border, and a darker spine edge
  - no images, so there's nothing to license
  - the five cloth colours appear only on covers, so the accent stays the single interface colour, and cream on each clears 7:1 contrast
- **The library becomes shelves,** as in Apple Books and Spotify:
  - "Reading now" first, then one row per starting point, swiped sideways
  - a thin bar under each cover you've started shows how far you've got
- **Covers appear on work pages,** and **Today's continue card** shows the cover with "Part 3 of 49" and a progress bar.
- **API:** `GET /me/reading` gives each work the reader has opened, with the part reached and how many parts there are.

**Why:** Covers make the library feel like a place to browse rather than a list. Progress under a cover shows how far you've come, with no pressure.

**Tradeoff:**
- Covers are generated, not designed one by one, so they share a look. That's on purpose: it reads as a series.
- Progress is by part, not by step, so a reader deep in a long chapter sees it only when they reach the next one.

## D-068 — Night mode and reading settings
**Status:** Proposed · **Date:** 2026-11-06 · **Related:** D-023, D-028, D-057, D-065

**Decision:**
- **Three themes:** **Auto** (follows the device, the default), **Paper** and **Night**.
  - Night is the same Reading Room palette by lamplight: warm off-white ink on near-black paper, a softened blue accent, and the ochre kept for disagreement.
  - Every pairing keeps WCAG AA: ink 13.9:1, muted ink 7.6:1, accent 8.4:1.
  - Covers keep their cloth colours.
- **Reading text gets four sizes** (90%, 100%, 115%, 130%) and **two line spacings** (normal, relaxed), as in Kindle and Apple Books. They apply to source text everywhere it's read, and the panel shows a preview line from Hobbes.
- **Where to change them:** an **Aa** button in the reader (step and full views) opens a sheet, and a **Display** page (`/settings`) is linked from Today's account row, signed in or not.
- **Settings are kept on the device** (browser storage), never on our servers. A small script in `<head>` applies them before the page draws, so night readers never see a flash of white.

**Why:** Reading at night is common for students on phones. Comfortable text size and spacing matter for long primary sources, and they're expected in any reading app.

**Tradeoff:**
- Settings don't follow a reader across devices.
- Hand-picked colours (the covers' cloth, a few shadows) are tuned for both themes, but anything new must define both values.

## D-069 — Idea primers: know it, then connect it
**Status:** Proposed · **Date:** 2026-11-06 · **Related:** D-005, D-006, D-051, D-060, D-064

**Decision:**
- **Every idea page opens with what the idea is**, before its map and connections. The order is a short primer, then "In its own words, in the library" (links into texts we hold), then "How it connects".
- **A primer has up to four short parts.** "In brief", then "What happened" ("Life and work" for a person), then "Why it mattered", then "Where people disagree". The last part appears only where there's real, sourced disagreement.
- **A primer is at most 280 words.**
- **The rules are Understand's (D-060):** the guide's words, every claim labelled and cited, and every claim checked against the source's own text. Files live in `content/primers/<node id>.json`, and tests enforce the shape, the labels, the citations, the word limit and the library links.
- **Start learning walks through it** (D-064): each primer part is a step, then the connections one at a time. A map tap still lands on the overview page, which now offers **Learn it step by step**.
- **Written ahead of time, never generated when a page opens.**
- **The first 14 are written:** the 12 events, the Industrial Revolution and Keynes. Next come concepts and schools, then works whose text we don't hold.

**Why:**
- **The founder's test:** "connections don't matter if the user has no idea what they are connecting." Before this, the Civil War's page said nine words about the war and then showed its connections.
- **Most ideas can't be read in the library.** About 50 of the 60 are events, concepts, schools or works we don't hold, so the summary line was all a reader got.
- **Understand already works this way, and readers like it.**
- **Why not live AI generation:** it would be faster to fill, but it can't be checked beforehand. That would trade source accuracy for coverage, which CLAUDE.md rules out.

**Tradeoff:**
- **Writing and checking takes time.** 14 primers drew on about 40 sources. Ideas without a primer still show only their summary until one is written.
- **Fewer, verifiable sources.** Some good sources (Britannica, the 1914-1918-online encyclopedia, hansard.parliament.uk) block automated checking, so primers use sources a check can read. Examples are national archives, museums, the State Department's Office of the Historian, Federal Reserve History, university texts and the historic Hansard.
- **Primers need rechecking.** Each has a `review_by` date a year out, mainly so links that move get caught.

## D-070 — Primers for every idea, and how they're checked
**Status:** Proposed · **Date:** 2026-11-26 · **Related:** D-060, D-069 · **Answers:** Q22

**Decision:**
- **Every idea on the map now has a primer, works we hold included.**
  - All 59 ideas that aren't standing questions have one.
  - A first-time reader meets *Leviathan* or the *Republic* with a short note on who wrote it, when and why it mattered, above "Read it".
  - The text still follows, unchanged.
- **The one standing question on the map (interest rates) has no primer.** Its idea page and Start learning link to its Understand explainer instead (`explainer_id` on the idea), so nothing is written twice.
- **A test enforces coverage.** Every idea needs a primer, or for a standing question an explainer, and a new idea added without one fails CI.
- **How claims are checked:** each claim is drafted with the exact phrases its source must contain (names, dates, figures, quoted words). A script then confirms each phrase is in the downloaded source text. Anything it can't find is reworded to what the source says, or dropped. Phrases are chosen to cover every fact in the claim, not just one.
- **Sources for this batch:**
  - the Stanford and Internet Encyclopedias of Philosophy
  - Econlib's Concise Encyclopedia of Economics
  - the Federal Reserve
  - the National Archives and the Library of Congress
  - the NHS and the National Institute of Mental Health
  - the Clausewitz Homepage and the US Army War College
  - primary texts: the library's own works, *On Liberty*, and Federalist Nos. 10 and 51 from Yale's Avalon Project

**Why:**
- **The founder asked for them all.** "Finish the primers" settled Q22.
- **A reader new to a hard primary source benefits from the same orientation** as a reader new to an event.
- **The phrase check catches what a quick read misses.** On this batch it turned up four claims the sources didn't support, and about 30 details no phrase had covered. Among them:
  - Tocqueville "coining" "tyranny of the majority"
  - a Stoicism–CBT link stated as fact
  - Paine's charge given as "seditious libel"; he was prosecuted for sedition and outlawed
  - Burke "in November 1790", where the source gives only the year

**Tradeoff:**
- **The check proves the phrases are in the source, not that the sentence is a fair reading of it.** The founder's read is still the last check.
- **Sources a script can't read are left out:** Britannica, the Liberty Fund pages and some Library of Congress pages. Project Gutenberg was down for maintenance during this batch, so *On Liberty* was checked against a Gutenberg mirror's copy of the same text.

---

## Template

```markdown
## D-### — Title
**Status:** Proposed · **Date:** YYYY-MM-DD · **Depends on:** (optional)

**Decision:**

**Why:**

**Tradeoff:**
```
