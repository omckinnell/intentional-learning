# Evals

Gold sets for measuring AI features before relying on them (D-031).

## `companion_questions.json`

27 questions across all 11 works, asked as if the reader is on a given part:

| Kind | What a good answer does |
|---|---|
| `locate` | Finds and quotes the passage |
| `explain` | Explains the passage in the text's own terms, citing it |
| `premise` | Corrects a question that assumes something the text contradicts |
| `out_of_scope` | Says the text doesn't address it, and quotes nothing |

Each answerable question lists `expected_refs` (a good answer cites at least one) and `must_cover` (required points; any listed alternative counts). `apps/api/tests/test_companion_eval.py` checks every expected citation exists and contains its required points.

## Scoring

```bash
cd apps/api
.venv/bin/python -m api.evals.companion --answers answers.json
```

`answers.json` maps question ids to answers in the companion's answer shape (`api/companion/answer.py`). The command prints each metric against its threshold and exits non-zero if any fails:

| Metric | Threshold |
|---|---|
| Citation validity: cited passages exist, quotes verbatim | 100% |
| Answerable questions citing an expected passage | ≥ 85% |
| Required points covered (mean) | ≥ 80% |
| Out-of-scope questions declined without quoting | 100% |
| Answerable questions wrongly declined | ≤ 5% |
| Simple questions (`gloss`) answered in 60 words or fewer | ≥ 75% (added with D-041, before scoring) |

## Growing the set

Add a question whenever the companion gets something wrong, and for every new work. Check each expected citation against `content/texts` before committing; the tests will fail if a citation or required point isn't in the text.

## Faithfulness (model-graded)

The checks above prove quotes are verbatim and citations real. `api.evals.faithfulness` adds a second model that reads each answer's explanation blocks against the passages the answer cites and lists claims they don't support (D-036).

| Metric | Threshold |
|---|---|
| Answered questions with no unsupported claim | ≥ 90% |
| Planted claims caught in [`faithfulness_traps.json`](faithfulness_traps.json) | 100%, or the run doesn't count |

The four traps are real answers, each with one planted sentence:
- one invented
- one contradicted by the text
- one overstated
- one true from general knowledge but not in the passages

Each run's grades are saved in `results/` next to the answers they grade.

## Results log

Saved answers live in `results/`, so any run can be re-scored for free with `--answers`.

| Date | Model, effort | Run | Citation validity | Expected passage | Coverage | Out-of-scope declined | Wrongly declined | Cost |
|---|---|---|---|---|---|---|---|---|
| 2026-11-03 | Opus 5.5, medium | [run 1](results/2026-11-03-opus-5-5-run1.json) | 100% | 96% | 96% | **33%** (fail) | 4% | $1.36 (5.0¢/question) |
| 2026-11-03 | Opus 5.5, medium, strict declines | [run 2](results/2026-11-03-opus-5-5-run2.json) | 100% | 96% | 96% | 100% | 4% | $1.34 (5.0¢/question) |
| 2026-11-03 | Sonnet 5.5, medium, strict declines | [run 1](results/2026-11-03-sonnet-5-5-run1.json) | 100% | 96% | 93% | 100% | 4% | $0.64 (2.4¢/question) |
| 2026-11-03 | Haiku 5.5, medium, strict declines | [run 1](results/2026-11-03-haiku-5-5-run1.json) | 100% | 96% | 92% | 100% | 4% | $0.03 (0.12¢/question) |
| 2026-11-03 | Haiku 5.5, medium, interpretations kept within their passages | [run 2](results/2026-11-03-haiku-5-5-run2.json) | 100% | 96% | 96% | 100% | 4% | $0.03 |
| 2026-11-03 | Haiku 5.5, medium, with background blocks | [run 3](results/2026-11-03-haiku-5-5-run3.json) | 100% | 96% | 96% | 100% | 4% | $0.03 |

**Run 1 notes:**
- No quote needed removing; original spellings were kept.
- False premises were corrected with the right passage (e.g. `lev-04`).
- The wrongly declined question was `thuc-01`, the known retrieval miss (D-032). The companion honestly said the passages it had didn't include the speech.
- Two of three out-of-scope questions (`med-05`, `gett-02`) said the text doesn't address the question, then offered "closest" passages with verified quotes. The founder chose strict declines (D-031), so the prompt was tightened.
- About 80% of the cost is input (passages), so caching and model choice are the cost levers.

**Run 2 notes:** **all five thresholds pass.**
- The three out-of-scope questions are declined in one sentence with no quotes.
- False-premise questions (`lev-04`, `locke-03`) are still answered and corrected with the passage.
- The only wrongly declined question is still `thuc-01` (the retrieval miss).

**Sonnet 5.5 vs Opus 5.5 (same prompt and effort):**
- Both pass every threshold, and Sonnet costs half as much.
- Sonnet wrote **no "readers disagree" notes**, against 8 from Opus. Opus's notes were checked and all describe real, well-known debates (e.g. Nozick on Locke's "mixing", the satirical reading of *The Prince*, Paine and Wollstonecraft on Burke).
- Sonnet produced one non-verbatim quote (`thuc-02`), which verification removed before it could be shown.
- Sonnet's interpretations are about 20% shorter (113 vs 143 words on average).

**The automatic metrics miss the disagreement difference entirely.** A metric for it is a candidate addition to the gold set.

**Haiku 5.5 (same prompt and effort):** **all five thresholds pass**, at 3¢ for the whole run.
- Answers are thinner: 1.1 quotes per answer (against 2.0) and 93 words of interpretation. They're accurate when read against the texts.
- No disagreement notes, like Sonnet.
- One non-verbatim quote (`rep-01`), removed by verification.

**Quoted phrases inside explanations aren't verified by the pipeline**, only quote blocks are. A one-off check of all three runs found every such phrase verbatim in the text, apart from a genre name ("mirror for princes") and an illustrative judgment ("this is terrible"). Checking them automatically is a candidate follow-up.

Sonnet 5.5 became the default (D-034), then Haiku 5.5 (D-035): the founder prefers the cost and is happy with briefer answers.

### Faithfulness runs

| Date | Answers graded | Grader | Grades | No unsupported claim | Traps caught | Cost |
|---|---|---|---|---|---|---|
| 2026-11-03 | Haiku 5.5 run 1 | Opus 5.5, medium | [grades](results/2026-11-03-haiku-5-5-run1-faithfulness.json) | **52%** (fail; threshold 90%) | 4 of 4 | $0.32 |
| 2026-11-03 | Haiku 5.5 run 2 | Opus 5.5, medium | [grades](results/2026-11-03-haiku-5-5-run2-faithfulness.json) | **83%** (fail) | 4 of 4 | $0.27 |
| 2026-11-03 | Haiku 5.5 run 3 | Opus 5.5, medium | [grades](results/2026-11-03-haiku-5-5-run3-faithfulness.json) | **83%** (fail) | 4 of 4 | $0.26 |
| 2026-11-03 | Haiku 5.5 run 4 (tried, reverted) | Opus 5.5, medium | [grades](results/2026-11-03-haiku-5-5-run4-faithfulness.json) | **82%** (fail) | 4 of 4 | $0.37 |

**Run 1 notes:** the grader caught all four traps, so its verdicts count. It flagged 14 claims in 11 of 23 answers. Each was read against the texts, and every flag is fair under the rule as written. They fall into three groups:
- **Reading more into the passage than it says (6):**
  - `med-01` calls the soul "part of" a person, where Marcus identifies the person with it.
  - `med-03` adds advice the passage doesn't give.
  - `ench-01` overstates the passage.
  - `lev-04` invents a link between two passages.
  - `rep-02` states the story's purpose, which the passage doesn't.
  - `gett-01` makes a doubtful claim about the word "proposition".
- **Right, but from passages the answer didn't cite (3):** `locke-01`'s fish, deer and farmland are in §§30 and 32, which it never cites; `med-02` frames Book I as a whole from a single passage.
- **True background from outside the text (5):**
  - a gloss of Hobbes's "diffidence"
  - two chapter titles
  - Glaucon as the speaker in the Republic
  - the French Revolution as Burke's subject

Even allowing the background group, 65% of answers are clean, still under the threshold. The fix belongs in the companion, not the bar.

**Run 2 notes:** the companion prompt now says to cite every passage an interpretation draws on, and to stay within what the passages say or plainly imply: no added purposes, advice or links, no stronger claims, and no outside background. The automatic metrics still all pass, and coverage rose to 96%.
- 4 claims flagged in 4 of 23 answers, down from 14 in 11.
- **One real misreading:** `lev-05` says Hobbes gives "four reasons, and a fifth shorter one". He gives six (17.8–17.13).
- **Three are glosses or speaker names:** "diffidence (distrust of one another)", "Lacedaemon (Sparta)", and Glaucon as the teller of the Gyges story. All are true and helpful to a new reader, but none is in the cited passages.
- The prompt was tuned on these same questions, so the improvement may be partly fitted to them. New gold questions would test it fairly.

**Run 3 notes:** answers can now carry `background` blocks (D-037). Haiku wrote four, all accurate: Rusticus, Socrates in 399 BCE, Lacedaemon as Sparta, and Carthage. "Lacedaemon (Sparta)" moved out of the interpretation and is no longer flagged. Still 83%, with 5 claims flagged in 4 answers:
- `lev-05` miscounts Hobbes's reasons again ("four or five"; he gives six). This is a consistent Haiku error.
- `locke-02` adds chapter numbers and a point from Chapter V that it doesn't cite.
- `lev-01` and `rep-02` still put glosses ("diffidence (distrust)") and the speaker (Glaucon) inside interpretations, instead of in a background block.

## Highlight-to-explain

[`explain_highlights.json`](explain_highlights.json) has 10 highlights, one per work, scored with the same automatic checks and faithfulness grader (D-040). Each highlighted phrase is verbatim from its passage.

| Date | Model, effort | Answers | Citation validity | Highlighted passage cited | Coverage | Faithful | Cost |
|---|---|---|---|---|---|---|---|
| 2026-11-03 | Haiku 5.5, medium | [run 1](results/2026-11-03-explain-haiku-5-5-run1.json), [grades](results/2026-11-03-explain-haiku-5-5-run1-faithfulness.json) | 100% | 100% | 90% | **80%** (fail; 4 of 4 traps caught) | under 1¢ to answer, $0.14 to grade |
| 2026-11-03 | Haiku 5.5, round 4 rules (tried, reverted) | [run 2](results/2026-11-03-explain-haiku-5-5-run2.json), [grades](results/2026-11-03-explain-haiku-5-5-run2-faithfulness.json) | 100% | 100% | 90% | **70%** (fail) | $0.22 to grade |

**Run 1 notes:** two claims flagged.
- `locke-h1` says labour makes the thing "partly his own". Locke says it becomes his property outright.
- `rep-h1` names Glaucon as the speaker, which the passage doesn't. Haiku does this in companion answers too.

## Round 4: a prompt change that didn't help (reverted)

The shared interpretation rules gained four lines aimed at the habits left after run 3:
- match the strength of the text's claims
- give the same count when the text numbers things
- no background even in brackets
- don't name a speaker the passages don't name

Results:
- **Questions** (run 4): faithfulness 82% (run 3 was 83%). A new failure appeared: `lev-04`, a false-premise question, was declined instead of answered. That pushed wrongly declined to 8%, over the 5% limit.
- **Highlights** (run 2): 70% (run 1 was 80%).

Haiku kept the same habits despite explicit rules: "diffidence (mistrust)" in brackets, "the speaker (Glaucon)", and miscounting Hobbes's six reasons as four. **Conclusion:** on Haiku, faithfulness has levelled off around 80%. The swing from run to run (±5–10 points on 22 answers) is as large as any change a prompt makes. The rules were reverted to run 3's, which is what main runs. The round cost $0.63.

## Short answers to simple questions (D-041)

Four `gloss` questions were added (Lacedaemonians, diffidence, four score, Clemenceau). They're answered from background, so they have points to cover but no expected passage.

| Run | Change | All six thresholds | Simple questions | Cost |
|---|---|---|---|---|
| [run 5](results/2026-11-03-haiku-5-5-run5.json) | Prompt: fit the answer to the question; names in the text are in scope | Short answers fail (0 of 4) | Answered, not declined, but 62–153 words | 4¢ |
| [run 6](results/2026-11-03-haiku-5-5-run6.json) | Prompt: "then stop" | Short answers fail (0 of 4) | 67–115 words | 4¢ |
| [run 7](results/2026-11-03-haiku-5-5-run7.json) | A `simple` flag in the schema; only the background is kept | **All pass** | 20–39 words, all correct | 4¢ |

In run 7, no argument question was cut to a single block, and out-of-scope questions were still declined. The highlight set was also re-run ([run 3](results/2026-11-03-explain-haiku-5-5-run3.json)) and passes. Faithfulness wasn't re-graded: short answers are background blocks, which the grader skips, and the interpretation rules didn't change.

## Connection judge (Phase 4, D-043)

[`connection_judge.json`](connection_judge.json) has 44 proposed connections for scoring the AI judge before it decides what reaches review:

| Set | Count | The judge must |
|---|---|---|
| `gold` | 20 | include (well-established, from the paper graph) |
| `contested` | 5 | include, ideally flagged as debated |
| `wrong_type` | 6 | reject (a real pair with its direction or type changed) |
| `false_friend` | 13 | reject (shared words, no relationship; includes the founder's two paper-graph rejections) |

| Metric | Threshold |
|---|---|
| False friends rejected | ≥ 95% |
| Wrong direction or type rejected | ≥ 90% |
| Gold included | ≥ 90% |
| Contested included | ≥ 80% |

```bash
.venv/bin/python -m api.evals.connections --verdicts verdicts.json   # from apps/api; free
```

Add a false friend whenever review finds the judge fooled by a shared word.

### Judge runs

| Date | Model, effort | Verdicts | False friends rejected | Wrong type rejected | Gold included | Contested included | Cost |
|---|---|---|---|---|---|---|---|
| 2026-11-03 | Haiku 5.5, medium | [run 1](results/2026-11-03-judge-haiku-5-5-run1.json) | **85%** (fail) | 100% | 90% | 100% | 1.6¢ |

**Run 1 notes:**
- **All 11 hand-written false friends were rejected,** 10 of them as keyword-only, with clear rationales. For example: "Burke's Peerage was compiled by John Burke (1826), not Edmund Burke".
- **All 6 reversed or retyped pairs were rejected as wrong type.**
- **The two misses on false friends are the founder's own paper-graph rejections:**
  - `E13`, Machiavelli *critiques* Plato. The judge called it a recognized but disputed reading.
  - `E68`, the Depression *applies to* interest rates. The judge cited Bernanke's 2002 remarks.

  These are judgment calls, not shared-word traps, and they stay in the set as the founder's calls.
- **The two gold misses are both `contributed_to`:** the Enchiridion → dichotomy of control, and the Industrial Revolution → Engels. The judge read the type more strictly than the paper graph does.
