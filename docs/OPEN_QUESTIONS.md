# Open Questions

Unresolved questions that affect the design. When one is answered, record the answer here, update any affected decisions in [DECISIONS.md](DECISIONS.md), and move the question to **Resolved**.

## Priority — founder decisions

These would change the design most.

### Q1 — Who is the first user?
A curious professional in their 30s who feels scattered? A university student? A retiree with time to go deep?
**Affects:** tone, default depth, onboarding, first content region.
**Answer:** _pending_

### Q2 — How much human curation is acceptable?
The plan assumes AI proposes connections and humans approve them (D-003). That takes a few hours a week, at least early on. Fully automated connections would require redesigning trust and labelling.
**Affects:** D-003, D-004, Phase 4 scope, quality.
**Answer:** _pending_

### Q3 — Is "The Making of the Modern World" the right starting region?
Or is there a region the founder cares more about — ancient philosophy, history of science, American political history?
**Affects:** D-002, content ingestion, threads.
**Answer:** _pending_

### Q4 — How will this sustain itself?
Subscription, freemium, nonprofit/grant-funded, or undecided? Subscription fits the anti-engagement philosophy; ad-supported models pull toward feeds.
**Affects:** privacy design, AI usage budget, feature gating.
**Answer:** _pending_

### Q5 — What role does the founder want in building?
Current comfort with code, and whether to write most of it or review while Claude builds.
**Affects:** D-012 (Python vs. all-TypeScript), pacing, how much explanation goes into the code.
**Answer:** _pending_

## Secondary — can wait

- **Q6 — Product name.** "Commonplace" is a candidate tied to D-007; not decided.
- **Q7 — Accounts at launch.** Require sign-in, or allow anonymous reading with sign-in to save?
- **Q8 — Reviewers.** Who reviews connections beyond the founder — domain experts, paid reviewers, invited beta users?
- **Q9 — Understand topics.** Which 3–5 standing questions? Should they all sit inside the chosen content region?
- **Q10 — Weekly email.** Include an optional weekly digest at all, or no outbound messages in v1?
- **Q11 — Level model.** One level per domain (philosophy, economics, history), or per work?
- **Q12 — Socratic pilot.** Which one or two threads should pilot Socratic mode?

## Resolved

_None yet._
