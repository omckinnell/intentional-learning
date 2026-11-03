# Paper Graph (Phase 1)

A hand-built slice of the knowledge graph across all five starting points (D-015). It tests the product's core bet before any engineering: **do typed, cited connections between ideas actually feel insightful?**

**Read it here:** [REVIEW.md](REVIEW.md), grouped by starting point, with bridges first and rejected connections at the end.

## Files

| File | Role |
|---|---|
| `nodes.csv` | Ideas: works, concepts, events, people, institutions |
| `edges.csv` | Connections between them, each typed, explained and cited, plus review verdicts |
| `REVIEW.md` | Generated, readable review sheet. Don't edit by hand |
| [`../../scripts/paper_graph.py`](../../scripts/paper_graph.py) | Validates the CSVs and regenerates `REVIEW.md` |

```bash
python3 scripts/paper_graph.py check    # validate only
python3 scripts/paper_graph.py render   # validate and regenerate REVIEW.md
```

## Principles

- **Accuracy first.** A connection whose claim the evidence doesn't support is rejected, even if it's appealing. Corrections are recorded, not silently made (D-022).
- **Exploration, not paths (D-021).** Interpretive connections carry an open question with no single right answer. Where scholars disagree, each reading is its own connection. Every idea should have at least two ways onward.

## How to review

For each connection, decide **Include**, **Reject** or **Skip** (D-016). If you reject one, an optional reason helps train the future AI judge: `keyword-only`, `wrong type`, `factually wrong`, `too obvious`, `other`.

Two ways to record verdicts:

1. **Tell Claude in chat**, e.g. _"Reject E13 too obvious, E45 wrong type, skip E61, include the rest."_ Claude fills in `edges.csv` and regenerates the sheet.
2. **Edit `edges.csv` directly**: fill `verdict`, `reject_reason` and `reviewed_by`, then run `render`.

What to ask of each connection:
- Is the relationship real, not just a shared keyword?
- Does the evidence actually support the claim?
- Does the explanation say *why it matters*?
- Is the type right?
- Would a curious 20-year-old want to follow it?

## Columns

**nodes.csv:** `id`, `label`, `type`, `starting_point`, `date`, `summary`, `text_source` (for works: which translation or edition, and its rights status)

**edges.csv:** `id`, `source`, `type`, `target`, `explanation`, `evidence`, `debated` (yes/no), `debate_note`, `confidence` (high/medium/low), `open_question`, `verdict`, `reject_reason`, `reviewed_by`, `review_note`

## Connection types

Read every connection as **source → type → target**.

| Type | Meaning | Example |
|---|---|---|
| `influenced` | Source shaped target, with evidence of contact | Epictetus → Marcus Aurelius |
| `responds_to` | Target is the source's explicit subject | Paine's Rights of Man → Burke |
| `critiques` | Source argues against target | Smith → mercantilism |
| `extends` | Source builds on target and goes further | Ricardo → Smith |
| `shares_premise_with` | Same underlying idea, no influence claimed | Melian Dialogue ↔ Thrasymachus |
| `contrasts_with` | Instructive opposition or comparison | Locke ↔ Hobbes |
| `contributed_to` | Source helped cause or shape target | English Civil War → Leviathan |
| `applies_to` | Source's idea illuminates target | Federal Reserve → interest-rate question |
| `instance_of` | Source is an example of target | _(unused so far)_ |
| `authored` | Person wrote work | Keynes → The General Theory |
| `part_of` | Source belongs within target | Melian Dialogue → Thucydides |

## Review history

### Round 1 — fact-check (2026-11-02, delegated by founder)
The founder approved the draft and asked Claude to reject anything questionably true. Every connection was checked against its sources; the shakiest claims were verified against secondary literature.

- **Rejected and replaced (2):**
  - E13: no evidence that Machiavelli targets Plato specifically, so it's replaced by E74, a contrast.
  - E68: the cited evidence didn't support the claim, so it's replaced by E75, reworded and flagged as debated.
- **Corrected (9):**
  - E28: John Adams used *tyranny of the majority* in 1788, so Tocqueville popularized the phrase rather than coining it. E27 is reworded to match.
  - E35: Napoleon's armies came from the 1798 Jourdan Law, which grew out of the levée.
  - E41: added the Confederate embargo and the overproduction debate.
  - E45: the "lesson of Versailles" is now presented as an interpretation.
  - E16: removed an unverified claim.
  - E56: added the Torrens priority dispute.
  - E61 and E62: evidence references fixed.
- **Verified as written:** Beck's 1979 statement tracing cognitive therapy to the Stoics; Wollstonecraft's reply as the first answer to Burke; Marx's chapter 4 footnote on Aristotle's *Politics*.

These verdicts are marked `claude (fact-check, delegated by founder)` and don't count as independent human labels for measuring the AI judge (D-022).

### Round 2 — exploration pass (2026-11-02)
- 31 open questions on interpretive connections.
- Competing readings: E76 (Wills's Scottish Enlightenment reading of the Declaration) sits beside E31 (Locke).
- 16 new connections (E74–E89) and 2 new nodes (Scottish Enlightenment; Wollstonecraft's *Rights of Woman*), mostly to remove dead ends.

### Round 3 — founder review of new connections (2026-11-02)
- Founder included all 16 (E74–E89). Marked `reviewed_by: founder`.
- Result: **87 included, 2 rejected, 0 pending.**

## Findings so far

- **Size:** 60 nodes, 87 active connections, 31 bridges between starting points; every pair is bridged.
- **One dead end remains:** the Marcomannic Wars connect only to the *Meditations*. They'll get more connections when Roman material is added, rather than being given a weak one now.
- **Two node types were missing** (`Institution`, `Person`), proposed in D-020.
- **Debated connections are common** (about a quarter), so the UI needs a clear, calm way to show disagreement.
- **`shares_premise_with` does important work:** it links ideas honestly without claiming influence that can't be shown.

## Next

1. Show the included set to about 5 college students (the Phase 1 exit test).
2. Fix what they find weak, then use the result as seed data and as the first gold set for the AI judge.
