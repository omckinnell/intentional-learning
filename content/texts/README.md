# Texts

The primary sources readers read, cut down to the work itself and saved as plain text. Each file's provenance and parsing rules are in [`manifest.json`](manifest.json).

| Work | Edition | Source | Passages | Citation |
|---|---|---|---|---|
| Marcus Aurelius, *Meditations* | George Long | Gutenberg #6920 | 487 | Book.section (standard) |
| Epictetus, *Enchiridion* | George Long | Gutenberg #10661 | 52 | Section (standard) |
| Plato, *Republic* | Benjamin Jowett | Gutenberg #1497 | 4,308 | Book.paragraph (ours) |
| Machiavelli, *The Prince* | W. K. Marriott | Gutenberg #1232 | 205 | Chapter.paragraph (ours) |
| Hobbes, *Leviathan* | 1651 text, original spelling | Gutenberg #3207 | 1,371 | Chapter.paragraph (matches modern editions in chapter 13) |
| Locke, *Second Treatise* | — | Gutenberg #7370 | 243 | Locke's section numbers (standard) |
| Thucydides, *History* | Richard Crawley | Gutenberg #7142 | 999 | Book.paragraph (ours) |
| Keynes, *Economic Consequences of the Peace* | 1919 | Gutenberg #15776 | 544 | Chapter.paragraph (ours) |
| Burke, *Reflections on the Revolution in France* | Works vol. 3 (Nimmo, 1887) | Gutenberg #15679 | 429 | Paragraph (ours) |
| *Declaration of Independence* | Engrossed parchment | National Archives transcription | 33 | Paragraph |
| *Gettysburg Address* | Bliss copy (1864) | National Park Service transcription | 1 | — |

"Standard" means the numbering scholars use, so our citations match theirs. "Ours" means the edition has no standard numbering (for example, no Stephanus numbers in this *Republic*), so paragraph numbers are assigned in reading order and documented per work. Each work's `citation_scheme` explains which, and is stored in the database for the reader to show.

## Rules

- **Public domain only** (D-002, PRD §12). Gutenberg texts are saved without Project Gutenberg's header, footer or name, as its licence requires for redistribution; a test checks this.
- **Fidelity over polish.** Original spelling is kept (*Leviathan*'s "poore", "Warre"). Footnote markers and editors' footnotes are removed; italics markers (`_word_`) are dropped. Anything else omitted or adjusted is recorded in that work's `notes`.
- **Authoritative transcriptions for founding documents.** Gutenberg's Declaration (#1) and Gettysburg Address (#4) were rejected in favour of National Archives and National Park Service texts. Those two are saved by hand (`"kind": "manual"`).

## Commands (from `apps/api`)

```bash
.venv/bin/python -m api.ingest fetch [WORK_ID ...]   # re-download Gutenberg texts and re-cut them
.venv/bin/python -m api.ingest check [WORK_ID ...]   # parse and print a summary
.venv/bin/python -m api.ingest load  [WORK_ID ...]   # write passages to the database
```

Loading needs the paper graph seeded first (`python -m api.seed.paper_graph`), because each text attaches to its work's node. Reloading keeps passage ids stable, so readers' saved passages keep their links.

`apps/api/tests/test_texts.py` pins each work's passage count and checks that quotations cited in the project's docs and paper graph are where we say they are (e.g. *Leviathan* 13.9, *Meditations* 4.41, Locke §27).
