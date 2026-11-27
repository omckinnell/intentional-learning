# Idea primers

Each file is what one idea on the map *is*, shown before what it connects to (D-069), and validated by `apps/api/src/api/primers.py`. The file is named after the idea's node id.

**Structure:** up to four short parts, in order:
1. `what`: in brief
2. `story`: what happened (for a person, life and work)
3. `mattered`: why it mattered
4. `debate`: where people disagree. Include it **only** where there's real, sourced disagreement; never invent balance.

**Rules:**
- **Length:** at most 280 words of claims in all. A primer, not a textbook.
- **Claims:** every claim follows Understand's rules (D-060). It is short, in the guide's words, and labelled `fact`, `disputed`, `interpretation` or `speculation`. It also cites at least one source with an https URL.
- **The debate part:** it must hold at least one `disputed` or `interpretation` claim.
- **Library links** (`library`) point into texts we hold, by work and passage. They're how a reader gets from the guide's words to the source's own.
- **Checking:** every claim is checked against the source's own text before it goes in, never against a search summary. The quickest way is to fetch the page and find the sentence.
- **Choosing sources:** prefer sources a reader can open. Some sites (Britannica, the 1914-1918-online encyclopedia, hansard.parliament.uk) block automated checks, so they can't be verified this way. Use another source, such as the historic Hansard at api.parliament.uk.
- **Copyright:** sources are linked, never copied. Quotes are a few words, and from public-domain texts where possible.
- **Dates:** `as_of` is when the facts were last checked, and `review_by` is when to recheck them, mainly for links that have moved.

**Checking:** each claim's key phrases (names, dates, figures, quoted words) must appear in the source's own text. For the batch of 2026-11-26 a script checked them against downloaded copies of every source (D-070); reword or drop anything a source doesn't say.

**Coverage:** every idea on the map needs a primer, except standing questions, which link to their Understand explainer. `test_primers.py` fails when one is missing.

**Status:**
- **First 14:** written by Claude on 2026-11-06: the 12 events, the Industrial Revolution and Keynes.
- **Other 45:** concepts, schools, people and works, written on 2026-11-26.
- Both batches await the founder's read.
