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
**Status:** Proposed · **Date:** 2026-11-02 · **Depends on:** Q3

**Decision:** Launch with one tightly connected region — proposed as "The Making of the Modern World" (Stoics → Enlightenment → classical economics → Industrial Revolution → Marx → Great Depression → Keynes/Hayek → modern monetary policy) — at roughly 40–60 works, 150–250 concepts, 400–600 reviewed connections.

**Why:** Connections only feel surprising when the region is dense. A broad, thin library produces weak, obvious links. A narrow region is also small enough to curate properly.

**Tradeoff:** Users interested in science, art or non-Western traditions won't be served in v1.

---

## D-003 — Reviewed shared graph with a personal overlay
**Status:** Proposed · **Date:** 2026-11-02 · **Depends on:** Q2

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
**Status:** Proposed · **Date:** 2026-11-02 · **Depends on:** Q5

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

## Template

```markdown
## D-### — Title
**Status:** Proposed · **Date:** YYYY-MM-DD · **Depends on:** (optional)

**Decision:**

**Why:**

**Tradeoff:**
```
