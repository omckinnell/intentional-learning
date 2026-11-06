# Design

**Status:** Phase 1 wireframes, v1 · **Last updated:** 2026-11-02

**Wireframes (clickable):** https://claude.ai/artifact/KFDnMiKHc5onZkfdz7n4D9. The canvas is private to the founder; share it from its Share menu before sending the link to anyone else.

All screens are phone-first (390 × 844) per D-017, and use real content from the paper graph.

## Visual identity: "Reading Room" (D-023)

A library, not a feed. Quiet, credible and timeless, with one calm accent and nothing competing for attention.

### Colour tokens

| Token | Hex | Use | Contrast |
|---|---|---|---|
| `paper` | `#F6F3EC` | Page ground | — |
| `surface` | `#FFFDF8` | Cards, sheets, nav | — |
| `rule` | `#DDD6C8` | Borders and dividers | — |
| `ink` | `#1E2226` | Body text | 14.4:1 on paper |
| `ink-muted` | `#585D63` | Secondary text | 6.0:1 on paper |
| `accent` | `#2C5870` | The one accent: links, selection, explored ideas | 6.9:1 on paper |
| `accent-wash` | `#E3ECF0` | Selected states, "established fact" | text `#1F4254` at 8.9:1 |
| `debated` | `#7A5212` | Disagreement only | 5.7:1 on its wash |
| `debated-wash` | `#F3E8D3` | "Disputed" and "Readers disagree" boxes | — |
| `dusk` | `#EFEBE2` | Reflect ground | muted ink 5.6:1 |

Every text pairing meets WCAG AA (4.5:1). Debated items use ochre, never red: disagreement is normal, not an error.

### Type

| Typeface | Role | Why |
|---|---|---|
| **Literata** (Google Fonts) | Primary sources, headings, quotations | Designed for long-form reading on screens |
| **IBM Plex Sans** (Google Fonts) | Interface, labels, everything the guide writes | Neutral and legible at small sizes |

**Two typefaces are how source and AI stay separate (PRD principle 6).** Source text is always in Literata with a citation. The guide's words are always in Plex Sans under a "Guide's interpretation" label. Reading body: 18px with 1.65 line height, about 60 characters a line.

### Always / never

- **Always:** a visible end to every list · the reason behind every suggestion · touch targets of 44px or more · AA contrast · disagreement shown calmly.
- **Never:** leaderboards or comparison with other people · guilt for a missed day · red notification dots · infinite scroll · autoplaying next items · like counts · urgent colours · decorative or attention-seeking animation (short transitions that show where you went are fine, D-065).

**Covers** (D-067): typographic book-cloth covers per starting point. The library is shelves (Reading now, then one row per starting point), and a thin progress bar sits under covers you've started.

**Night mode and reading settings** (D-068): Auto, Paper or Night themes, four text sizes and two spacings, from the reader's **Aa** button or the Display page. They're applied before first paint.

## Navigation

Four tabs: **Today · Library · Map · Commonplace**. The **Guide** is a button available everywhere and a sheet inside the reader, never a tab (D-008: the AI is a companion, not a destination). **Built (D-062):** bottom tabs on phones, a left rail on wide screens, hidden inside the reader, onboarding and sessions. The Map tab is the local map centred on your latest idea, with your explored ideas and the frontier listed beneath. Its **Whole map** view (D-063) shows every idea and connection as one network grouped by starting point: zoom to read names, tap an idea to light up its connections.

## Screens

| Screen | What it shows | Key decisions |
|---|---|---|
| **Today** | Three doors + one "continue reading" | Nothing else on the screen; ends with "That's everything for today" |
| **Explore** | Three suggestions + "connect two ideas" | Each suggestion names the starting points it bridges and says *why this*; the list visibly ends |
| **Reader: highlight** | Leviathan ch. 13, source-first | Source labels (primary source, author and date, rights status); highlight menu: Explain · Save · Note · Connect |
| **Reader: ask the guide** | Guide sheet answering a question | Three distinct blocks: *From the source* (quote + citation) · *Guide's interpretation* · *Readers disagree* |
| **Connection** | Thucydides → influenced → Leviathan | Type, status chips, evidence links, why it's debated, **open question** with "Think it through", and **another reading** (English Civil War) side by side (D-021) |
| **Map** | Local graph centred on Leviathan | One step out only (D-005); explored ideas solid, unexplored ones dashed; an accessible list of ways onward under the graph |
| **Understand** | "Why are interest rates where they are?" | The seven-part structure; every claim carries a label (fact, disputed, interpretation, speculation); live figures are placeholders until sourced |
| **Reflect** | One Epictetus passage + one question | Different ground colour; nothing is saved unless chosen; "Just sit with it" is a full option |
| **Commonplace book** | Passages, ideas to carry, saved open questions | Optional "Revisit" prompt asks you to *explain a connection* rather than recall a fact; export/delete link always present |
| **Onboarding** | Pick starting points (interactive) | One or more of the five (D-015); "Not sure? Start with a mix" |
| **Session end** | After a 15-minute session | Summarizes what you read, not time spent; one optional "idea to carry"; next step is *saved for later*, never started automatically; "Keep reading anyway" respects autonomy |

## Built so far (Phase 2)

The reader is live in `apps/web` (`/read/...`), following the Reader wireframe's source-first layout: serif text, citations in the margin, Hobbes's margin notes as small sub-headings, and explicit next and previous links at the end of each part. The **guide sheet** (D-039) opens from a Guide button at the foot of the reader. It's a bottom sheet on phones and a right-hand panel on desktop, with Summary (reviewed orientations at three levels), Ask (cited Q&A, signed in) and Connections (cards labelled Curated or AI-reviewed, D-049) tabs. Selecting words within a passage shows an **Explain this** button above the Guide button; the explanation opens in the Ask tab (D-040). **Step by step** (D-064) is how texts open: a few passages at a time, a tinted "Guide's note" of one or two sentences beneath, then **Continue** (or "Next: <chapter>" at a chapter's end), **Change topic** and **Back a step**. **Full text** is one tap away. Every step view has stories-style segment bars, swiping and a short directional slide (D-065). Understand explainers (one part per step), Explore's **Start learning** journeys (one connection per step) and threads (one stop per step) work the same way, with Continue, Change topic and an all-on-one-page toggle. **Keep this** sits beside Explain this: it keeps the words, with an optional note, in the commonplace book (D-055). Connect from the wireframe's highlight menu is still to come. **Idea pages** (`/idea/{id}`, D-051) show the local map: one step out, explored ideas solid and the rest dashed, with the ways onward listed underneath as connection cards. **Onboarding** (`/welcome`, D-052) is three screens: tick starting points, then a level for each (New to it · Read some · Know it well), then optionally the unpicked starting points to avoid. **Today** (D-053) has three doors and one card: "Continue reading" with the last part you opened, or "Start here" with a short first read from your starting point. Doors that aren't built yet say "Not open yet" instead of linking. **Explore** (`/explore`, D-054) shows three suggestion cards: type, starting point and a "Bridge into …" chip when it leads somewhere new; the summary; a *Why this* box with the connection, its explanation and review label; one next step. Then the end line and Connect two ideas. The **Commonplace book** (`/commonplace`, D-055) lists kept passages (Literata, cited), ideas, connections and notes, newest first, with a note box at the top. Export as Markdown and Delete everything are always at the foot. **Threads** (`/thread/{id}`, D-056) show numbered stops, solid when explored and dashed otherwise. Between stops, a "Why it leads on" line carries the connection's explanation. Every stop offers Read it and Other ways onward, and the thread ends visibly. Explore features one "A bridge for you"; `/threads` lists them all. **Understand** (`/understand`, D-060): each explainer opens with the date it was checked and "In short · the guide's summary". The seven numbered parts follow, each claim with its label chip and its sources in small type beneath, and library links into the reader. **Reflect** (`/reflect`, D-059): one excerpt in large Literata on the dusk ground, its citation, then the open question. Below are **Write about it** (kept as an open question in the commonplace book) and **Just sit with it**. On alternate days it may instead bring back an idea you carried. **Sessions** (D-057): `/session` offers 5, 15 or 30 minutes or no timer, and focus mode. A thin strip at the top shows the time left calmly and, when it's up, offers Wrap up or Keep going, never interrupting. **Session end** follows the wireframe: what you read (not time spent), one optional idea to carry, and one next step to save for later.

**Added since the wireframes:** a "Modern spelling" toggle (D-028). When it's on, an ochre label reads "Modern spelling · not the original text". Ochre is the colour already reserved for "handle with care".

## Not yet designed

Library browse · Socratic mode · desktop layout.

## Open design questions

- Does the reader's guide sheet (Summary · Ask · Connections) need a fourth view for your notes on the passage?
- Should "Revisit" prompts appear in the Commonplace book only, or occasionally on Today?
