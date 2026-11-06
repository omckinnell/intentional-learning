# Roadmap

**Last updated:** 2026-11-05
**Current phase:** 7 — Private beta, preparing (Phase 1 student test still to run)

Claude builds in small branches; the founder reviews before merge (D-019). Estimates assume founder review time keeps pace. Each phase has an exit test; don't start the next phase until it passes.

| Phase | Est. weeks | Status |
|---|---|---|
| 0. Decisions | 1 | Done |
| 1. Design + paper graph | 2–3 | Student test pending |
| 2. Foundation | 2–3 | Done |
| 3. Reader companion | 3 | Done, faithfulness below the bar by choice (D-042) |
| 4. Connection engine v1 | 3–4 | Done, false-friend rejection below the bar by choice (D-048) |
| 5. Core loop | 3 | Done; journey works with our content, literal PRD example needs new content (D-061) |
| 6. Understand + Reflect | 2 | Done; exit test enforced by tests (D-060) |
| 7. Private beta | 3–4 | Not started |
| 8. Mobile decision | — | Not started |

Roughly 5–6 months to a polished private beta.

---

## Phase 0 — Decisions
- [x] Phase 1 strategy (product interpretation, improvements, MVP, structure, architecture)
- [x] Project folder and living docs
- [x] Founder answers priority questions Q1–Q5 ([OPEN_QUESTIONS.md](OPEN_QUESTIONS.md))
- [x] Founder confirms the five starting points (Q13)
- [x] Founder decides GitHub remote (Q14) and integrity stance (Q15)
- [ ] Move remaining `Proposed` decisions to `Accepted` or revise them (carried into Phase 1)

**Exit test:** founder agrees with MVP scope and content region.

## Phase 1 — Design + paper graph
- [ ] Sitemap and user journeys
- [x] Phone-first wireframes: Today, Explore, Understand, Reflect, Reader (highlight + guide), Connection view, Map, Commonplace, Session end, Onboarding ([DESIGN.md](DESIGN.md))
- [x] Visual identity v1: type, light colour tokens, reading widths (D-023). Dark mode still to do
- [x] Clickable prototype of Today → Reader → Connection (links between all screens)
- [x] Founder review of wireframes and D-023: approved
- [x] **Paper graph draft:** 58 nodes and 73 typed, cited connections across all five starting points, every pair bridged ([content/paper-graph](../content/paper-graph/README.md))
- [x] Fact-check round (delegated by founder): 71 included, 9 corrected, 2 rejected and replaced
- [x] Exploration pass (D-021): open questions, competing readings, dead ends removed; now 60 nodes and 87 connections
- [x] Founder verdicts on the 16 connections added in the fact-check and exploration passes (E74–E89): all included
- [x] Student test guide, cards and note sheets ([docs/research](research/student-test-guide.md))
- [ ] Show the paper graph to ~5 college students

**Exit test:** people find the hand-made connections insightful _before_ any engineering. If they don't, rethink before building.

## Phase 2 — Foundation
- [x] Private GitHub repository: github.com/omckinnell/intentional-learning (Q14)
- [x] Pull-request review flow in use for all builds (D-019)

Built as a sequence of small pull requests, each reviewable on its own:

| PR | Scope | Needs first |
|---|---|---|
| **2a** | Monorepo layout, FastAPI skeleton with health check, tests, lint, CI (D-024) | — |
| **2b** | Next.js web app with Reading Room tokens (D-023), added to CI | Node.js installed locally |
| **2c** | Database schema and migrations: works, passages, nodes, edges, users, overlay tables; paper graph imported as seed data | Local Postgres with pgvector |
| **2d** | Ingestion for the first 10 works, with stable passage IDs and source metadata | 2c |
| **2e** | Reader: API endpoints and a phone-first reading screen | 2b, 2d |
| **2f** | Sign-in with Supabase Auth | Founder creates a free Supabase project |
| **2g** | AI usage and cost logging per user and feature (D-018) | 2c |

- [x] 2a Monorepo, API skeleton, CI ([apps/api](../apps/api/README.md))
- [x] 2b Web app scaffold ([apps/web](../apps/web/README.md))
- [x] 2c Schema, migrations, paper-graph seed (D-026)
- [x] 2d Ingest the first works: 11 texts, 8,672 passages ([content/texts](../content/texts/README.md), D-027)
- [x] 2e (part 1) Reader API: works, parts, passages, modern-spelling view (D-028)
- [x] 2e (part 2) Reader screen in the web app: library, work page, reader with modern-spelling toggle
- [x] Exit test: founder read Long's _Meditations_ on their phone (2026-11-02). After one round of changes (calmer, centred mobile layout), approved
- [x] 2f Sign-in: emailed links via Supabase, tokens verified by the API, account row with no email (D-029). Confirmed end to end by the founder on 2026-11-03
- [x] 2g AI usage logging: tokens and cost per request, feature and reader, plus a report command (D-030)

**Exit test:** reading Long's _Meditations_ comfortably on phone and desktop.

## Phase 3 — Reader companion
Measure first: the evaluation harness comes before the feature it measures (D-031).

| PR | Scope | Needs first |
|---|---|---|
| **3a** | Gold questions (27, citations verified) and the automatic eval harness; the companion's answer shape | — |
| **3b** | Cited Q&A: Claude call, keyword retrieval over the work, verbatim-quote check before showing, usage logging | Anthropic API key |
| **3c** | Run the eval live; tune until thresholds pass; add a model-graded check that interpretations are supported | 3b |
| **3d** | Levelled summaries per part, generated once, cached and reviewed | 3b |
| **3e** | Highlight-to-explain | 3b |
| **3f** | The guide sheet in the reader: From the source · Guide's interpretation · Readers disagree | 3b–3e |

Vector (meaning-based) search is added only if the eval shows keyword retrieval missing passages (D-032).

- [x] 3a Evaluation harness and gold questions (D-031)
- [x] 3b Cited Q&A: `POST /works/{id}/parts/{key}/ask`, verified quotes, logged cost (D-033). Retrieval finds an expected passage for 23 of 24 gold questions
- [ ] 3c Eval passes thresholds: **run 2 (Opus 5.5) passes all five** automatic thresholds (5.0¢ a question); **Sonnet 5.5 also passes all five** at 2.4¢ a question and **Haiku 5.5 passes all five** at 0.12¢; Haiku is now the default (D-035). Neither writes "readers disagree" notes. The model-graded faithfulness check (D-036) fails so far: Haiku answers were 52% clean, then **83% after tightening the prompt** (threshold 90%; the grader caught every trap). Background from outside the text now has its own labelled block (D-037); run 3 is still 83%. Remaining flags: Haiku sometimes still puts glosses and chapter numbers inside interpretations, and it miscounts Hobbes's six reasons. A fourth prompt round didn't help and was reverted: Haiku has levelled off around 80–83%. Simple questions now get short answers (D-041). **Closed below the bar by the founder's choice (D-042):** re-grade, and measure Sonnet, before the beta
- [x] 3d Levelled summaries: orientations at three levels, sample-reviewed (D-038). Pilot for the Meditations and The Prince: 117 orientations for $0.09, all 13 samples approved by the founder (2026-11-03), with the rest of the library below. The other eight works (Burke excepted) followed: 444 more for $0.40, all 52 samples approved. **541 of 561 orientations are shown** (20 held back as too long; quotes are optional). Still to do: Burke, once his single part is split
- [x] 3e Highlight-to-explain: select words in a passage, tap Explain this (D-040). 10 gold highlights: every automatic threshold passes; faithfulness 80% (threshold 90%)
- [x] 3f Guide sheet in the reader: a Guide button opens Summary (levelled orientations) and Ask (cited Q&A) as a bottom sheet on phones and a side panel on desktop (D-039). Connections joins in Phase 4

**Exit test:** citation accuracy and answer quality meet thresholds set at the start of the phase.

## Phase 4 — Connection engine v1
Measure first, as in Phase 3: the judge's eval comes before the judge (D-043).

| PR | Scope | Needs first |
|---|---|---|
| **4a** | Gold, contested, wrong-type and false-friends sets (44 connections) and the judge's scoring | — |
| **4b** | The AI judge: rubric prompt, verdict, live eval run | 4a |
| **4c** | Candidate generation: explicit references in the texts, LLM extraction of relational claims, Wikidata "influenced by" | 4b |
| **4d** | Internal review tool: one connection at a time, Include / Reject / Skip, one-tap reasons (D-016) | 4c |
| **4e** | Judge-vs-founder agreement tracking, the basis for automation | 4d |
| **4f** | Connection cards, and the Connections tab in the guide sheet | 4d |
| **4g** | Connect two ideas: graph-grounded, with an honest "not directly connected" | 4f |
| **4h** | Local graph view with explored / frontier styling (D-005) | 4f |

- [x] 4a Gold set and false-friends set in the eval harness (D-043)
- [ ] 4b AI judge with rubric: built (D-044). Haiku run 1: all written false friends and wrong types rejected, but 85% on the false-friend bar (it missed the founder's two judgment-call rejections)
- [ ] 4c Candidate generation: from the texts, with quoted evidence, run on all 11 works (D-045): 37 candidates, 24 published by the judge as AI-reviewed (D-048), for $0.43. Still to do: Wikidata / OpenAlex / similarity when the texts run out
- [x] 4d **Internal review tool:** `/review`, blind, Include / Reject / Skip with optional reasons (D-046)
- [x] 4e Judge-vs-founder agreement tracking, the basis for automation (D-047): shown on the review page; automation was meant to wait for 100+ decisions and 95% precision, but **for now the judge decides alone, labelled AI-reviewed (D-048)**. Re-review a sample before the beta
- [x] 4f Connection cards: the guide sheet's Connections tab, with review labels and evidence links (D-049)
- [x] 4g Connect two ideas: `/connect`, paths through published connections only, an honest "not yet", and a short grounded explanation (D-050)
- [x] 4h Local graph view with explored / frontier styling: idea pages with a one-step map, explored ideas solid and the frontier dashed (D-051)

The Phase 1 student test checks that students find the hand-made connections worth following. It's best run before 4d, when the review queue starts asking for the founder's time.

**Exit test:** false-friend rejection rate and reviewer approval rate meet thresholds.

## Phase 5 — Core loop
Each PR builds on the one before: Today and Explore need the reader's starting points, and sessions end by saving to the commonplace book.

| PR | Scope | Needs first |
|---|---|---|
| **5a** | Onboarding: starting points, a level for each, avoid-list | — |
| **5b** | Today: real doors and a "continue reading" card from where you left off | 5a |
| **5c** | Explore: three suggestions from your frontier, each with "why this", and a visible end | 5a |
| **5d** | Commonplace book: save passages, ideas and connections, with notes; export | — |
| **5e** | Threads and bridges: short paths of 3–6 stops, and bridges between starting points | 5c |
| **5f** | Sessions: optional timer, focus mode, "one idea to carry", one suggested next step | 5d |

- [x] 5a Onboarding (starting points, level, avoid-list): `/welcome`, three screens, the level sets the guide's default (D-052)
- [x] 5b Today with three doors + continue: the last part you opened, or a short first read from your starting point; Understand and Reflect say "Not open yet" until Phase 6 (D-053)
- [x] 5c Explore suggestions with "why this": `/explore`, three from your frontier, a bridge first when there is one, then a visible end (D-054)
- [x] 5d Commonplace book: keep highlighted words (checked against the source), ideas, connections and notes; export as Markdown; delete one or all (D-055). Open questions wait for Reflect; ideas to carry come with sessions
- [x] 5e Threads and bridges: 13 written threads over curated connections, a bridge for every pair of starting points; `/threads`, `/thread/{id}`, and one featured bridge on Explore (D-056). Premises await the founder's read
- [x] 5f Sessions: timer (5/15/30 min or none), focus mode, "what you read", one idea to carry, one next step saved for later; kept on the device (D-057)

**Exit test:** the example journey in PRD §7 works end to end.

**Status (2026-11-05, D-061):** run. The journey works end to end with our content, after fixing three dead ends. The PRD's literal example needs a Volcker/1970s node and the Keynes–Hayek debate, a content task before the beta. Earlier note: all six PRs built (5a–5f). The journey works from Explore onwards: connection card → idea page → bridge → reader → highlight → keep → session end with an idea to carry. Its first steps (an Understand explainer) and last (Reflect resurfacing the idea) are Phase 6, so the full journey can only be tested end to end once Phase 6 lands.

## Phase 6 — Understand + Reflect
- [x] 3–5 standing questions with the 7-part structure and claim labels: all four written (interest rates, great-power war, gridlock, AI and work), every claim labelled and cited, enforced by tests (D-060)
- [x] Reflect drawing from the user's reading and commonplace book: `/reflect`, one passage with a curated open question a day, from what you kept or read, and ideas to carry brought back (D-059)
- [x] Privacy page, export and delete: `/privacy` in plain words, a full JSON export, account deletion (removing the Supabase sign-in needs its service-role key, set before the beta) (D-058)

**Exit test:** every Understand claim is labelled and cited. **Passed (2026-11-05):** enforced by `test_understand.py`; explainers also carry review-by dates and lead into the graph (D-061).

## Phase 7 — Private beta
**Before inviting students:** the four tabs are done (D-062). Still to do:
- the Supabase service-role key (D-058)
- a sign-in email sender (Q21)
- growing the library, including the 1970s and the Keynes–Hayek debate for the PRD journey (D-061)
- re-checking faithfulness and the AI-reviewed connections (D-042, D-048)
- idea primers for the rest of the map (D-069): 14 of 60 written (the events, the Industrial Revolution and Keynes); concepts and schools next, then works whose text we don't hold

- [ ] Recruit 10–20 college students
- [ ] Decide the payment model using per-user cost data (Q17, D-018)
- [ ] Instrument the success metrics (PRD §14) — no time-on-app tracking as a goal
- [ ] Feedback loop and weekly fixes

**Exit test:** evidence for or against the MVP hypothesis (PRD §8).

## Phase 8 — Mobile decision
Decide between an Expo app and an improved PWA based on beta behaviour.

---

## Later (Phase 6+ of the original brief)
Mobile app · expanded content regions and partnerships · audio · personalized curricula · whole-graph map · research agents · offline reading · additional languages · optional community features · spaced repetition · full Socratic mode.
