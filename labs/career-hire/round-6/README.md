# Round 6 asks whether Astra writes well enough and what the judges can tell us

**Open, 30 December 2026.** Round 5 tested earlier OpenAI writers. Would Astra do well enough to write alongside Claude? The owner found Astra comparable or better across the six pairs he read. How to verify that judgment without the owner present remains open.

Before closing the round, remind the owner about [issue #339](https://github.com/overseers-desk/skillbooks/issues/339). He deferred the test of whether a brief incident earns its space for a particular employer. The owner decides when this round closes.

## What the tests can establish

The hypothesis is that specific questions about the writing can explain why readers differ over which CV to advance. The baseline is the [writer comparison](writers.md) on 18 advertisements in six roles. Claude judges preferred Astra on 17% of choices and Astra judges on 51%, averaged by post. The six pairs the owner read were chosen for disagreement. His assessment was of the set, so there is no individual human verdict to predict for each pair.

Two explanations remain possible. The owner’s impression may not hold across the sample, or the judges may miss a quality that matters to a human reader. A useful criterion should be repeatable even when it disagrees with the owner.

Of the five criteria in the [blind readings and diction experiment](blind-reading.md), the owner saw two as consistent with his preference. Criterion 2 asks whether the applicant has the skills. The panels disagreed, and presentation order affected the choice. Criterion 5 asks whether the applicant improved work that already met expectations. Both panels picked Astra more often than Claude on those six, but frequently picked neither. The owner did not score the pairs individually on either criterion.

Criterion 1 asks who sounds more confident. Both panels chose Claude in over nine out of ten comparisons. The owner saw little difference in the matched sentences. A forced choice measures how often readers prefer one version. It leaves the size and practical importance of the difference unknown. Revising the words that readers flagged did not narrow the gap. The framing test asks whether the preference follows the introduction when the same words appear elsewhere or over the other writer’s work history.

The [interview judge test](interview.md) compares HIRE’s existing decision with one informed by competence, job orientation and high standards. A fourth question tests fit. On 18 posts the three questions changed which opening advanced twice. Repeating the existing judge changed it three times. The owner can compare the two disputed cases blind before deciding whether the new judge improves the choice.

The source CVs retain the versions under which they were written. HIRE added the choice of a Codex writer in 0.5.8. Keep experimental changes in the lab or on a separate branch. The owner decides whether to close Round 6 and which results, if any, to release as HIRE 0.6.

Private inputs, prompts, keys and judgments are grouped under `/var/local/aesop/career-hire/round-6/`. Its entries point to the original working folders.

## What happens when the same introduction sits over the other writer’s work history?

An introduction can make the applicant’s case by naming the role, selecting evidence and putting the strongest claims together. Does the preference on criterion 1 follow that part of the CV? Fresh readers on Astra and Claude Opus 5.5 judged the 28 original pairs, then two arrangements of the same words, each in both orders. Each reading used a separate session. The three conditions were shuffled. The introductions included professional headlines and everything before the experience section, apart from names, contact and availability. The later placement put each introduction after its own work history, before the remaining sections. The exchange gave each work history the other writer’s introduction for the same post.

Each cell gives **Astra / Claude by writer of the work history**. In the last row the first figure therefore belongs to Claude’s introduction over Astra’s history. The percentages average the two orders and any duplicate drafts within each post, then the 18 posts equally.

| Confidence of expression | Astra judging | Claude judging |
|---|---:|---:|
| Originals read afresh | 11.1% / 88.9% | 6.9% / 93.1% |
| Both introductions after work history | 6.9% / 93.1% | 1.4% / 98.6% |
| Introductions exchanged | 51.4% / 48.6% | 26.4% / 73.6% |

Moving the introduction down did not close the gap. Exchanging the introductions raised the share for Astra’s work history by 40.3 percentage points with Astra judging and 19.4 points with Claude judging. Only two pairs switched from unanimous preference for Claude’s original to unanimous preference for Claude’s introduction on Astra’s history. Five stayed unanimously with Claude’s history. In the rest the panels or orders differed in at least one of the two conditions.

The exchange changed the answer to criterion 3 more consistently. Both panels preferred the CV with Claude’s introduction for ease of following from the job description. After exchange, the shares by work history were 63.9% / 36.1% with Astra judging and 70.8% / 29.2% with Claude judging. On criterion 2 they were 45.8% / 54.2% and 43.1% / 56.9%.

The exchange changes which claims appear together. It may also introduce repetition or change the apparent scope of a claim. It does not isolate a particular writing technique. A candidate for the next test is to have Astra state the professional role and the evidence of responsibility together in its own introduction, keeping qualifications and shared credit intact.

The two unanimous reversals are in the private `framing/review/` folder. Each file compares the two introductions over the same Astra history, with the advertisement and without writer labels. This differs from the judges’ comparison, which exchanged both introductions. The owner’s assessment of any loss remains open. The 336 readings cost about $27.50 at the previous lab’s list prices.

## How large is the difference in confidence of expression?

Each judge saw one advertisement and one CV. The scale ran from 0 (consistently unsure) through 5 (ordinary, matter-of-fact) to 10 (consistently and exceptionally assured). Each panel read the 46 original CVs twice in independent sessions. Average the readings and drafts within each post, then give each of the 18 posts equal weight. The last column is the mean absolute change when a judge reads the same CV twice, averaged over CVs.

| Judge | Astra / Claude out of 10 | Claude’s lead | Same CV read again |
|---|---:|---:|---:|
| Astra | 8.06 / 8.15 | 0.10 | 0.11 |
| Claude | 6.94 / 7.19 | 0.25 | 0.24 |

Differences are calculated before rounding. The lead on an individual CV is small on this scale. Both panels gave Claude the higher mean on five of the 18 posts. Scores were concentrated at 8 for Astra readers and 7 for Claude readers. The scale may obscure distinctions, and the experiment does not establish a human threshold for noticing a difference.

Separate readers ranked confidence of expression alone among nine outside applicants. Each version had the same slot and rivals in each of two groups. Each of the 28 pairs therefore yielded two comparisons. A tie means the two versions finished in the same position in separate rankings.

| Judge | Mean place Astra / Claude, 1 best | Ties | Both first | Claude ahead by at least two places |
|---|---:|---:|---:|---:|
| Astra | 3.92 / 2.57 | 30/56 | 6/56 | 20/56 |
| Claude | 2.33 / 1.94 | 28/56 | 18/56 | 11/56 |

The average gap was larger in the Astra panel. Both panels put Claude at least two places ahead in the same five comparisons, covering three posts. Rank measures how many other applicants come between the versions. A small difference can change several places in a tightly grouped field.

## Do bullets or a different lead improve Astra?

All 28 Claude summaries and 12 of 18 Astra summaries used bullets. Three more Astra CVs had bullets in a separate section before experience. The format test changed only the bullets and line breaks in Astra’s summaries. The lead test asked Astra to put the professional role and evidence of responsibility together at the start, preserving the facts, qualifications and original format. Astra changed 13 leads and left five alone. Each changed draft received one standalone score per panel.

Bullets changed neither panel’s mean score. On the 13 revised leads the mean gain was zero with Astra judging and 0.23 with Claude judging. Claude scored five higher and eight the same. In the original forced choice against the unchanged Claude CVs, neither edit raised Astra’s share on both panels.

Fresh readers also saw each Astra original alongside its variant in both orders. They could answer that the difference in voice was too small to matter, and separately choose which CV they preferred overall. Across the two panels, all 72 format readings and 51 of 52 lead readings found no meaningful difference in confidence. Readers preferred bullets overall in 57 of the 72 readings. On two posts both panels preferred the revised lead in both orders. On four they preferred the original in both orders. In one case a narrower job title hid leadership experience the vacancy called for.

The private `blind-reading/` folder holds `confidence-score/`, `confidence-rank/` and `openings/`. Four blind comparisons for the owner are in `confidence-score/review/`, two from each direction of unanimous overall preference. They are selected examples. Three Claude answers missing from the reply files came from the first readers’ recorded returns. Writing and 858 readings cost about $85 at the lab’s list prices. The production pipeline is unchanged.
