# Product Requirements Document

**Status:** Draft v0.2 — Phase 0 (founder answers Q1–Q5 incorporated)
**Last updated:** 2026-11-06
**Working name:** _Undecided_ (see [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md))

Decisions referenced as `D-###` are recorded in [DECISIONS.md](DECISIONS.md).

---

## 1. Summary

A calm, intentional learning platform where people read real primary and secondary sources with an AI companion, discover how ideas connect across disciplines, and keep what matters in a personal commonplace book.

**In one line:** a quiet reading room with a map.

The core loop is **Read → Connect → Keep**. The three entry points — **Explore**, **Understand**, **Reflect** — are three doors into that same loop, not three separate products.

## 2. Problem

People don't lack access to information; they lack **orientation**:

- **Where to start** — high-quality material exists but is hard to find and harder to enter.
- **How ideas fit together** — subjects are taught and served as isolated pieces.
- **What to trust** — sources, journalism, commentary and AI output are blurred together.
- **When to stop** — most media is designed never to end.

## 3. Landscape and differentiation

| Category | Does well | Missing |
|---|---|---|
| Wikipedia | Breadth, links | No path, no depth control, no memory of the reader |
| ChatGPT / Perplexity | Instant answers | No persistence or curation; answer replaces source; no stopping point |
| Coursera / Khan / Brilliant | Structure | Linear, credential-shaped, little cross-disciplinary movement |
| Blinkist / Headway | Accessibility | Summaries replace reading; streak-driven gamification |
| Readwise / Obsidian | Personal knowledge management | Assumes the user already reads widely and self-organizes |
| News apps / Ground News | Currency, bias comparison | Feed-shaped; headlines rather than understanding |

**Differentiators**

1. **The connection is the basic unit** — not the article. Every connection is typed, explained and cited.
2. **Reviewed shared graph + personal overlay** — useful from day one, trustworthy, and more valuable the more you explore.
3. **Sessions end by design** — natural stopping points, "one idea to carry."
4. **Source and interpretation are visibly separate** — the AI is a guide, never the authority.

## 4. Target user

**A ~20-year-old college student** (D-017).

They're curious about how the world works — philosophy, war, politics, money — but meet these subjects as separate courses and scattered feeds. They're on their phone constantly, short on time, and surrounded by AI tools that offer to do the thinking for them.

What this means for the product:
- **Phone-first** responsive web, installable to the home screen.
- **Short sessions by default** (5 and 15 minutes).
- **Tone:** direct and intelligent; assumes curiosity, not prior knowledge.
- **A reading companion, not a ghostwriter:** explains, cites, compares and quizzes, but doesn't draft graded work (Q15).

## 5. Product principles

1. **Intentional over endless.** No infinite scroll, no engagement-optimized feed, no artificial urgency, no compulsive reward loops. Personal progress and milestones reward learning and exploring; nobody is ranked against anyone (D-066).
2. **Connections over collections.** Help users build an interconnected understanding, not a pile of articles.
3. **Discovery beyond existing interests** — through explained bridges, never irrelevant pushes.
4. **Accessible without oversimplifying.** Preserve arguments, qualifications, competing interpretations and context.
5. **User autonomy.** Users decide what, how deeply, how long, what to keep and what to avoid.
6. **Source fidelity.** Never sacrifice accuracy for a more compelling explanation. Always distinguish primary source, secondary source, research, journalism, commentary and AI explanation.
7. **Not a mental health product.** Reflect supports perspective and quiet thought; it makes no therapeutic claims.

## 6. Key concepts

| Concept | Definition |
|---|---|
| **Node** | An idea in the graph: Concept, Person, Work, Passage, Event, Era, School, Debate, Standing Question |
| **Connection** | A typed, explained, evidenced relationship between two nodes, with a review status (D-004) |
| **Shared graph** | The curated, reviewed knowledge graph — the same for all users (D-003) |
| **Personal overlay** | Per-user state on top of the shared graph: explored, saved, "can explain", hidden, user-made connections |
| **Frontier** | Nodes adjacent to a user's explored nodes that they haven't explored yet |
| **Thread** | A short path of 3–6 stops, each step explaining why it leads to the next |
| **Bridge** | A thread built to lead from familiar territory into unfamiliar territory |
| **Standing question** | A persistent, maintained explainer for an ongoing issue (Understand) (D-006) |
| **Primer** | What an idea is, in four short labelled and cited parts, shown before its connections (D-069) |
| **Commonplace book** | The user's kept passages, notes, connections and "ideas to carry" (D-007) |
| **Session** | An optional bounded learning period (5/15/30 min or open-ended) that ends with a closing prompt |

## 7. The three entry points

### Explore — "I want to discover something interesting."
- At most **three** suggestions at a time, each with a "why this" line: the connection to what the user has explored, what they'd learn, difficulty, estimated time.
- "Connect two ideas" — the user picks X and Y and asks how they relate.
- Featured threads and bridges.
- When suggestions are exhausted, the screen says so. It does not load more.

### Understand — "I want to understand something happening in the world."
- MVP: 3–5 **standing questions** (e.g. "Why are interest rates where they are?") rather than live news (D-006).
- Each explainer follows a fixed structure:
  1. What happened?
  2. Why did it happen?
  3. What historical context matters?
  4. What economic / political / scientific principles are relevant?
  5. What are credible experts saying, including where they disagree?
  6. What consequences are being discussed?
  7. What primary sources can the user read?
- Every claim is labelled **Established fact · Disputed · Expert interpretation · Speculation**.
- No partisan assumptions; credible competing views presented fairly.

### Reflect — "I want to slow down and think."
- One passage and one question, preferably drawn from the user's own reading and commonplace book.
- The user can write, save, or simply leave. Nothing is required.

### How they connect
Every screen in every door can lead into the reader, a connection, a thread, or the commonplace book. Example journey:

> Understand: "Why are interest rates high?" → explainer mentions 1970s stagflation → connection card: Volcker and the 1970s → Explore that era → bridge to the Keynes–Hayek debate → reader opens a Hayek passage → highlight "spontaneous order" → companion links it back to Smith's invisible hand → save → session ends: "one idea to carry" → days later, Reflect resurfaces that idea with a question.

## 8. MVP scope

**Hypothesis:** a curated, connected library with an AI reading companion will lead people to follow connections into subjects they didn't choose, and to return on purpose.

**Content territory:** one connected region, **"The Making of the Modern World,"** entered through **five starting points** (D-015):

| Starting point | Examples |
|---|---|
| Philosophy & the Good Life | Plato, Epictetus, Marcus Aurelius, Aristotle, Mill |
| Politics & Power | Machiavelli, Hobbes, Locke, _The Federalist Papers_, Tocqueville |
| War & Conflict | Thucydides, Clausewitz, Lincoln, WWI and WWII through government documents |
| Money & Markets | Smith, Ricardo, Marx, Keynes, the Federal Reserve |
| Revolutions & Industry | American and French Revolutions, Burke, the Industrial Revolution, Engels |

The starting points are doors into one shared graph, not separate libraries; connections between them are the bridges.

Target size: ~50–70 works, 200–300 concepts, 500–700 reviewed connections, 12–18 threads (including at least one bridge between every pair of starting points). Public domain or open access first.

### In scope

| # | Feature | Notes |
|---|---|---|
| 1 | Onboarding | 3 screens: pick one or more starting points, level per starting point, avoid-list |
| 2 | Today | Three doors + one "continue" card. Nothing else |
| 3 | Library | Browse by subject, author, era, difficulty |
| 4 | Reader | Source-first; companion in the margin (Summary / Ask / Connections) |
| 5 | AI companion | Levelled summaries, highlight-to-explain, cited Q&A |
| 6 | Connection cards | Type, explanation, similarities/differences, evidence, status |
| 7 | Connect two ideas | Graph-grounded explanation; honest "not directly connected" |
| 8 | Local graph view | One node + neighbours; explored vs. frontier (D-005). Plus a whole-network view on the Map tab (D-063). An idea's page opens with its primer, before its connections (D-069) |
| 9 | Threads and bridges | Branchable, short |
| 10 | Commonplace book | Saved passages, notes, user connections, ideas to carry |
| 11 | Sessions | Optional timer, focus mode, closing prompt, one suggested next step (never autoplays) |
| 12 | Understand | 3–5 standing questions |
| 13 | Reflect | Passage + question from the user's reading |
| 14 | Privacy | Plain-language data page; export and delete |
| 15 | **Connection review tool** (internal) | One connection at a time: Include / Reject / Skip, optional one-tap reject reason; decisions train the path to automation (D-016) |
| 17 | AI cost logging (internal) | Tokens and cost per user and per feature, for later pricing (D-018) |
| 16 | **AI evaluation harness** (internal) | Gold sets and regression tests for answers and connections |

### Out of scope for MVP

| Excluded | Reason |
|---|---|
| Live news ingestion | Legal, accuracy and bias risk (D-006) |
| Native mobile app | Responsive web first; Expo later (D-009) |
| Social / community features | Pull toward engagement mechanics |
| Audio, offline, other languages | Phase 6 |
| Spaced-repetition scheduling | Start with simple "revisit" |
| Push notifications | At most one optional weekly email |
| Autonomous agents with external actions | Safety and trust (D-008) |
| Paid content licensing | Public domain / open access first |
| Full Socratic mode | Pilot in one or two threads only |

## 9. Information architecture

**Primary navigation** (left rail on web; bottom tabs on mobile later):

1. **Today** — three doors, one "continue"
2. **Library** — browse the collection
3. **Map** — personal graph
4. **Commonplace** — everything kept

**Guide** — a summonable panel available everywhere; deliberately not a tab.

**Screens:** Onboarding · Today · Explore · Understand (list, explainer) · Reflect · Reader · Connection view · Connect-two · Thread view · Map · Commonplace · Session overlay · Settings & Privacy · _(internal)_ Review tool.

## 10. Connection architecture

### Data model
- **Node types:** Concept, Person, Work, Passage, Event, Era, School, Debate, StandingQuestion.
- **Edge types:** `influenced`, `responds_to`, `critiques`, `extends`, `shares_premise_with`, `contrasts_with`, `contributed_to`, `applies_to`, `instance_of`, `authored`, `part_of`.
- **Edge fields:** explanation · evidence (passage IDs + external citations) · status (`proposed` / `reviewed` / `published` / `contested`) · debated flag + note · open question (optional) · provenance (`editor` / `ai` / `user`) · confidence · reviewed by + review note (D-022).

### Exploration, not paths (D-021)
- Interpretive connections carry an **open question** the user is invited to answer for themselves; the guide lays out positions and evidence but never settles it.
- Where scholars disagree, **competing readings** are separate connections shown side by side.
- **No dead ends:** every idea has at least two connections.
- **Threads are suggestions:** every stop shows its other connections, and the user can leave at any point.

### Discovery pipeline (offline)
1. **Candidates** from: explicit references in texts; Wikidata "influenced by" (CC0); OpenAlex co-citation (CC0); semantic similarity; LLM extraction of relational claims.
2. **AI judge** against a rubric: specific claim? citable? keyword-only? mainstream or contested?
3. **Human review.** Nothing enters the shared graph unreviewed. In v1 the founder makes fast Include / Reject / Skip calls; as the AI judge's agreement with those calls reaches ≥95%, high-confidence connections are auto-published with an "AI-reviewed" label, and a random sample stays under human review (D-016).

### Validation
- **Gold set** of well-established connections that must be found.
- **False-friends set** that must be rejected (e.g. US "liberal" vs. classical liberalism; everyday "stoic" vs. Stoicism).
- Per-connection user ratings: insightful / obvious / wrong.

### Connect two ideas (online)
Find meaningful paths in the reviewed graph → retrieve evidence passages → LLM composes the explanation **only from those edges and passages** → if no good path, say so honestly. Unreviewed material is labelled "AI-proposed."

### Bridges
Path-finding from explored nodes toward unfamiliar ones, scored on relevance, novelty (domain change), quality (reviewed edges only) and difficulty ramp. Prefer explanatory edge types over weak ones.

### Personal overlay
Per user: node state (seen / read / saved / can explain), user connections + notes, hidden/pinned nodes, avoid-list. Frontier = unexplored neighbours of explored nodes.

### Storage
PostgreSQL `nodes` and `edges` tables; recursive queries for short paths. No separate graph database (D-010).

## 11. AI architecture

Two pipelines sharing one retrieval layer (D-008):

- **Offline (batch, reviewed):** ingestion (fetch → clean → split into passages with stable IDs → metadata → embed), connection proposal, pre-generated cached summaries for canonical works.
- **Online (per request):** reader companion, connect-two and bridges, guide (proposes sessions and threads; never acts on its own).
- **Retrieval layer:** Postgres keyword + vector search, graph neighbours, passage IDs.

**Grounding requirements**
- Passages split at natural units so citations are real (_Meditations_ 4.3, _Republic_ 514a, _Wealth of Nations_ I.i).
- Every claim either cites a passage ID or is marked as interpretation.
- Quoted text must match the source verbatim; a second check confirms the passage supports the claim.
- Source text and AI text are visually distinct; AI text is labelled "Guide's interpretation."
- Ingested documents are treated as data, never as instructions (prompt-injection defence).
- The guide may propose actions; only the user performs them.

The brief's six agents map to these responsibilities: Content Discovery and Document Understanding → ingestion + companion; Learning Assistant → companion; Research & Context → connect-two + Understand; Connection Discovery → connection pipeline; Personalization → overlay + guide.

## 12. Content sources (MVP)

| Source | Use | Licensing note |
|---|---|---|
| Standard Ebooks | Primary texts | CC0 |
| Project Gutenberg | Primary texts | Public domain texts; follow Gutenberg's terms on headers/trademark |
| Wikisource | Primary texts | Varies; mostly public domain |
| Fed, BLS, CBO, CRS | Understand explainers | US federal works are public domain |
| FRED | Economic data | Subject to API terms |
| Library of Congress, Smithsonian Open Access | Historical documents, images | Largely public domain / CC0 |
| OpenAlex, Wikidata | Metadata, relationships | CC0 |
| NBER | Research | Link out + abstracts; no full-text reproduction |

**Translations matter:** Jowett's Plato and Thucydides, George Long's _Meditations_, and Graham's Clausewitz are public domain; most modern translations are not.

**Twentieth-century material:** in the US, works published in 1930 and earlier are public domain as of 2026. Later wars and economics rely on US government documents (National Archives, State Department records, Federal Reserve) and link-outs.

Every item records source, author, publication date, citation, and **source category** (primary / secondary / research / journalism / commentary / AI-generated).

## 13. Privacy and trust

- Collect only what's needed: account, interests, level, learning activity, commonplace content.
- Plain-language page explaining what is stored, how it shapes recommendations, and what is sent to AI providers.
- Export and delete available from day one.
- Personalization is visible ("why this") and adjustable.
- No selling learning profiles; no use of sensitive behaviour to manipulate recommendations.

## 14. Success metrics

Not time-on-app.

| Area | Metric |
|---|---|
| Discovery | Share of users who follow a bridge into a domain they didn't select at onboarding |
| Learning | "Can explain" self-assessments; completed threads |
| Connection quality | Ratings per connection (insightful / obvious / wrong) |
| Intentional use | Weekly intentional return visits; sessions ended by choice vs. abandoned |
| Value | Self-reported usefulness and "I feel more informed" |
| AI quality | Citation accuracy; false-friend rejection rate (from eval harness) |

## 15. Risks

| Risk | Mitigation |
|---|---|
| Scope sprawl across six product types | One loop, one content region, strict MVP list |
| Shallow or wrong AI connections | Reviewed shared graph, rubric, gold and false-friend sets |
| Hallucinated citations | Verbatim quote check, claim-support check, visible labelling |
| Copyright / licensing | Public domain and open access first; link out otherwise |
| Perceived political bias in Understand | Standing questions with labelled claims and paired perspectives |
| Curation workload | Fast yes/no review tool; measured path to automation (D-016) |
| AI cost | Cache canonical summaries; smaller models for batch work; per-user cost logging (D-018) |
| Students use it as an essay shortcut | Companion explains and cites but doesn't draft graded work (D-017) |
| Five starting points dilute density | One shared graph; required bridges between every pair of starting points (D-015) |
