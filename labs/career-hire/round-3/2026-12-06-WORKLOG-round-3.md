# Round 3: the judges comment, and the writer revises

Round 3 ran on 6 and 7 December 2026 and is closed. It changed one thing in the method (`770849ff`): before the third version of a page, four judges are each shown the advertisement and the second version and say what should be different on it, and the writer revises from all four comments. No judge picks between two versions of the page. Baseline: the method at `de83b70f`. The round ran two tests from its plan (tests 1 and 3 below), one its plan did not list (test 8), and a retest of test 8's step in the form the method now has. Paths starting `round-3/`, `round-2/` or `tools/` are in the outside folder, `/var/local/aesop/sales-voice`.

## What the round kept

| Dimension | Kept | Result |
|---|---|---|
| The judges' comments, put to the writer, in place of the judges picking between two versions | yes, `770849ff` | an edit made from four judges' comments ranks 0.28 better than the final page ranked the same night, over 16 posts, standard error 0.09 |
| What the readers of E, the method's fourth phase, add to a page (test 1) | open | the page a run ends on ranks where its first full draft ranked: 0.01 over 16 posts, standard error 0.09 |
| A screener's seat among the judges (test 3) | built; open | steady, and it follows the post; shown the top of each CV it measures something the manager's seat does not; no person has ranked a pile |

What is open, and what the round did not test, is in `HYPOTHESES.md` at the lab's top level. How the method writes a CV after the change, with what the lab has measured of it, is in `how-hire-writes-a-cv.html` beside it.

**Why the pick between versions went.** The owner's reason decided it: the pick was there to catch a run whose readers had made the page worse, and a judge does not hear the machine-sounding sentences those readers repair. The round measured the same from its side: shown a first draft and a final page, judges picked the final page 15 times of 16, and in 72% of 794 earlier rounds they had picked the later version, while the two versions rank level among other candidates' pages.

**What the change was tested as.** An edit of final pages, by a writer given the candidate file and the first writer's records. No writer has yet run the whole method with the step in it.

Every judge ran as round 1's did: a fresh `claude -p` session in a sealed room, signed in with the token of the judges' own account, on Opus, told it is the person the post reports to (the manager's seat) unless said otherwise. A page is ranked by ten of them, on the four piles of nine other candidates' pages that the post has. The owner asked for these judges in place of round 2's subagent judges so that they were billed to the judges' account. Spent on that account, in dollars at API prices: about 550 on 6 December, of which 445 on 3,520 ranking judges, 67 on 32 writer sessions, 22 on advising judges and 14 on readers; and about 130 on 7 December. None of it is a share of a weekly allowance, which nothing here recorded.

## Test 1: first full draft against final page

**Fixed beforehand** (`round-3/t1/LINES.md`): a room's loss is its first draft's rank less its final page's, so above zero the later work helped; E's readers and judges add less than 0.26 of a rank where the mean loss plus 1.645 standard errors is under 0.26.

For each of round 2's 24 rooms (16 under the cost bundle, 8 under the method as it stands, the 8 being second rooms of 8 of the posts) the first full draft and the final page were built from markdown the same way and ranked. Each first draft is word for word the copy its writer saved for the first reading.

Over 24 rooms the mean loss is +0.04, standard error 0.07. Over the 16 posts: +0.01, standard error 0.09, bound 0.16. **The line is met: the later work adds less than 0.26 of a rank before these judges.** The first eight rooms to be ranked, the bundle rooms of the draw's first eight posts, had given +0.20; the other sixteen brought the mean down to +0.04.

Beside it:

- A count made on 6 December over 16 of the rooms (`examine-effect-2026-12-06/` in the outside folder) gives, for each, how many statements about the candidate its later versions cut or weakened. A room's loss goes with that number at +0.64: where E took more off, the final page did better against its own first draft.
- Sixteen of the method's own kind of judge, shown a post's first draft and final page as a pair, chose the final page 15 times. A pair's winner and a page's standing among other candidates are different measures, as round 1 found between texts.

It does not follow that the method can stop at the first draft: a kept first draft has had no check of its claims against the candidate file, and these judges do not hear how a sentence is built. **To settle:** writers under a method that checks claims and reads the page whole on the first draft and starts no reader, against a control written the same day; and a person's reading of pairs.

## Test 3: the screener's seat

**Fixed beforehand** (`round-3/t3/LINES.md`), from the round's plan: the same page within 0.3 of a rank on a second asking; a page written for another post more than a rank worse.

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

The top amount is a different measure. Across posts it differs from the manager's seat by more than half a rank on 14 of 34. Within a post, four versions of each of 16 posts' pages (the first draft, the final page, and test 8's J and W) were ranked in both seats, and the two seats' differences between versions go together at only 0.16 and 0.24, and at -0.11 for the writer's edit. A difference between two versions spreads about twice as wide before the top seat (standard deviation about 0.7), so a test of 16 posts shows about 0.35 there.

**To settle:** a person who screens applications ranks three piles (`round-3/t3/person/`). Until then the seat is known to be steady and to follow the post, and not to read as a person does.

## Test 8: the judge's last edit, 6 December

The owner's question: once a judge has given its verdict, the room need hide nothing from it, so can it make the last edit? **Fixed beforehand** (`round-3/t8/LINES.md`): an arm betters the final page where its mean loss is below zero by more than two standard errors; two arms are told apart on the same rule.

The page under test is the final page of each of the 16 posts. Arms:

- **J.** A judge ranks the page among nine other candidates' pages. Its session is continued, and it rewrites the CV keeping to what the CV states.
- **W.** The same judge, continued separately from the same verdict, says what should be different. A writer holding the candidate file revises the page from that: one session of four to nine minutes, which checks what it changed against the file and starts no reader or judge.
- **N**, added after J and W were ranked and before its own judges ran. A judge is sent the advertisement and two versions of the candidate's page, and no other candidate, and says which it would call on. Continued, it says what should be different, and the same writer run revises from that.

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
- What the writers added was set against the candidate file by a reader given the advertisement and the writer's register (the reader of 6 December had not been given the advertisement, and its count is set aside). Of 175 statements W's writers added, 164 are stated in the file or follow from it, 7 are not supported and 4 could not be told; of N's 215, 202, 9 and 4.
- A pair adviser costs about 26 cents and a writer's edit about 2 dollars, on a CV of about 11.

What it means: the gain comes from what the judge says the post needs and the page does not show, where the candidate file holds it. The judge's own rewriting can only rearrange the page. And a judge's comments are worth as much when it has seen no other candidate, so the step needs no other people's CVs in a consumer's folder.

The step went into the method after the retest below.

## The retest: four judges' comments, no pick between versions

**Fixed beforehand** (`round-3/t8/LINES.md`, its last section): the edit betters the final page where the mean difference over the 16 posts is below zero by more than two standard errors, the final page being ranked again the same night.

For each of the 16 final pages, four judges (two wordings of the request, two judges each) were shown the advertisement and the page and asked what should be different on it. One writer was given all four replies as judges' comments, told that a judge knows the candidate only from the page, and revised the page once.

| Difference in rank, 16 posts | Mean | S.e. | Better, level, worse |
|---|---|---|---|
| The edit less the final page ranked the same night | −0.28 | 0.09 | 11, 1, 4 |
| The edit less N of the night before | +0.04 | 0.08 | |
| The edit less W of the night before | +0.11 | 0.10 | |
| The final page, second night less first | −0.14 | 0.06 | |

**The line is met.** Four judges' comments are not told apart from one judge's. The same pages ranked 0.14 better on the second night, which is why an arm and its control are ranked the same night.

Beside it:

- All 64 judges and all 16 writers ran clean.
- Of 184 statements the writers added, 163 are stated in the candidate file and 21 follow from it; none is unsupported.
- Two facts the candidate holds back until a post asks went on a page, on posts 16 and 24, each on the advertisement's own words as well as the judges' comments. None went on a page on the comments alone.
- No page was given a line under the name.
- Cost: 8 dollars on the 64 judges, 35 on the writers, 65 on ranking.

The change is `770849ff`: three sentences of the stop rule replaced, the opening of section 4 and one line in it, two requests under `tools/briefs/` and `examine.py comments`. The method's text went from 6,645 to 6,673 words.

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
- `t8/`: `LINES.md`, `RESULTS.md`, the retest's `comment.sh`, `commenters/`, `standing-2/` and `results-c.tsv`, the wording put to judges and writers, `advise.sh`, `advise-pair.sh`, `write.sh`, `check-pages.py`, `advisers/`, `advisers-pair/`, `writers/`, `widening/`, `standing/`, `standing-N/`, `seat-sonnet/` with `model-judge.py`, and `pilot-1/`, the first attempt.
