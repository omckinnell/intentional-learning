# Open Questions

Unresolved questions that affect the design. When one is answered, record the answer here, update any affected decisions in [DECISIONS.md](DECISIONS.md), and move the question to **Resolved**.

## Open — needs founder input

### Q20 — How much do standard citation numbers matter?
*Meditations*, the *Enchiridion* and Locke use the numbering scholars use. The *Republic* (no Stephanus numbers, e.g. 338c) and Thucydides (no 5.89-style numbers) use our own paragraph numbers, which a professor or a secondary source won't recognize. Worth finding editions with standard numbering, or adding a mapping, before the beta?
**Affects:** citations in the reader, the paper graph's evidence links, student trust.
**Answer:** _pending_

## Secondary — can wait

- **Q6 — Product name.** "Commonplace" is a candidate tied to D-007; not decided.
- **Q7 — Accounts at launch.** Require sign-in, or allow anonymous reading with sign-in to save?
- **Q8 — Reviewers beyond the founder.** Needed only if automation (D-016) stalls or volume grows.
- **Q10 — Weekly email.** Include an optional weekly digest at all, or no outbound messages in v1?
- **Q12 — Socratic pilot.** Which one or two threads should pilot Socratic mode?
- **Q16 — Course-aware onboarding.** Ask "What are you studying this semester?" to seed interests? Useful for students, but risks pulling the product toward a study aid (see D-017).
- **Q17 — Payment model shape.** Subscription, freemium, student pricing — decide after the beta, using per-user AI cost data (D-018). Note that native app stores take a 15–30% cut of in-app payments.
- **Q21 — Sign-in email for the beta.** Supabase's built-in email sender is rate-limited and meant for development. Before inviting students, pick a sending service for sign-in emails (custom SMTP, e.g. Resend or Postmark, many with free tiers) and a sender address. Affects D-029.
- **Q18 — Sixth starting point.** Add Mind & Human Nature (Hume, William James) after the MVP?

## Resolved

### Q22 — Should works we can read also get primers? · Resolved 2026-11-26
Primers (D-069) start with ideas a reader can't open in the library. A work like *Leviathan* has its text and AI step notes, but no short "who wrote it, when, and why it mattered" before the reader starts. Write primers for readable works too, or let the text speak first?
**Affects:** how a first-time reader meets a hard primary source; the writing and checking time for the next batch of primers.
**Answer:** Yes. The founder asked for every primer to be finished, so works we hold get one too (D-070).

### Q9 — Understand topics · Resolved 2026-11-04
**Answer:** Four. Interest rates (Money), great-power war and the "Thucydides Trap" (War), US legislative gridlock (Politics), and AI and work (Revolutions & Industry).
**Outcome:** D-060.

### Q11 — Level model · Resolved 2026-11-04
**Answer:** One level per starting point, chosen at onboarding (PRD §8 already said "level per starting point").
**Outcome:** D-052. It sets the default level of the guide's summaries.

### Q1 — Who is the first user? · Resolved 2026-11-02
**Answer:** A 20-year-old college student.
**Outcome:** D-017 (design for college students). PRD §4 updated.

### Q2 — How much human curation? · Resolved 2026-11-02
**Answer:** Founder helps curate now through quick yes/no inclusion decisions; move to a fully automated version over time.
**Outcome:** D-003 accepted; D-016 (yes/no review with a path to automation).

### Q3 — Starting region? · Resolved 2026-11-02
**Answer:** Keep "The Making of the Modern World," but offer a selection of 4–6 starting points such as philosophy, war and politics.
**Outcome:** D-002 superseded by D-015 (one region, five starting points). Follow-up: Q13.

### Q4 — How will this sustain itself? · Resolved 2026-11-02
**Answer:** Some form of payment model eventually.
**Outcome:** D-018 (no ads; payment model decided after beta; track AI cost from day one). Follow-up: Q17.

### Q5 — Founder's role in building? · Resolved 2026-11-02
**Answer:** Strong code knowledge, especially Python, but not the time to write the whole application. Founder reviews Claude's builds.
**Outcome:** D-012 accepted (Python + FastAPI); D-019 (Claude builds, founder reviews). Follow-up: Q14.

### Q13 — Do the five starting points work? · Resolved 2026-11-02
**Answer:** Yes — Philosophy & the Good Life · Politics & Power · War & Conflict · Money & Markets · Revolutions & Industry.
**Outcome:** D-015 accepted. The sixth candidate (Mind & Human Nature) is deferred as Q18.

### Q14 — GitHub remote for reviewing builds · Resolved 2026-11-02
**Answer:** Use a private GitHub repository.
**Outcome:** D-019 accepted; builds arrive as pull requests for founder review.

### Q15 — Academic integrity stance · Resolved 2026-11-02
**Answer:** Keep it as proposed for now: the companion explains, cites, compares and quizzes, but doesn't draft graded work.
**Outcome:** D-017 accepted. Can be revisited after the beta.

### Q19 — Original or modernized spelling? · Resolved 2026-11-02
**Answer:** Show the original, with an optional modern view that is clearly labelled.
**Outcome:** D-028. The modern view changes spelling only, from a reviewed word list rather than AI rewriting, so no wording can drift from the source.
