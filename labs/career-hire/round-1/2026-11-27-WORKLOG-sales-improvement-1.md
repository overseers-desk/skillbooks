# Round 1: the method as the round changed it, against the CVs written before it

Round 1 is closed. The owner, on 28 November 2026: "From what I see, round 1 can be closed. We have a positive outcome, and we have done a few experiments, although not exhaustive, but a few experiments to see What factors are at play."

It ran from 27 to 29 November 2026 over seven sessions (sales-improvement-1 to 1.7) and cost at least 5,006 dollars at API prices. This file states what the round established. The order in which things were found, and the tests set aside as flawed, superseded or made by hand, are in this file's history in git.

## The experiment and its result

**Question.** Does the method, as the round changed it, write CVs that rank better among other candidates' CVs than the CVs the search had before the round?

**Treatment.** The method at commit `33dd2626`, with the candidate file at commit `d99ba53e` of the candidate's repository. It differs from the method the control was written under in three changes to its text and in its folder's name:
- statements the text made twice are made once;
- what the employer needs done is an item of the writer's brief, with no rule for the page, and the opening answers the reader's first question about any applicant;
- the text says that for an application the record of the candidate is the candidate file and the description it points to;
- the folder is named `sales-hire`, where it was `career-hire`. The text itself is not worded as selling: see "The selling frame" below.

**Control.** The CVs written for the same posts on 26 November, before the round. Each was written by one writer under the method as it stood at that hour, with a brief from the session directing it and the whole record to read, and was repaired once after a second reader.

**Run.** Thirty-four real applications, one writer and one CV a post, Opus at medium effort, with nobody correcting the writer. Ten were ranked on 28 November: each CV has eight judges, two on each of four piles of rivals (post I's has sixteen), and each control sixteen; posts E and F had no CV before the round. Twenty-four more were ranked on 29 November, the control and the new CV on the same four piles before ten judges each. The last eight, their writers cut off by a usage limit and resumed a day later, are in the outside folder's `delivery/compare.tsv`, not in the tables. Rank is defined under "The measure"; 1 is best. The last column is the CV under the selling frame.

| Post | Role | Control | Method | Change | Selling frame |
|---|---|---|---|---|---|
| G | chief AI officer, through a recruiter | 4.69 | 3.62 | 1.06 better | 3.00 |
| A | vice-president of R&D for AI | 3.00 | 2.12 | 0.88 better | 2.62 |
| K | head of engineering and AI | 3.31 | 2.50 | 0.81 better | 2.88 |
| H | vice-president of AI engineering | 3.00 | 2.25 | 0.75 better | 2.25 |
| J | senior vice-president of innovation, through a recruiter | 2.06 | 1.62 | 0.44 better | 1.38 |
| L | vice-president of AI | 1.00 | 1.00 | level | 1.00 |
| C | chief technology officer, through a recruiter | 4.56 | 4.88 | 0.31 worse | 3.88 |
| I | co-founding chief technology officer of an AI lab, through a recruiter | 1.69 | 2.62 | 0.94 worse | 1.38 |
| E | head of a company's generative-AI lab | none | 2.25 | | 2.25 |
| F | chief AI and innovation officer | none | 2.00 | | 1.62 |

The sixteen ranked on 29 November:

| Post | Role | Control | Method | Change | Selling frame |
|---|---|---|---|---|---|
| D | chief technology officer of an AI startup, through a recruiter | 5.00 | 2.62 | 2.38 better | 2.62 |
| O | head of engineering for a payments platform | 3.19 | 2.25 | 0.94 better | 2.69 |
| Y | vice-president and lead of an agentic AI platform | 3.44 | 2.50 | 0.94 better | 2.25 |
| R | engineering director for an agentic AI data platform | 3.50 | 2.69 | 0.81 better | 3.94 |
| P | chief technology officer of an identity-fraud company, through a recruiter | 4.50 | 3.75 | 0.75 better | 4.50 |
| T | chief technology officer of a clinical-trials company | 3.06 | 2.38 | 0.68 better | 1.75 |
| N | chief technology officer of an AI fintech, through a recruiter | 1.69 | 1.12 | 0.57 better | 1.38 |
| X | head of AI | 5.25 | 4.81 | 0.44 better | 5.06 |
| Q | senior vice-president of enterprise AI and automation | 3.94 | 3.56 | 0.38 better | 3.50 |
| Z | vice-president of AI and data at a consultancy | 2.75 | 2.38 | 0.37 better | 2.31 |
| S | head of growth data science | 3.75 | 3.62 | 0.13 better | 3.06 |
| V | regional head of applied AI | 1.50 | 1.38 | 0.12 better | 1.50 |
| W | senior vice-president of AI and data at a consultancy | 2.25 | 2.38 | 0.13 worse | 2.25 |
| M | head of AI architecture and engineering at a bank | 2.75 | 3.00 | 0.25 worse | 2.88 |
| U | chief information and AI officer | 3.00 | 3.38 | 0.38 worse | 3.50 |
| B | senior director of engineering | 2.25 | 2.69 | 0.44 worse | 2.75 |

**Result.** Over the 32 posts with a control, the method's CVs rank 0.41 better on average, with a standard error of 0.11: 23 better, two level, seven worse. The first eight alone give 0.34 (s.e. 0.25), the sixteen 0.46 (s.e. 0.17) and the last eight 0.39 (s.e. 0.13). Without post D the average is 0.35 (s.e. 0.09). On the twenty-six posts whose control ranked 2.0 or worse the average gain is 0.51.

**Against the owner's bar.** He had named the improvement to reach as "outperform the old one in a meaningful way (e.g. > 0.26 ranking position or reach +1 ranking position in average for CVs that wasn't already top of the rank)". The average of 0.41 is above 0.26 and nearly four standard errors from zero, so that part is met. A gain of 0.51 where the control was not at the top is short of a full rank.

**Limits.**
- One CV a post. CVs written under one text differ by about a rank, so each difference is noisy.
- The control was not written under the same conditions, which the roadmap asks of a control: another day, a brief and a repair the method does not hold, and the whole record to read. For the first ten it also had sixteen judges against eight, on another day; for the sixteen, control and new CV were judged on the same day, on the same piles, by the same number of judges, and those piles were built from the new CV's first judges.
- The gain sits mostly where the control ranked low: of the eighteen controls at 3.0 or worse, sixteen gained, ten of them by three quarters of a rank or more; of the six better than 2.0, one fell by 0.94, two were level and three gained. A return toward the usual would give part of that pattern with no effect of the method.
- The writer could read the control. Its room held the post's earlier application whole, the control CV among it, and its instruction named where the CVs the candidate had sent are.
- Post I's control, at 1.69, is the one the method falls clearly short of; post C's difference is within the noise. The arrangement that wrote it, run again three times, gave 2.38, 3.12 and 3.50 (`o12`), so, as far as three runs without one of its steps show, 1.69 is not what that arrangement writes reliably.

## The selling frame: ranked, no gain shown, abandoned

The round was begun to test one hypothesis. The owner: "The premise of this experiment is the hypothesis that sales-centric effort works. Archaeological effort work less good." An application is a sale, and the writer a salesperson and not an archaeologist of the record. Also the owner: "the whole point of the round of test is changing frame, others were add-on components or after-thoughts collectively tested in a round. it is in the name of every session and the name of folder". He calls it sales soul: a method written by someone who sells.

**Treatment.** The method at commit `80350f5b`: the method at `33dd2626` with its text written as selling, about 24 lines of 219, and nothing else changed. The opening is told from the person filling the post; each phase opens with the writer's sentence "I am a salesperson and my goal is to sell the candidate", the owner's idea; each change to a CV is marked sell or check; a reader's remark is taken as a customer's answer.

**Control.** The method's CV for the same post, the "Method" column above.

**Run.** Twenty-six real applications, one selling CV a post, written as its control was: the same instruction, candidate file and copy of the career folder, Opus at medium effort, the control's piles and, but for post I, whose control has sixteen, its number of judges.

**Result.** Over the 22 posts whose control ranked 2.00 or worse, the selling CV ranks 0.06 better on average, s.e. 0.12: 11 better, 3 level, 8 worse. A gain of 0.3 or more is ruled out at two standard errors; a small gain or a small loss is not. Over all 26 the average is 0.05 (s.e. 0.10).
- The first eight gave 0.30 better (s.e. 0.22) and the next fourteen 0.08 worse (s.e. 0.13). The two differ by 1.5 standard errors, no more than chance, and are pooled. The first eight rest on two posts, I and C.
- Where the control ranked 2.50 or worse the gain is 0.08 over fourteen posts. On the four at the top (J, L, N and V) the selling CV is 0.03 worse.
- The gains differ from post to post with a standard deviation of 0.56, less than two CVs of one text differ by. Nothing shows the frame helping some posts and hurting others.
- The writers took the frame up: by their own marks, 413 of 844 changes were made to sell, over the 24 writers that counted. A writer's share does not go with its gain. An outside reader agreed with one writer's marks on 24 of 29 entries (`records-read`).

**Limits.** One CV and one control a post. The first eight writers ran on the office's account, the other eighteen on the judges', on one model. The controls and twenty selling CVs ran the prose skills of skillbooks at `516c6fed7f62`; six (J, L, N, O, V and Z) ran prose-stethoscope as at `77c7df92b0a0`, and the 20 posts without them give 0.08 better (s.e. 0.13).

**Outcome.** The owner: "tested with no obvious gain thus abandoned". The method's text is as at `33dd2626`. One application of a selling framework stays in it, by his requirement: what the employer needs done.

The earlier tests of selling texts agree with the result:

| Text | What it carries | First drafts, posts | Opening: pairs won, level, lost | Full read: won, level, lost |
|---|---|---|---|---|
| `v1-opening` | the opening told from the person filling the post | 9, A–C | 6, 0, 3 | 3, 4, 2 |
| `v3-say` | the salesperson sentence | 3, A | 1, 1, 1 | 1, 0, 2 |
| `v6-say-hole` | the salesperson sentence, with a list of the employer's needs | 3, A | 3, 0, 0 | 1, 1, 1 |
| `h1-edit` | the whole text reworded by an editor | 9, A–C | 5, 1, 3 | 4, 5, 0 |
| `h1-rewrite` | the whole text in the voice of a person who places candidates | 9, A–C | 3, 3, 3 | 1, 6, 2 |

- **In pairs on first drafts, no selling text stood clear of chance** (`first`, `reworded`). Each row sets a text's drafts against drafts of the unchanged text; two drafts of the unchanged text are themselves decided in 14 of 18 pairs.
- **One examined CV a text** (`first-examined`, post A, seven texts). The CV under the whole selling text won the opening against each of the other six, by 7 or 8 judges to none. One CV a text ranks CVs and not texts.
- **The first three CVs under the selling text** (`reduced-record`, posts A, B and C) each lost 8 to 0 to the CV the candidate already had; their writers' copy of the record had parts missing.
- **Kimi as the writer** (`b2-80350f5b-kimi`), four posts: one CV finished, post I's, at 2.75 where Opus's ranked 1.38; three writers cut off by Kimi's usage limit. It shows nothing.

## Proven and not proven

A status is one of three. Shown: the evidence supports it. Not shown: the evidence does not settle it, and the evidence column says which way it leans. Not tested: nothing was run.

| What | Status | Evidence | Code |
|---|---|---|---|
| The changes together make CVs rank worse | Not shown | the method's CVs rank 0.41 better on average over 32 posts, s.e. 0.11; seven posts worse | `b2-33dd2626`, `real-application`, `delivery` |
| The changes together make CVs rank better | Shown | 0.41 better over 32 posts, nearly four standard errors, at one CV a post; the control was written under other conditions | `b2-33dd2626`, `real-application`, `delivery` |
| Any one of the changes by itself | Not tested | they were only run together | |
| A selling wording of the method's text changes which CV the judges prefer, in pairs on first drafts | Not shown | five texts, none clear of chance; one batch not written blind | `first`, `reworded` |
| A selling wording of the method's text makes CVs rank better | Not shown | 0.06 better over 22 posts, s.e. 0.12, at one CV a post; a gain of 0.3 or more is ruled out | `b2-80350f5b` |
| The method's checks improve a first draft, judged in pairs | Shown | the examined CV beat its own first draft in 4 runs of 6 and lost none | `examined` |
| The method's checks improve a first draft, by rank among other candidates | Not shown | half a place better on average over six CVs, s.e. 0.45; one of the six a rank worse | `placement` |
| Choosing the best of several CVs gives a CV that ranks better | Shown | on four sets of four for one post, the chosen CV ranks 0.62 better than its set's mean; on 22 real applications the better of two ranks 0.16 better than the method's CV, s.e. 0.08 | `v12-to-v14`, `b2-80350f5b` |
| A rule that the employer's needs dictate the top of the CV (in `v7-holes2`; not in the method now) makes CVs rank better | Not shown | its CVs rank no better: 5.42 against 4.75 on average for examined CVs, 6.54 against 6.04 for post D drafts | `placement` |
| Three rewordings of `v7-holes2` make CVs rank better | Not shown | `v12-body` 0.3 better, inside the spread of one text; `v13-first-post` 0.8 worse; `v14-outside-trace` 1.1 worse | `v12-to-v14` |
| Rewording the method changes what a writer takes its job to be | Not shown | under three texts, eight of nine writers named carrying the method through; the ninth wrote under the unchanged text | `reworded` |
| Post I's control (1.69) can be written again by the arrangement that wrote it | Not shown | three runs, all worse: 2.38, 3.12, 3.50; one step of the original was left out | `o12` |
| In pairs, the judges often prefer one of two drafts written under the same text | Shown | decided in 14 of 18 pairs on the opening and 10 of 18 on a full read | `first`, `reworded` |
| The winner of a pair ranks better among other candidates, when both CVs are of one text | Shown | better in 14 of 20 decided pairs, worse in 1 | `first`, `reworded`, `examined`, `placement` |
| The winner of a pair ranks better among other candidates, when the CVs are of two texts | Not shown | no relation: better in 10 of 44 decided pairs, worse in 8, the rest within half a rank | `examined`, `placement` |
| Judges rank a CV worse when its figures and mechanisms are made general | Shown | on one copy: 1.5 ranks worse. One fact removed from another copy: 0.5 worse, which is near the noise | `placement`, `j0` |

## The measure

**Rank.** A CV is placed fifth in a pile with nine other candidates' CVs, and each judge gives the order in which it would call the ten. The CV's rank is its mean place over its judges. The rivals come from a pool of thirty other people's CVs, kept in the candidate's repository. For a test post the nine are those that rank nearest the CV, found by first ranking the pool against it. For a real application the CV is ranked in four piles of nine that together hold the thirty. "6th of 31" below means among the thirty and itself.

**Judges.** A judge is a fresh session in a sealed room, on an account that is not the office's. It is told it is the person the post reports to and is given the advertisement and the CVs. Its choice is read from its first answer. The earlier batches put a follow-up question to it afterwards; the later ones ask nothing more.

**Pairs.** In a pair, eight judges read two CVs and choose one, half reading each first. A pair is judged in two seats: on the opening of the CV alone, and on a full read. A pair is decided when six or more of the eight choose the same CV.

**Posts.** Tests on drafts used four posts, A to D. The tests on real applications used thirty-four of the candidate's job search, twenty-six lettered A to Z.

**Texts.** The unchanged text is the method at `e51412d3`, the round's baseline. `v7-holes2` is that text with a rule that the employer's needs, in the employer's order, dictate the top of the CV.

**The method's checks.** The method's last phase: readers and judges read the draft, the writer repairs it, and each claim is traced to its source in the record. A CV that has been through it is an examined CV.

What a rank is worth:
- One CV's rank is uncertain by about 0.3 (`placement`, `j0`).
- CVs written under one text differ by about a rank (`placement`, `v12-to-v14`).
- So one CV a post shows only an effect near a full rank. A smaller effect needs several CVs a text, or many posts.
- A pair is sound for choosing among CVs of one text, and says little between two texts.

## The kept experiments

Each code is a batch name in `comparisons.tsv` or `placements.tsv` beside this file, and a folder of the same name under `round-1/` in the outside folder, which holds the writers' rooms, the judges' records and the texts shown to them. The outside folder is `/var/local/aesop/sales-voice/` on the researcher's machine; its `KEY.md` maps the role letters used here to the real posts and lists the tools. A CV write is one writer producing one CV; a judge answer is one judge on one pair or one ranking. With the tests of the selling frame, described above, the round's record holds 174 CV writes and 4,692 judge answers.

**`fairness`: can the judges be fooled.** Seven pairs, 56 judge answers, no CV written. Identical CVs split 4 to 4, every judge choosing the copy it read first. A copy with its summary replaced by generic sentences, a copy with three sentences in the third person, and a CV written for another post each lost 8 to 0.

**`first`, `reworded`: two drafts of one text, in pairs.** Eighteen drafts under the unchanged text, three a post for posts A, B and C in each batch, set against each other: 36 pairs, 288 judge answers. On the opening 14 of 18 were decided; on a full read 10 of 18.

**`reworded`: what a writer takes its job to be.** The whole text was reworded twice, by an editor (`h1-edit`) and in the voice of a person who places candidates (`h1-rewrite`): 27 first drafts, nine under each of the three texts. Nine writers, three under each, were asked in their own sessions afterwards what they took their own job to be. Eight said carrying the method through to a draft; one, under the unchanged text, said getting the candidate onto the recruiter's shortlist. Three sessions that had written CVs before the round had answered alike: an inspector, a checker and foreman, a tester and compliance checker.

**`examined`: what the method's checks do.** Six runs for post A taken through the checks, three under the unchanged text and three under `v7-holes2`, each run's first draft kept: 6 CV writes, 66 pairs, 528 judge answers. On a full read the examined CV beat its own first draft in 4 runs of 6 and lost none. Traced by readers outside the runs, the six examined CVs carry 1 to 6 claims the record does not support as stated, each of which had passed the method's own trace. With those claims corrected, `v7-holes2` kept its lead in pairs.

**`placement`, `ladder`, `held-back`: rank among other candidates.** The round's CVs for posts A and D placed among the nine nearest rivals, eight judges each: 42 placements and 336 judge answers, besides the sixteen of `v12-to-v14`. The six post D drafts are the `held-back` batch.
- One CV placed four times: 5.38, 5.50, 5.00, 5.75.
- `v7-holes2` shows no lead. Examined CVs: 4.50, 5.88, 3.88 under the unchanged text against 6.12, 4.25, 5.88. Post D first drafts: 4.62, 6.75, 6.75 against 6.38, 6.62, 6.62.
- Examined CVs against their own first drafts: 5.75 to 4.50, 4.75 to 5.88, 5.88 to 3.88; and 6.00 to 6.12, 5.00 to 4.25, 5.88 to 5.88.
- Six first drafts under the unchanged text ranked from 3.38 to 7.75.
- A copy with its figures and mechanisms made general ranked 6.75 where its two originals ranked 5.12 and 5.38. A copy with only its summary made generic did not move. A CV written for another post ranked 9.25.
- `ladder`, 7 placements and 28 judge answers, set the CV the candidate had for post D beside each of the pool's thirty: 9th of 31.

**`v12-to-v14`: sixteen examined CVs, and the best of four.** Sixteen examined CVs for post A, four under `v7-holes2` and four under each of three rewordings of it: 16 CV writes, 126 pairs and 16 placements, 1,136 judge answers.

| Text | Rank of each CV | Mean |
|---|---|---|
| `v7-holes2`, the employer's needs dictate the top | 3.38, 5.12, 5.12, 4.88 | 4.62 |
| `v12-body`, the lines under each post follow the employer's needs | 4.25, 4.75, 4.00, 4.12 | 4.28 |
| `v13-first-post`, a heading over the first post listed | 5.88, 4.88, 4.88, 6.00 | 5.41 |
| `v14-outside-trace`, the trace made by a fresh agent | 5.75, 5.00, 5.88, 6.12 | 5.69 |

In each set of four, one CV won all three of its pairs on a full read. It ranks better than its set's mean by 1.24, 0.03, 0.53 and 0.69. An agent given a set of four and the text of `v11-several` chose that same CV in all four sets.

**`real-application`: the control.** The eight CVs the search had before the round, each ranked in four piles by sixteen judges: 128 judge answers. Post A's stands 6th of 31. By the first two of each pile's four judges, each ranks within 0.19 of its rank by all sixteen.

**`b2-33dd2626`: the method on ten real applications.** Ten CV writes, 88 judge answers.

**`delivery`: twenty-four further applications, control and new CV.** Twenty-four CV writes and 480 judge answers: each new CV and the CV it would replace, on the same four piles before ten judges, four on the first pile and two on each of the other three. The piles were built from the new CV's first judges. Data in the outside folder: `delivery/ranks.tsv`, `delivery/compare.tsv`.

**`b2-80350f5b`: the method with the selling frame on the same twenty-six.** 26 CV writes and 240 judge answers; Kimi's four are 1 CV write and 40 judge answers. Data: the outside folder's `round-1/b2-80350f5b/ranks.tsv`. The better-ranked of a post's two CVs, the method's and the selling one, is over the 22 posts 0.23 better than the method's when the same judges choose and measure, and 0.16 better (s.e. 0.08) when half of each CV's judges choose and the other half measure; a choice by all of them would do a little better.

**`o12`: the arrangement that wrote post I's control, run again.** The method text of that hour, the directing session's brief and prompt as its writer read them, and the record as it stood, three times with nobody correcting it, each followed by one pass that brought the CV into line with the candidate's rulings, as was done that day: 3 CV writes, 24 judge answers. One step of the original was left out, a repair whose instruction the directing session chose by hand.

**`j0`: the judges asked again.** No CV written, 16 judge answers. Post I's control ranked 1.75 before eight fresh judges, against 1.69 before its first sixteen. A copy without one fact, the most cited of the facts the candidate file had lacked, ranked 2.25.

**`records-read`: records read, with no new run.**
- Why changes to a CV were made, counted by a reader who held only the working records of four runs older than the round: of 301 changes after the first draft, 245 were to check something and 18 to sell.
- Which facts the judges cite, counted only over the facts the candidate file lacked: five of them carry nearly all those citations on the control CVs. Judges cite facts the file already held more often. The count matches patterns in the judges' sentences and was not checked by hand, so it is a lead.
- The candidate file compared with the CVs it was built from, twice: 31 facts in the CVs he had sent that neither the file nor his profile held, and then 22 details the file stated less specifically than a CV did.

## What is in the method, and what is kept outside it

In `sales-hire/hire-methodology.md` at `33dd2626`: the three changes to the text named under the treatment, tested together.

Ranked with no gain shown, and not in the method: the selling frame, whose text is the method at `80350f5b`.

Shown to work and not in the method: `v11-several`, writing an application several times and letting judges choose. It costs one writer for every CV written, and is first on round 2's list.

Not shown to work, and not in the method: `v12-body`, `v13-first-post`, `v14-outside-trace`.

Written and not judged: `v9-leads` and `v10-leads-stays-out`, two versions of what the first lines answer. `../round-2/PLAN.md` lists them with the other ideas no CV has been judged under.

A fault that stands in the method: its check that a CV speaks in one person lets a CV wholly in the third person pass. A counted check for it is on round 2's list.

## Left over that is not a test

- Which CV a post sends is delivery, not a test. Each of the thirty-four sends its best-ranked CV, by the owner's rule: the selling CV for nine, its file name ending `-ss`; the method's for seventeen; an earlier CV for eight.
- The method carries the tag `hire-improve-round-1`.

## Cost

Dollars are each process's `total_cost_usd` at API prices, not the owner's measure, a share of the weekly allowance. A writer's figure covers its session and subagents. Readers and judges it starts as separate processes are measured, as recorded, only for the sixty CVs of `b2-33dd2626`, `delivery` and `b2-80350f5b` (`/var/local/aesop/hire-round-2-prep-2026-12-03/out/ledger/`).

| What | Dollars |
|---|---|
| Recorded experiments: writers | 1,157 |
| Recorded experiments: judges | 218 |
| Recorded experiments: questions to writers, readers of CVs, and agents choosing among four | 93 |
| The other 24 applications written again | 352 |
| All 24 ranked, new CV beside old: judges | 95 |
| The selling frame ranked: writers | 347 |
| The selling frame ranked, and Kimi's four: judges | 57 |
| Readers and judges the sixty writers started | 1,424 |
| Tests set aside, stopped runs, and a follow-up to every judge, since dropped | about 758 |
| The first four directing sessions and their subagents | 505 |
| In all, at least | 5,006 |

Taken through the checks, the method's CV takes 20 to 70 minutes and costs 20 to 66 dollars in all, 44 at the median: writer 13.4, sentence readers 21.5. A judge who ranks a CV costs about 20 cents. Not priced: the last three directing sessions, their subagents, and Kimi's writers.
