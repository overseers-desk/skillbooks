# Round 5, h3: who writes the CV

**Closed, 22 December 2026.** Opus 5.5 stays the writer. No other writer passed the lines fixed before any CV, and h2's CVs are written by Opus 5.5.

| Writer | Dollars a CV | Behind Opus 5.5 in the screener's seat | Behind it in the manager's seat | Passed |
|---|---|---|---|---|
| Opus 5.5, the control | 8.48 and 8.39, two sets | | | |
| gpt-6.2-sol | 4.85 | 1.84 of a place (standard error 0.48); first ranking 1.13 (0.29) | 1.44 (0.31); 1.07 (0.16) | no: behind in both seats |
| gpt-6.1-terra | 3.96 | 1.66 (0.41); 1.32 (0.33) | 1.31 (0.20); 0.93 (0.24) | no: behind in both seats |
| Opus 4.8 | 12.22 | 0.28 (0.47); 0.16 (0.36) | 0.12 ahead (0.33); 0.01 ahead (0.23) | no: four of eight runs were carried on by hand, and four CVs call the candidate "he" |

Places are among ten CVs, eight posts, one CV a post from each writer against two from Opus 5.5. The CVs were ranked twice. The figure given first is from judges that could not tell which CV was the candidate's, two a CV in each seat. The one after it is from the first ranking, eight a CV in each seat, where some could.

**The two Codex models.** Under this pipeline, read by these judges, each writes this CV between one and two places worse than Opus 5.5, for about half the money. This is said with confidence: it holds in both rankings, in both seats and against each set of control CVs alone, by more than three standard errors every time. It is said of the model together with the Codex program that runs it. It is not said that they write other things worse, nor that another prompt would not close the gap: they left out, from caution, facts that the control's CVs carried.

**Opus 4.8.** No difference in rank from Opus 5.5 is shown, at nearly half as much again in dollars. It is not said that the two are level. By its own spread the column leaves room for a true place from over half a place ahead to more than a whole one behind in the screener's seat, and up to three quarters of a place either way in the manager's. It writes "he" in half its CVs, as it did in round 4, and that did not show in rank.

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
- **What it is not handed.** In every room of the round the candidate's family file is cut to the three values the candidate file points to. In a Codex writer's room the description of the candidate is cut as well, since the room goes to another company. Its keys for the calendar, the house, the family, where the candidate lives in the year, and the office's conventions are left out whole; under `identity`, `lives_in`, `pypi_username` and `culture-background`; under each business, `directors`, `repositories`, `operating_entity`, `slug`, `mail_domain`, `database` and `role`; and under the present roles, `pitch_deck`. Its comments go too. Everything the candidate file points to in it stays. The description had gone whole to the four trial runs before this was seen, as it had to round 4's Codex writers.

## How the Opus 4.8 writer is run

The writer is an agent of the runner, as the control's is. An agent can be started on Opus 4.8 only through an agent type whose definition names that version, since the call itself can say no more than "opus". The type is `writer-opus-4-8`, with the standing instructions of the general-purpose agent the control's writer is.

The runner of this column is a process of its own, `claude -p` held to Opus 5.5, where the other columns' runners are agents of the directing session. Both other ways were tried and failed:

- **From the directing session.** It runs on Fable, where an office rule refuses an agent start that names no model, and a model named in the call replaces the type's own.
- **From this test's session.** It runs on Opus 5.6. The runner began on 5.5, went on as 5.6 when it was woken after the writer's second step, and the four judges it then started ran on 5.6.

Under the runner held to 5.5, a trial through the choice of approach had the writer on 4.8 and the runner and all four judges on 5.5, a resumed run included. A wrong version would not show in a CV, so it was read from the transcripts of all eight runs: the writer on claude-opus-4-8, and the runner, judges and readers on claude-opus-5-5, throughout.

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

## The ranks, judged first

Places among ten, 1 being first; eight judges a CV in each seat. A column is set against the mean of a post's two baseline CVs. The standard error is of the column's own eight differences.

| | Baseline, two sets | gpt-6.2-sol | gpt-6.1-terra | Opus 4.8 |
|---|---|---|---|---|
| Screener's seat, mean place | 2.56 and 2.86 | 3.84 | 4.03 | 2.88 |
| behind the baseline by | | 1.13 (0.29) | 1.32 (0.33) | 0.16 (0.36) |
| behind each set alone | | 1.28 and 0.98 | 1.47 and 1.17 | 0.31 and 0.02 |
| Manager's seat, mean place | 3.25 and 3.14 | 4.27 | 4.12 | 3.19 |
| behind the baseline by | | 1.07 (0.16) | 0.93 (0.24) | -0.01 (0.23) |
| behind each set alone | | 1.02 and 1.12 | 0.88 and 0.98 | -0.06 and 0.05 |
| Judges with this CV among their first three, of 64, screener's and manager's | 46 and 41, mean of two sets | 29 and 22 | 29 and 25 | 45 and 44 |

The difference on each post, a minus being ahead of the control:

| Post | sol, screener's | manager's | terra, screener's | manager's | Opus 4.8, screener's | manager's |
|---|---|---|---|---|---|---|
| 01 | 1.38 | 1.19 | 0.75 | 0.56 | 1.12 | 0.31 |
| 29 | 1.69 | 1.50 | 1.44 | 1.38 | 1.06 | 1.25 |
| 09 | 1.69 | 1.44 | 3.44 | 1.81 | -0.56 | -0.44 |
| 31 | 2.12 | 0.88 | 1.38 | 0.75 | 0.25 | -0.50 |
| 08 | 0.81 | 0.44 | 1.19 | 0.81 | -0.06 | -0.56 |
| 23 | 1.50 | 1.19 | 1.12 | 0.19 | 1.12 | 0.56 |
| 16 | -0.12 | 0.44 | 0.25 | 0.06 | 0.25 | -0.19 |
| 34 | 0.00 | 1.50 | 1.00 | 1.88 | -1.88 | -0.50 |

**Opus 4.8 in parts.** Without posts 01 and 09, whose writers read the pipeline's own files, it is behind by 0.12 in the screener's seat (0.45) and 0.01 in the manager's (0.30). On the four posts whose runs had no hand in them it is ahead by 0.14 (0.63) and 0.17 (0.26). The four CVs that say "he" stand where the other four do, behind by 0.17 and 0.02 against 0.16 and -0.03. None of these tells it apart from Opus 5.5.


**What the CVs lack.** The judges do not say. They explain only their first three choices, and where they name this CV they praise and doubt much the same things in every set: the team led, AI agents in production, the work at a bank, the small scale of the recent work. The CVs show a difference. Of the facts looked for, the ones that tell this candidate from another CTO are the ones the Codex writers left out:

| CVs that carry the fact | Opus 5.5, of 16 | sol, of 8 | terra, of 8 | Opus 4.8, of 8 |
|---|---|---|---|---|
| A piece of work announced at the time as the first of its kind, with a newspaper's report as the source | 16 | 0 | 0 | 7 |
| The number of enterprise clients | 8 | 0 | 0 | 7 |
| A place on the company's board, or the largest holding in it | 8 | 1 | 0 | 4 |
| A defence built against a known attack on AI agents | 12 | 0 | 1 | 4 |
| The count of failures catalogued in production, or of their kinds | 16 | 3 | 5 | 8 |
| The status line, on citizenship and residence | 16 | 1 | 7 | 8 |
| The size of the team led | 16 | 8 | 8 | 7 |
| The best-known partner; the degree | 16 | 8 | 8 | 8 |

The facts themselves are in `facts-by-column.md` in the outside folder. All stand in the candidate file, which every writer was given. That the omissions cost the places is likely and not shown, since no CV was ranked with the facts put back. Opus 4.8 speaks for it: its CVs are not much longer than terra's, 570 words against 500, they carry the facts, and they are not behind.

**Why they left them out.** The first two were absent from every first draft, so no reader or judge had them cut. The writers' own `selection.md` and checks of claims give reasons, on most posts, and the reason is caution. The count of clients runs to a year after the candidate left the post, so they would not use it. Any claim to be first or largest they put aside as a superlative with no source a reader could open. For the first row the candidate file does name such a source, and every control CV used the claim. The writer's prompt says that a superlative needs a source a reader could open and that every claim is checked; the Codex writers read those sentences more strictly than either Opus does.

**What was checked against the Codex result.**

- *The sentence readers that saw the listing.* Without the five runs where one did, sol is behind by 1.68 and 1.24 and terra by 1.15 and 0.93, screener's and manager's. The gap does not come from them.
- *Judges of the writer's own family.* All are Opus 5.5. The only test of such a favour, round 4's, is two posts, and what it saw was at most half a place, on one of them. The gap here is twice that. It is not ruled out as a part of it; ranking the same CVs before a Codex judge would show, and was not done tonight, since it could not change who writes h2.
- *Judges who could tell which CV was ours.* The gap is wider, not narrower, before judges who could not (below).

## The ranks, judged again by judges that could not tell

About three in ten of the first ranking's judges wrote that they could tell which CV was the candidate's. Every agent started in this repository is handed its git block, and a file named there matched the CV's present employer. The owner asked on 22 December for the round's CVs to be judged again without it.

The new judges had the first ranking's prompts byte for byte, for the first two piles of each post, one judge a pile in each seat, on the same model and effort. A `claude -p` process with the variable that removes the git block started them as its reader agents. A judge that is such a process itself would be told more, not less: it is handed the user's address and the office's own text. All three tests' judges were started this one way, and the control's new ranks are from h1's session.

Of the first ranking's judges on these same 96 prompts, 16 said they had made the link. Of the new 96, none did.

| | Baseline, two sets | gpt-6.2-sol | gpt-6.1-terra | Opus 4.8 |
|---|---|---|---|---|
| Screener's seat, mean place | 2.62 and 2.81 | 4.56 | 4.38 | 3.00 |
| behind the baseline by | | 1.84 (0.48) | 1.66 (0.41) | 0.28 (0.47) |
| by the first ranking's same two judges | | 1.00 (0.43) | 1.00 (0.33) | 0.06 (0.46) |
| Manager's seat, mean place | 3.38 and 3.12 | 4.69 | 4.56 | 3.12 |
| behind the baseline by | | 1.44 (0.31) | 1.31 (0.20) | -0.12 (0.33) |
| by the first ranking's same two judges | | 0.94 (0.13) | 0.75 (0.38) | -0.19 (0.31) |

No decision changes. Both Codex columns stay behind in both seats, by more than before, and Opus 4.8 stays untold from Opus 5.5. Without posts 01 and 09 Opus 4.8 is ahead by 0.12 and 0.17.

The Codex columns' gap widened because both sides moved. On the same prompts, Opus 5.5's CVs came out better than before by 0.53 of a place in the screener's seat (0.21) and 0.31 in the manager's (0.21), and the Codex CVs worse by 0.12 to 0.31. Whether that is the link gone or the judges of another hour is not told: the two rankings differ in both, and no CV was judged both ways at one time.

## What could produce the result without the hypothesis

- **The route, for Codex.** The control's writer starts with the repository's notes for AI sessions and the index of the directing session's memory in its context, some of it on how CVs are judged. An agent asked on 22 December what it had been started with listed them. A Codex writer holds none of it, and has Codex's own standing instructions in their place. So these two columns measure a model together with the program that runs it. The Opus 4.8 writer is an agent as the control's is and starts with the same notes; its model and one line naming it differ, and its runner as said above.
- **Effort.** "Medium" is each company's own word, and nothing says the two are alike.
- **The readers' own taste.** Every judge, sentence reader and ranking judge is Opus 5.5, the control's own model. Round 4 looked for a judge's favour to its own vendor's writing on two posts and found none it could show: 0.50 of a place on one and 0.12 the other way on the other. A Codex column that ranks behind may owe part of that to its readers.
- **Commit subjects.** An agent started in this repository is shown the latest five commit subjects, and the baseline's writers on posts 01, 08, 09, 29 and 31 were shown some that told of the opening's form. From the start of this test's runs the subjects say nothing of the tests. The second baseline CV for each post was written under the same clean subjects. The lines are read against the mean of each post's two baseline CVs, since what the first set's writers were shown concerns the opening and not who writes; each set is also reported apart. This was decided before any rank of this test existed. A Codex writer is shown no subjects.
- **Judges who could tell which CV was ours.** In the first ranking about three in ten could. The second ranking took this away, and the result stands without it.
- **A CV already sent, in every column.** The row of the register of posts that each writer is handed says that this application was submitted, and writers build their brief on it. Every CV of the round is therefore written as a second document to a reader who holds a first.
- **One CV a post.** Two CVs by one writer for one post differ by nearly a place, so a single post's difference says nothing.

## Left for later

- **The same CVs before a Codex judge.** Every judge here is of the control's own model. A second ranking of the 40 CVs by a Codex model would show how much of the Codex columns' gap is the judges' taste. It would send the comparison CVs, which are other people's, to OpenAI, as round 4's test did; that is for the owner to weigh.
- **The Codex writers with the two sentences on claims made clearer.** If their caution is what costs them, a wording that says when a claim to be first may stand would close some of the gap, at half the price of a CV. It is a change to the writer's prompt, so its effect on Opus 5.5 is part of the question.
- **The pipeline within a writer's reach.** A Claude writer started in this repository can open the live pipeline's files, since the notes for AI sessions name them. Two of the eight Opus 4.8 writers did.
- **The brief's reader line.** A file's path in it leads the sentence readers to the advertisement they are not meant to see.
- **The body outline judges are shown.** It carried the writer's notes to itself in several runs, which the judges read under each opening.

## Where things are

Outside folder: `/var/local/aesop/career-hire/round-5/h3-writers/`. `tree/` is the branch's worktree. `blocks/` holds the paragraph on the writer that each column's runner is given, made from the round's shared one by `make.py`. `check.py` prints a room's record as above, with its dollars; `compare.py` gives the first ranking's figures from its own files. The second ranking is in `round-5/all/rejudge/h3/`, with `RESULT.md`, its replies and the script that started its judges. `build.py` builds the rooms, and `run-opus-4-8.sh` runs one CV of that column. `runs/` holds each run's launch text and, in `place`, the path of its room; a Codex writer's messages, events and replies are in a folder beside its room, `<room>-writer/`. The trials are the runs named `trial`, on a post that is not among the round's eight.
