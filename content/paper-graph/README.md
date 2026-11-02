# Paper Graph (Phase 1)

A hand-built slice of the knowledge graph across all five starting points (D-015). It tests the product's core bet before any engineering: **do typed, cited connections between ideas actually feel insightful?**

**Read it here:** [REVIEW.md](REVIEW.md), grouped by starting point, with bridges first.

## Files

| File | Role |
|---|---|
| `nodes.csv` | Ideas: works, concepts, events, people, institutions |
| `edges.csv` | Connections between them, each typed, explained and cited, plus your verdict |
| `REVIEW.md` | Generated, readable review sheet. Don't edit by hand |
| [`../../scripts/paper_graph.py`](../../scripts/paper_graph.py) | Validates the CSVs and regenerates `REVIEW.md` |

```bash
python3 scripts/paper_graph.py check    # validate only
python3 scripts/paper_graph.py render   # validate and regenerate REVIEW.md
```

## How to review

For each connection, decide **Include**, **Reject** or **Skip** (D-016). If you reject one, an optional reason helps train the future AI judge: `keyword-only`, `wrong type`, `factually wrong`, `too obvious`, `other`.

Two ways to record verdicts:

1. **Tell Claude in chat**, e.g. _"Reject E13 too obvious, E45 wrong type, skip E61, include the rest."_ Claude fills in `edges.csv` and regenerates the sheet.
2. **Edit `edges.csv` directly**: fill the `verdict` and `reject_reason` columns, then run `render`.

What to ask of each connection:
- Is the relationship real, not just a shared keyword?
- Does the explanation say *why it matters*?
- Is the type right?
- Does the evidence actually support it?
- Would a curious 20-year-old want to follow it?

## Columns

**nodes.csv:** `id`, `label`, `type`, `starting_point`, `date`, `summary`, `text_source` (for works: which translation or edition, and its rights status)

**edges.csv:** `id`, `source`, `type`, `target`, `explanation`, `evidence`, `debated` (yes/no), `debate_note`, `confidence` (high/medium/low), `verdict`, `reject_reason`

## Connection types

Read every connection as **source → type → target**.

| Type | Meaning | Example |
|---|---|---|
| `influenced` | Source shaped target, with evidence of contact | Epictetus → Marcus Aurelius |
| `responds_to` | Target is the source's explicit subject | Paine's Rights of Man → Burke |
| `critiques` | Source argues against target | Smith → mercantilism |
| `extends` | Source builds on target and goes further | Ricardo → Smith |
| `shares_premise_with` | Same underlying idea, no influence claimed | Melian Dialogue ↔ Thrasymachus |
| `contrasts_with` | Instructive opposition | Locke ↔ Hobbes |
| `contributed_to` | Source helped cause or shape target | English Civil War → Leviathan |
| `applies_to` | Source's idea illuminates target | Federal Reserve → interest-rate question |
| `instance_of` | Source is an example of target | _(unused so far)_ |
| `authored` | Person wrote work | Keynes → The General Theory |
| `part_of` | Source belongs within target | Melian Dialogue → Thucydides |

## Findings so far

- **Size:** 58 nodes and 73 connections, against a target of ~40 and ~80. Every pair of starting points has at least one bridge (25 bridges in all). Philosophy ↔ Revolutions and Politics ↔ Money are the thinnest, with one each.
- **Two node types were missing.** The Federal Reserve isn't a concept, event or work, so this draft adds an `Institution` type. Keynes spans the war and economics material, so he needed a `Person` node to connect his works and his role at Bretton Woods. See D-020.
- **Debated connections are common.** 20 of 73 carry a debated flag. That's healthy, since many of the best connections are contested, and it confirms the UI needs a clear way to show disagreement.
- **`shares_premise_with` does important work.** It lets the graph link ideas honestly without claiming influence that can't be shown (e.g. the Melian Dialogue and Thrasymachus).

## Next

1. Founder verdicts on all 73 connections.
2. Show the included set to about 5 college students (the Phase 1 exit test in the roadmap).
3. Fix what they find weak, then use the result as seed data and as the first gold set for the AI judge.
