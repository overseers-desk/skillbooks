# High standards favoured Astra on the six pairs the owner read, but the judges agreed in both orders on just two of 28 pairs

In the [writer comparison](writers.md), the owner read six pairs as a group. He found Astra comparable or better. Could a question put to a fresh reader recover that judgment reliably? The six were chosen for disagreement between judges, with the writers labelled. There is no human verdict on each pair against which to measure accuracy.

## What readers chose

Share choosing Astra, averaged within each post and then over the 18 posts. Where the reader could say neither, the three figures are Astra / Claude / neither. For retention the two figures are the shares kept for Astra / Claude, each decided separately.

| Question | Astra judging | Claude judging | Same decision after swapping sides, Astra / Claude judges, of 28 |
|---|---:|---:|---:|
| 1. Who sounds more confident? | 7% | 6% | 27 / 24 |
| 2. Who gives more confidence in having the skills? | 61% | 29% | 12 / 16 |
| 3. Which CV is easier to follow from the job description? Which spends more time telling the applicant's own story? Choose the easier to follow. | 35% | 25% | 20 / 24 |
| 4. Would you keep reading each opening? | 100 / 100% | 100 / 94% | 28 / 28 |
| 5. Who saw room to improve work that already met expectations and acted on it? What did they do? | 35 / 13 / 53% | 28 / 31 / 42% | 14 / 20 |

The judges split confidence in expression from confidence in skill. Both picked Claude for expression in 50 of the same 56 presentations. On skill, every reversal was a choice of the second CV in both orders, 16 pairs for Astra judges and 12 for Claude judges. The first three questions came together in a fixed order. A separate reading of skill would test whether the reversal persists when the question stands alone.

On the exact six pairs the owner saw, Astra judges chose Astra for skill in 10 of 12 presentations and Claude judges in 5. For high standards the counts were 5 / 2 / 5 and 4 / 2 / 6 respectively. On the other twelve posts Astra judges gave the writers 38% and 8% for high standards, Claude judges 27% and 33%. The rest were neither. The question requires evidence of a prior acceptable standard. An applicant can strive for excellence without having described that starting point.

For high standards the two panels gave the same answer on 22 of 56 presentations. On one pair all four answers chose Astra. Readers noticed the decision to replace a system the applicant had built and the comparison of new drafts with correspondence already sent. On one other pair all four answered neither. No question reliably reproduced an advantage for Astra across the two panels.

## One version among nine other applicants

Mean place out of ten, best first. Each cell gives the Astra draft followed by the Claude draft.

| Question | Astra judging | Claude judging |
|---|---:|---:|
| 3. Following the job description | 1.78 / 1.51 | 1.33 / 1.13 |
| 4. Wanting to read on | 1.33 / 1.14 | 1.36 / 1.18 |

Both panels would read on in all 92 appearances of our openings. They kept 429 and 381 respectively of the 828 rival appearances. These are repeated appearances of 108 outside CVs selected by role. Our drafts were written for the advertisements. The comparison cannot separate the effects of tailoring, experience and writing.

## How to repeat the reading

The same 18 advertisements, 18 Astra and 28 Claude drafts as the writers test. The differences in writers' instructions and candidate material carry over. Each of the 28 pairs went in both orders to fresh readers on gpt-6.3-astra and Opus 5.5. Each saw the advertisement and plain text with letter labels. Questions 1–3 took one reading, 4 another showing the lab's first 17 nonblank lines as an approximation to a third of a page, and 5 a separate full reading added at the owner's request. Each ranking used one draft in the same slot among the same nine rivals in the same order for that post and group. Two groups per post, one reading per group for each of 3 and 4. The owner chose the tests. The lab used the previous ranking groups and opening length.

Per panel, 168 paired readings and 184 rankings. The 704 readings cover 18 posts, six with one employer. One Claude answer was recovered verbatim from the first reader's transcript when the reply file was absent. The other 703 were read from reply files. About $73 at the previous lab's list prices ($47 Claude, $26 Astra).

Private records in `/var/local/aesop/career-hire/blind-reading-2026-12-30/`. The prompts are in `blind/` and `standards/blind/`, the mappings in each parent folder's `key.json`. Run `python3 checks.py`, `python3 report.py`, `python3 rivals.py` and `python3 fifth.py` there to check the original four questions, tabulate choices and places, count the rival CVs retained and tabulate high standards respectively.

## Could word choice account for Claude’s lead in confidence of expression?

The [experimental diction module](diction/diction.md) scored the impression a sentence left on a reader. It reported the words and their effect. The writer received the whole CV, the advertisement, the brief and the record of claims, and decided which flags called for an edit. A second review excluded changes that appeared cosmetic, added responsibility or weakened a necessary qualification. For instance, checking a draft does not establish who built the checks. The lab kept the same points in the same order. No change was made to the HIRE pipeline.

Before testing, reading three Astra CVs suggested one to four useful flags per CV. The first prompt flagged five sentences across the three. Three questioned why someone else was the actor in an account of what that party did. A revision gave one flag on the same three and nine on the remaining fifteen. The final prompt asks whether different words could materially change the impression with the actor and evidence fixed. The reader scores agency, decisiveness and force separately. At the usual threshold of four, eight sentences on the eighteen Astra CVs drew flags. For force alone we also reviewed threes, on which the reader often heard substantial work as routine setup. The thresholds were fixed before testing for preference. All eighteen CVs informed the experiment.

| Writer | CVs | Scored units | Flags including force at 3 | Proposed changes | Accepted changes | CVs changed |
|---|---:|---:|---:|---:|---:|---:|
| Astra | 18 | 1,103 | 54 | 28 | 12 | 10 |
| Claude | 28 | 1,472 | 88 | 58 | 22 | 17 |

Units include headings and fragments. The broader threshold yielded three flags per Astra CV, but fewer than one accepted edit. Eleven of Astra’s twelve edits and seventeen of Claude’s twenty-two came from the extra group. The module flagged 22 of 27 readings of deliberately weak wording and none of the 27 readings of the paired alternatives or 18 readings of control sentences. Those are three readings apiece of nine constructed contrasts and three controls. They test detection on conspicuous examples. They cannot establish a benefit to a finished CV.

### Which writer sounded more confident?

Each cell gives Astra / Claude. Each comparison puts the changed CVs against the other writer, with fresh judgments of the same pairs before editing. The first comparison covers 16 pairs on 10 posts, the second 17 pairs on 13 posts. The subsets differ. Compare across a row. Both orders were read with the same three questions as before and each post weighted equally.

| Writer edited | Judge | Before | After |
|---|---|---:|---:|
| Astra | Astra | 12.5% / 87.5% | 12.5% / 87.5% |
| Astra | Claude | 15% / 85% | 2.5% / 97.5% |
| Claude, holding the Astra edits fixed | Astra | 9.6% / 90.4% | 9.6% / 90.4% |
| Claude, holding the Astra edits fixed | Claude | 1.9% / 98.1% | 0% / 100% |

Astra gained no ground. Among the 32 presentations of its changed pairs, Astra judges switched once each way and Claude judges switched three times to Claude. Among the 34 presentations after Claude’s edits, Claude judges switched once to Claude. Astra judges switched three times to Astra and twice to Claude, cancelling at equal post weights. With so few switches and visible variation on unchanged text, the trial establishes no dependable improvement for either writer. Claude still led. This tests the edits the readers and writers produced, leaving open how much of the difference lies in framing.

Across all 18 posts with both sets of edits, carrying forward the last judgments on unchanged pairs, Astra judges gave 11.1% / 88.9% and Claude judges 1.4% / 98.6%. The second comparison was already running when the owner made it conditional on an Astra gain.

The private folder is `diction/` within the blind-reading records above. The module ran as a file supplied to prose-stethoscope at 6e3c89c2 with independent readers. The two comparisons used 264 judgments including controls. One missing reply was read from the original reader’s return. The total including calibration, writing and judging was about $54 at list prices.
