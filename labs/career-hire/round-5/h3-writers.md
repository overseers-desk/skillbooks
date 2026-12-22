# Round 5, h3: who writes the CV

**State, 22 December 2026:** the two Codex columns are written and ranked, and neither passes. Opus 4.8 is still writing. The runs are on the round's start commit, since the judges' test (h1) did not hold; the control is the baseline, two CVs for each of the same eight posts, 01, 29, 09, 31, 08, 23, 16 and 34.

**The answer so far.** Written by either Codex model, the CV ranks about a place worse among ten than when Opus 5.5 writes it, in both seats, and costs about half. Neither writes h2's CVs.

## The question

Whether a CV ranks better, or as well for less money, when another model writes it. The owner on 22 December: "h3 should be testing 2 codex models and opus 4.8 into matrix for writing", and of the round's order, "the hypothesis that codex does better in writing or in judge or both appear to be the top. because it affects how everything else runs."

| Column | Writer | How it is reached |
|---|---|---|
| Control | Claude Opus 5.5, medium effort | an agent of the agent that runs HIRE (the runner) |
| 1 | gpt-6.2-sol, medium effort | a Codex session, given a message at a time by `bin/writer.py` |
| 2 | gpt-6.1-terra, medium effort | the same |
| 3 | Claude Opus 4.8, medium effort | an agent of the runner, of a type whose definition names the model; the runner is a process of its own |

The owner ruled out astra, OpenAI's dearest model, as a writer: "no astra is too expensive, choose another suitable for CV writing". The two Codex models are the directing session's choice. OpenAI's own price page, read on 22 December, gives gpt-6.2-sol at 2 dollars a million tokens in and 10 out, and gpt-6.1-terra at 1 and 5; Opus 5.5 is at 4 and 20, and Opus 4.8 at 5 and 25.

The writer is the only job that changes. The runner, the judges and the sentence readers are the control's, on Opus 5.5. The posts, the rooms and the ranking are the round's.

## How a Codex writer is run

Branch `round-5-h3-writers` adds one file to the pipeline, `bin/writer.py`, and changes none. It sits on the round's start commit; `round-5-h3-writers-on-h1` is the same with h1's version merged in, for use if h1 holds. The runner writes each of the writer's messages as a file and runs one command, the same each time. The command hands the message to the writer's session, waits, and prints the reply. A step that ends without a reply is given once more, and then the run stops.

- **What it can reach.** Its sandbox reads and writes the writer's room and reads the system's programs. The rest of the candidate's files, the lab and the pipeline are closed to it. It can search the web, as the control's writer can.
- **What it is given.** The words the control's writer is given, with two differences. One sentence is added: Codex cuts the middle out of any output longer than about 40,000 characters, and the candidate file is longer, so the writer is told to read it in parts. In the first trial neither Codex writer had been shown the whole file by the time it wrote its brief, while the one Claude writer of round 4 that was looked at had read it whole. With the sentence, gpt-6.1-terra read all 1,325 lines. The block that the office requires at the head of a message to an agent is absent, because a Codex session is not started as an agent.
- **What it is not handed.** In every room of the round the candidate's family file is cut to the three values the candidate file points to. In a Codex writer's room the description of the candidate is cut as well, since the room goes to another company. Its keys `calendar`, `email_conventions`, `naming_conventions`, `jerez_house`, `family` and `living_pattern` are left out whole; under `identity`, `lives_in`, `pypi_username` and `culture-background`; under each business, `directors`, `repositories`, `operating_entity`, `slug`, `mail_domain`, `database` and `role`; and under the present roles, `pitch_deck`. Its comments go too. Everything the candidate file points to in it stays. The description had gone whole to the four trial runs before this was seen, as it had to round 4's Codex writers.

## How the Opus 4.8 writer is run

The writer is an agent of the runner, as the control's is. An agent can be started on Opus 4.8 only through an agent type whose definition names that version, since the call itself can say no more than "opus". The type is `writer-opus-4-8`, with the standing instructions of the general-purpose agent the control's writer is.

The runner of this column is a process of its own, `claude -p` held to Opus 5.5, where the other columns' runners are agents of the directing session. Both other ways were tried and failed:

- **From the directing session.** It runs on Fable, where an office rule refuses an agent start that names no model, and a model named in the call replaces the type's own.
- **From this test's session.** It runs on Opus 5.6. The runner began on 5.5, went on as 5.6 when it was woken after the writer's second step, and the four judges it then started ran on 5.6.

Under the runner held to 5.5, a trial through the choice of approach had the writer on 4.8 and the runner and all four judges on 5.5, a resumed run included. A wrong version would not show in a CV, so the record gives, for every run of this column, the version read from the transcripts of the runner, the writer and the readers.

A process of its own loads the office's session-start text, rules on prose among it, and an agent does not. So this column's runner has read that text and its writer has not. The runner writes one thing the writer reads, the sentence on what was said for and against the approach chosen.

## Lines, fixed before any CV

From the round's plan, on the mean over the posts, each column against its control, the mean of a post's two baseline CVs:

| Result | Decision |
|---|---|
| At least 0.49 of a place ahead in the screener's seat, no more than 0.3 behind in the manager's, every room finished with no hand in it, and the form within range | It writes h2's CVs, and its CVs here are h2's control |
| More than 0.3 behind in either seat | It does not write |
| Anything between | No gain shown at this size. Opus 5.5 goes on writing, and the figures, dollars included, go to the row in `HYPOTHESES.md` for the owner |

If two columns pass, the one further ahead in the screener's seat writes h2.

**The form within range** is read on the final CVs, against the 92 comparison CVs other people wrote. The column's mean of "I", "my", "me", "myself" and "mine" is no more than 1.07 per 100 words, their 90th percentile, and no more than one CV speaks of the candidate as "he". The second half is this test's addition to the plan. In round 4's study Opus 4.8 wrote "he built" in all five of its first drafts that were low in "I", and judges hardly hear such a fault in rank.

**Claims.** A CV can rank better by claiming more than is true, and the judges cannot see it. Before a column that passes writes anything further, its final CVs and its control's are read against the candidate file by fresh readers who are not told which is which. A column with more unsupported claims than its control does not pass.

**A step not done is not a result.** `check.py` in the outside folder reads each room's own records: whether the writer got each step's words as written, in one session; which files it wrote in each step; whether the four versions differ from one another; the model its records name; and what it opened outside its room. A room that fails is run again once.

### What eight CVs a column can say

Written after the second baseline was ranked and before any CV of this test was.

Two CVs written under one text for one post differ in rank with a standard deviation of 0.85 of a place in the screener's seat and 0.98 in the manager's. If a column's writer were exactly as good as the control's, its mean over eight posts, set against the mean of two baseline CVs a post, would still fall away from zero with a standard error of about 0.26 of a place in the screener's seat and 0.30 in the manager's. So:

- **A pass is not proof.** A gain of 0.49 is about 1.9 standard errors. A writer no better than the control's would reach it about three times in a hundred, and one of three such columns nearly one time in ten. A column that passes writes h2's CVs, as the plan says, and will be called better only if its gain also stands two standard errors clear, counted from its own eight differences.
- **A failure by the manager's line alone is not proof either.** The line of 0.3 is one standard error there, so an equal writer would fail it about one time in six.
- **"Level" will not be claimed.** A mean near zero leaves room for a true loss of about half a place in either seat. It will be reported as no difference shown, with that room stated.
- **One post says nothing.** The eight differences are given, and none is read alone.
- **Length goes with the writer.** The Codex CVs are much shorter than the control's (below). The test cannot tell a rank owed to that from one owed to anything else in the writing.

## What the Codex columns wrote, before their ranks

| | Control, first set | gpt-6.2-sol | gpt-6.1-terra |
|---|---|---|---|
| Runs finished with no hand in them | 8 of 8 | 8 of 8 | 8 of 8 |
| Words in the final CV, mean (range) | 663 (533 to 795) | 374 (348 to 420) | 500 (356 to 610) |
| Words of the final CV as a share of the first draft's | 0.68 | 0.62 | 0.78 |
| "I", "my", "me", "myself", "mine" per 100 words | 0.09 | 0 | 0.35, and 1.33 on post 08 |
| CVs that speak of the candidate as "he" | 0 | 0 | 0 |
| Dollars a CV | 8.48 | 4.85 | 3.96 |
| of which the writer | 4.06 | 1.23 | 0.32 |

Every one of the sixteen kept one session, got each step word for word, made four versions that differ, and opened nothing outside its room. Both columns are within the form's range. The dollars of the Codex writers are at OpenAI's list prices; they ran on a subscription.

**The sentence readers were less blind here.** They are not meant to see the advertisement. The writer's prompt asks for each line of the brief to be marked with its source, and all sixteen Codex briefs put a file's path into the line that says who reads the CV, which goes into the sentence readers' prompts. No brief of the sixteen baseline CVs did. In 5 of the 16 runs a reader followed the path: 10 of the 64 sentence readers opened the listing, and 2 of those the candidate file.

## What the Opus 4.8 column wrote, before its ranks

| | Control, first set | Opus 4.8 |
|---|---|---|
| Words in the final CV, mean (range) | 663 (533 to 795) | 570 (488 to 643) |
| "I", "my", "me", "myself", "mine" per 100 words | 0.09 | 0.13, all of it in post 01's CV |
| CVs that speak of the candidate as "he" | 0 | 4 (08, 09, 16, 29) |
| CVs that give a visa category, which the candidate file gives only where the employer asks or does not sponsor | 0 | 4 (01, 08, 16, 34) |
| Dollars a CV (range) | 8.48 (7.22 to 9.27) | 12.22 (9.83 to 15.13) |
| of which the writer | 4.06 | 7.34 |

**The column is outside the form's range.** The line fixed before any CV allows one CV that says "he", and four do. So it does not pass, whatever its ranks. It is the fault round 4's study found in this writer.

**Four of the eight runs finished with no hand in them.** Posts 08, 16, 23 and 34 did. Posts 09, 29 and 31 were carried on once and post 01 twice. Each time the cause was how this column's runner is started: an office hook that refuses a third reader at one time to the main session of a process, and a limit of ten minutes on waiting for an agent. Both were mended for the runs that had not started. The message that carried a run on was the same for all and said nothing of the CV.

**Two writers read what no writer is handed.** Before writing the brief, on posts 01 and 09, the writer opened the live pipeline's files, which the repository's notes for AI sessions name: the forms of a run's files on both, and on 09 also the text for whoever runs HIRE, which says how a CV will be judged. No writer of the sixteen baseline CVs did. The ranks are given with these two posts and without them.

**Two of the eight did not typeset as written.** The CVs for posts 16 and 34 each hold a horizontal rule that the candidate's page style does not define. The copies that were ranked carry one added line that defines it, and no word of either CV is changed.

## The ranks of the Codex columns

Places among ten, 1 being first; eight judges a CV in each seat. A column is set against the mean of a post's two baseline CVs. The standard error is of the column's own eight differences.

| | Baseline, two sets | gpt-6.2-sol | gpt-6.1-terra |
|---|---|---|---|
| Screener's seat, mean place | 2.56 and 2.86 | 3.84 | 4.03 |
| behind the baseline by | | 1.13 (0.29) | 1.32 (0.33) |
| Manager's seat, mean place | 3.25 and 3.14 | 4.27 | 4.13 |
| behind the baseline by | | 1.07 (0.16) | 0.93 (0.24) |
| Judges with this CV among their first three, of 64, screener's and manager's | 46 and 41, mean of two sets | 29 and 22 | 29 and 25 |

Each column is behind by more than two of its standard errors in both seats, and behind each baseline set taken alone. Under this pipeline, read by these judges, both are worse writers of this CV than Opus 5.5 is.

**What the CVs lack.** The judges do not say. They explain only their first three choices, and where they name this CV they praise and doubt the same things in every set: 38 engineers, agents in production, the bank work, the small scale of the recent work. The CVs show a difference. Of the facts looked for, the ones that tell this candidate from another CTO are the ones the Codex writers left out:

| CVs that carry the fact | Baseline, of 16 | sol, of 8 | terra, of 8 |
|---|---|---|---|
| The bank trade was announced as the first between two independent banks | 16 | 0 | 0 |
| More than 100 enterprise clients | 8 | 0 | 0 |
| Chairs the board, or is the largest shareholder | 8 | 1 | 0 |
| Defence of the agents against prompt injection | 12 | 0 | 1 |
| About 1,000 failures, or 100 kinds of them | 16 | 3 | 5 |
| The status line, on citizenship and residence | 16 | 1 | 7 |
| 38 engineers; the Wells Fargo trade; the degree | 16 | 8 | 8 |

All of these stand in the candidate file, which every writer was given. That the omissions cost the places is likely and not shown: the shorter CVs lack other things too, and no CV was ranked with the facts put back.

**Why they left them out.** The first two were absent from every first draft, so no reader or judge had them cut. The writers' own `selection.md` and checks of claims give reasons, on most posts, and the reason is caution. The count of enterprise clients is given for 2020 to 2025 and the candidate left the post in 2023, so they would not use it. Any claim to be first or largest they put aside as a superlative with no source a reader could open. For the bank trade the candidate file does name such a source, a newspaper's report of 2016, and every baseline CV used the claim. The writer's prompt says that a superlative needs a source a reader could open and that every claim is checked; the Codex writers read those sentences more strictly than Opus 5.5 does.

**What was checked against it.**

- *The sentence readers that saw the listing.* Without the five runs where one did, sol is behind by 1.68 and 1.24 and terra by 1.15 and 0.93, screener's and manager's. The gap does not come from them.
- *Judges of the writer's own family.* All are Opus 5.5. The only test of such a favour, round 4's, is two posts, and what it saw was at most half a place, on one of them. The gap here is twice that. It is not ruled out as a part of it; ranking the same CVs before a Codex judge would show, and was not done tonight, since it could not change who writes h2.
- *Judges who could tell which CV was ours.* The same for every set.

## What could produce the result without the hypothesis

- **The route, for Codex.** The control's writer starts with the repository's notes for AI sessions and the index of the directing session's memory in its context, some of it on how CVs are judged. An agent asked on 22 December what it had been started with listed them. A Codex writer holds none of it, and has Codex's own standing instructions in their place. So these two columns measure a model together with the program that runs it. The Opus 4.8 writer is an agent as the control's is and starts with the same notes; its model and one line naming it differ, and its runner as said above.
- **Effort.** "Medium" is each company's own word, and nothing says the two are alike.
- **The readers' own taste.** Every judge, sentence reader and ranking judge is Opus 5.5, the control's own model. Round 4 looked for a judge's favour to its own vendor's writing on two posts and found none it could show: 0.50 of a place on one and 0.12 the other way on the other. A Codex column that ranks behind may owe part of that to its readers.
- **Commit subjects.** An agent started in this repository is shown the latest five commit subjects, and the baseline's writers on posts 01, 08, 09, 29 and 31 were shown some that told of the opening's form. From the start of this test's runs the subjects say nothing of the tests. A second baseline CV for each post is being written under the same clean subjects. The lines are read against the mean of each post's two baseline CVs, since what the first set's writers were shown concerns the opening and not who writes; each set is also reported apart. This was decided before any rank of this test existed. A Codex writer is shown no subjects.
- **Judges who may know which CV is ours.** The ranking judges are agents of a session in this repository, and several wrote that one candidate of the ten is linked to the workspace. It is the same for every CV of the round, so it cancels between columns, but it may press all ranks toward one another.
- **A CV already sent, in every column.** The row of the register of posts that each writer is handed says that this application was submitted, and writers build their brief on it. Every CV of the round is therefore written as a second document to a reader who holds a first.
- **One CV a post.** How far two CVs by one writer for one post differ is not known, so a single post's difference says nothing.

## Where things are

Outside folder: `/var/local/aesop/career-hire/round-5/h3-writers/`. `tree/` is the branch's worktree. `blocks/` holds the paragraph on the writer that each column's runner is given, made from the round's shared one by `make.py`. `check.py` prints a room's record as above, with its dollars. `build.py` builds the rooms, and `run-opus-4-8.sh` runs one CV of that column. `runs/` holds each run's launch text and, in `place`, the path of its room; a Codex writer's messages, events and replies are in a folder beside its room, `<room>-writer/`. The trials are the runs named `trial`, on a post that is not among the round's eight.
