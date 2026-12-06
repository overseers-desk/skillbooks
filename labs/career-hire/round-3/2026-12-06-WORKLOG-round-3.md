# Round 3: a judge's advice, put to the writer

Round 3 is open. On 6 December 2026 it ran three tests, none of which changed the method's text: two from its plan page (`hire-round-3-plan.html`, tests 1 and 3) and one the plan page does not list, here called test 8. Baseline: the method at `de83b70f`. Paths starting `round-3/`, `round-2/` or `tools/` are in the outside folder, `/var/local/aesop/sales-voice`.

## What the tests found

| Dimension | Result | What would settle it |
|---|---|---|
| What the readers and judges of E, the method's fourth phase, add to a page (test 1) | the page a run ends on ranks where its first full draft ranked: mean difference 0.01 over 16 posts, standard error 0.09 | writers under a method that starts no reader, against a control of the same day |
| A screener's seat among the judges (test 3) | built and steady; shown the top of each CV it measures something the manager's seat does not | a person ranking three piles |
| A judge's advice, asked for after its verdict and put to the writer (test 8) | a writer's edit from the advice ranks 0.53 better than the final page where the judge had read nine other candidates, and 0.45 better where it had read none; the judge's own edit, 0.10 better, is not shown to help | a version of the method with the step in it, and writers under it |

All three are open, and nothing is kept yet, because nothing was run through the method.

Every judge ran as round 1's did: a fresh `claude -p` session in a sealed room, signed in with the token of the judges' own account, on Opus, told it is the person the post reports to (the manager's seat) unless said otherwise. A page is ranked by ten of them, on the four piles of nine other candidates' pages that the post has. The owner asked for these judges in place of round 2's subagent judges so that they were billed to the judges' account. Spent on that account, in dollars at API prices: about 550, of which 445 on 3,520 ranking judges, 67 on 32 writer sessions, 22 on advising judges and 14 on readers. None of it is a share of a weekly allowance, which nothing here recorded.

## Test 1: first full draft against final page

**Fixed beforehand** (`round-3/t1/LINES.md`): a room's loss is its first draft's rank less its final page's, so above zero the later work helped; E's readers and judges add less than 0.26 of a rank where the mean loss plus 1.645 standard errors is under 0.26.

For each of round 2's 24 rooms (16 under the cost bundle, 8 under the method as it stands, the 8 being second rooms of 8 of the posts) the first full draft and the final page were built from markdown the same way and ranked. Each first draft is word for word the copy its writer saved for the first reading.

Over 24 rooms the mean loss is +0.04, standard error 0.07. Over the 16 posts: +0.01, standard error 0.09, bound 0.16. **The line is met: the later work adds less than 0.26 of a rank before these judges.** The first eight rooms to be ranked, the bundle rooms of the draw's first eight posts, had given +0.20; the other sixteen brought the mean down to +0.04.

Beside it:

- A count made on 6 December over 16 of the rooms (`examine-effect-2026-12-06/` in the outside folder) gives, for each, how many statements about the candidate its later versions cut or weakened. A room's loss goes with that number at +0.64: where E took more off, the final page did better against its own first draft.
- Sixteen of the method's own kind of judge, shown a post's first draft and final page as a pair, chose the final page 15 times. A pair's winner and a page's standing among other candidates are different measures, as round 1 found between texts.

It does not follow that the method can stop at the first draft: a kept first draft has had no check of its claims against the candidate file, and these judges do not hear how a sentence is built. **To settle:** writers under a method that checks claims and reads the page whole on the first draft and starts no reader, against a control written the same day; and a person's reading of pairs.

## Test 3: the screener's seat

**Fixed beforehand** (`round-3/t3/LINES.md`), from the plan page: the same page within 0.3 of a rank on a second asking; a page written for another post more than a rank worse.

The seat is the recruiter who reads every application first, can refuse and cannot hire, and names the three that go forward and the order of the rest. It runs as a wrapper over the lab's judge tool that changes the role, the note and how much of each CV is shown. Two amounts were tried: `top`, the first 17 non-blank lines of each of the ten CVs, which is what the lab's judge tool already takes as the top of a page, and `whole`. Pages: round 1's CVs.

| | top | whole |
|---|---|---|
| Two askings of 8 pages differ by | 0.13 | 0.13 |
| 4 pages for another post rank worse by | 2.55 | 2.45 |
| The manager's seat ranks the same 4 pages worse by | 2.2 | 2.2 |
| Rank correlation with the manager's seat's ranks of 28 and 29 November, 34 posts | 0.77 | 0.86 |
| Posts where the two differ by more than half a rank | 14 | 4 |
| A judge costs | 8 cents | 18 cents |

**Both amounts hold both lines.** Shown whole CVs, the recruiter ranks as the manager does: the role changes little, and that amount is the manager's seat under another name.

The top amount is a different measure. Across posts it differs from the manager's seat by more than half a rank on 14 of 34. Within a post, four versions of each of 16 posts' pages (the first draft, the final page, and test 8's J and W) were ranked in both seats, and the two seats' differences between versions go together at only 0.16 to 0.25. A difference between two versions spreads about twice as wide before the top seat (standard deviation about 0.7), so a test of 16 posts shows about 0.35 there.

**To settle:** a person who screens applications ranks three piles (`round-3/t3/person/`). Until then the seat is known to be steady and to follow the post, and not to read as a person does.

## Test 8: the judge's last edit

The owner's question: once a judge has given its verdict, the room need hide nothing from it, so can it make the last edit? **Fixed beforehand** (`round-3/t8/LINES.md`): an arm betters the final page where its mean loss is below zero by more than two standard errors; two arms are told apart on the same rule.

The page under test is the final page of each of the 16 posts. Arms:

- **J.** A judge ranks the page among nine other candidates' pages. Its session is continued, and it rewrites the CV keeping to what the CV states.
- **W.** The same judge, continued separately from the same verdict, says what should be different. A writer holding the candidate file revises the page from that: one session of four to nine minutes, which checks what it changed against the file and starts no reader or judge.
- **N**, added after J and W were ranked and before its own judges ran. A judge is sent what the method's own judges are sent, the advertisement and two versions of the candidate's page, and no other candidate. Continued, it says what should be different, and the same writer run revises from that.

| Difference in rank, 16 posts | Mean | S.e. | Better, level, worse |
|---|---|---|---|
| W less final page | −0.53 | 0.12 | 13, 2, 1 |
| N less final page | −0.45 | 0.10 | 13, 3, 0 |
| J less final page | −0.10 | 0.06 | 9, 1, 6 |
| J less W | +0.43 | 0.10 | |
| N less W | +0.07 | 0.10 | |

**W and N better the final page. J is not shown to: the comparison was undecided at ten judges a page, the lines allowed one further round of ten, and it stayed inside two standard errors. The writer's edit beats the judge's. N and W are not told apart; a difference of 0.2 would have shown.**

Beside it:

- W gains as much on the three piles its adviser never saw as on the one it read.
- The gain is larger where the final page stood low: about 0.8 to 0.9 on the five posts ranked 3 or worse, 0.3 to 0.4 on the rest.
- Sonnet judges in the same seat: W 0.31 better than the final page (standard error 0.10), N 0.30 better (0.12), J 0.12 better (0.05). Post by post their gains go with the Opus judges' at 0.6.
- Before the screener's top seat J is 0.63 better and W 0.86 (standard errors 0.17). The judges' edits rewrite the opening, which is all that seat sees.
- No J page has a figure or name its source lacks. A reader listed 26 statements over the 16 pages that say more than their source; the common one is an opening that turns one past instance into a standing description of the candidate.
- A reader holding the candidate file set every statement the writers added against it: 352 of 379 are stated in the file or follow from it. Of the other 27, twenty come from entries the candidate holds back until a form or a post asks about their subject. The reader was not given the advertisement, so it marked each of them unsupported; the writers' registers show that for several the advertisement does ask, and that in four rooms the writer gave such a fact on the judge's remark alone, flagged for the candidate. The request put to the writers had called the judge the person the post reports to, which a judge the method starts is not. Two go against a ruling of the candidate's, three rest on nothing in the file, and two go past what it says. Without the pages carrying any unsupported statement, W is 0.30 better and N 0.41.
- A pair adviser costs about 26 cents and a writer's edit about 2 dollars, on a CV of about 11.

What it means: the gain comes from what the judge says the post needs and the page does not show, where the candidate file holds it. The judge's own rewriting can only rearrange the page. And the advice is worth as much from a judge who has seen no other candidate, so the step needs nothing the method lacks: E's judges, who compare two versions of the page, can be asked after their verdict.

What it is not: an improvement, by the roadmap's rule. No text of the method was changed and no writer ran the whole method with the step in it. Every judge is a model. **To settle:** a version of the method in which E's judges are asked what should be different after their verdict and the third version is made from the answer; writers under it and under the method as it stands on the same posts and day; and a person's reading of pairs. The writers' registers of that run will show whether a fact the candidate holds back is still given on a judge's remark when the writer knows the remark is a judge's.

## Continuing a sealed judge

Three things a later round will meet, each found by the pilot on one post before the batch:

- A call that resumes a session in its room loads the office's plugins, which the first call in a fresh home does not: the continued turn then holds the office's methodology. Clearing the room's plugin folder before every call keeps them out, and a continued turn counts only with no hook in its record.
- A resumed session keeps the system prompt of its first request whatever the resuming call passes, unless the call turns the prompt's snapshot off.
- A request that asks a judge what it looked for and what counted against the candidate as it read is stopped by the API's safeguard as a request for the model's reasoning. Asking what should be different on the page is not.

A page from outside the method (a judge's rewrite) has to be returned in the CV's own markup and set under the source page's template, or it is typeset differently and ranked on that.

## Records

Outside folder, local git, under `round-3/`:

- `src/`: every page as markdown, with `sources.tsv` and `REPAIRS.md` (one first draft's markup repaired).
- `rank1/`, `rank2/`: the manager's seat's judges; `queue.sh`, `report.py` (tests 1 and 8), `seat-report.py` (any seat, and one seat against another).
- `t1/`: `LINES.md`, `RESULTS.md`, `results.tsv`.
- `t3/`: `LINES.md`, `RESULTS.md`, the role and notes, `screen.py`, `screen-page.sh`, `queue.sh`, `report.py`, the lists, `top/`, `whole/`, `manager/`, `person/`.
- `t8/`: `LINES.md`, `RESULTS.md`, the wording put to judges and writers, `advise.sh`, `advise-pair.sh`, `write.sh`, `check-pages.py`, `advisers/`, `advisers-pair/`, `writers/`, `widening/`, `standing/`, `standing-N/`, `seat-sonnet/` with `model-judge.py`, and `pilot-1/`, the first attempt.
