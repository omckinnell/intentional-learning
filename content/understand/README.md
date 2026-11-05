# Understand: standing questions

Each file is one maintained explainer (D-006, D-060), validated by `apps/api/src/api/understand.py`.

**Structure:** the PRD's seven parts, in order:
1. what
2. why
3. history
4. principles
5. experts
6. consequences
7. sources

**Every claim needs:**
- `text`, short
- a `label`: `fact` (established), `disputed`, `interpretation` (an expert's or the guide's reading) or `speculation`
- at least one `source`, with title, publisher, date, an https URL and a category (primary, secondary, research, journalism or commentary)

**Further rules:**
- The **experts** part must show disagreement or interpretation, not only facts.
- **Library links** (`library`) point into texts we hold, by work and passage.

**Sources:** mainly public US government material (Fed, BLS, EIA, CBO, Education). Journalism is linked, never reproduced (D-006). Every figure must be checked against its source before it goes in; don't rely on a search summary. `as_of` is the date the facts were last checked, and the page shows it. `review_by` is when they're due to be checked again: after it, the page warns readers. `ideas` lists graph nodes to follow it into (D-061).

**Status:**
- `interest_rates` was written by Claude on 2026-11-04 from primary sources, and awaits the founder's read.
- `great_power_war`, `gridlock` and `ai_and_work` were written by Claude on 2026-11-04 the same way, and await the founder's read.
