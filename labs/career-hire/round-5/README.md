# Round 5: a baseline and three tests run in one night

Round 5 of the HIRE series opened with a baseline of its own and set three tests beside it: h1 on the pipeline's judges, h2 on the opening's form, h3 on who writes. Each test was carried by a session of its own, and a fourth session directed the round. It ran on 22 December 2026 with the owner away. This file is the round's index; each test has its own record beside it.

A rank here is a CV's place among the ten CVs of a pile, 1 being first, so a smaller figure is better and "behind" means a larger one. Each CV was ranked on four piles by two judges a pile, once by judges reading as the person the post reports to (the manager's seat) and once by judges reading as the recruiter, who are shown the first 17 non-blank lines of the typeset CV (the screener's seat). A line is the result fixed before a test as the one that would count.

## The answer

No test produced a CV that ranks ahead of the baseline's. Nothing met the line fixed for it, so no change went into the pipeline and there is nothing to combine and run again.

What eight posts can tell is the round's main finding. Two CVs written under the same text for the same post differ by nearly a whole place, so the mean of eight posts carries a standard error of about 0.3. A second baseline set of eight CVs ranked 0.11 ahead of the first in the manager's seat and 0.30 behind it in the screener's, with nothing changed. So over eight posts, with one CV a post, a difference under about 0.6 of a place cannot be told from chance, and the lines of 0.3 and 0.49 that were fixed beforehand were finer than the test could see.

| Test | Question | Verdict | Figures |
|---|---|---|---|
| Baseline | Where do CVs of the pipeline as it stands rank, and how far do two of them differ? | About third of ten on average, with room to move either way. | Sixteen CVs, two a post. Mean rank of the first and the second set: 3.25 and 3.14 in the manager's seat, 2.56 and 2.86 in the screener's. Two CVs of one text on one post differ with a standard deviation of 0.98 of a place (manager's) and 0.85 (screener's). 8.48 dollars a CV, 20 to 26 minutes, no hand in any run. |
| h1 (`h1-judges.md`) | Inside a run, do two judges in place of about eight give the same CV for less? | Cheaper. Rank not told apart from the baseline's; by the line fixed beforehand it does not hold. | The run's judges and the agent that runs it cost 2.17 dollars a CV against 3.15. Against the mean of each post's two baseline CVs: 0.02 behind in the manager's seat (standard error 0.11), 0.34 behind in the screener's (0.25); the line was 0.3 in each seat. Measured apart from rank, h1's single judge choosing among the writer's three approaches picked the approach the baseline's judges picked in 10 of 18 trials, so h1 would not keep that step. What h1 would keep saves about 0.3 dollars a CV and has not been run: one of the baseline's choosing judges goes on to read the first draft, and one judge comments on the second version in place of two. |
| h3 (`h3-writers.md`) | Does another model write the CV as well as Opus 5.5? | No. Opus 5.5 stays the writer. | gpt-6.2-sol, run through Codex: 1.07 behind in the manager's seat (0.16) and 1.13 behind in the screener's (0.29), at 4.85 dollars a CV. gpt-6.1-terra, run through Codex: 0.93 behind (0.24) and 1.32 behind (0.33), at 3.96. Both left out the facts that tell this candidate from another as superlatives without a source, where every baseline CV used them; their CVs run to 374 and 500 words against 663. Claude Opus 4.8: 0.01 ahead (0.23) and 0.16 behind (0.36), not told apart, at 12.22 dollars; four of its eight CVs say "he" of the candidate where a CV names no subject, which h3 had fixed beforehand as a fault of form. |
| h2 (`h2-opening.md`) | Does asking the writer twice, in a turn of its own each time, whether the opening is a paragraph or bullets improve the CV? | No gain shown; behind by more than the line allows, and not shown to do harm. The owner's hypothesis was not tested: he had not asked for turns, and meant the decision as one of those the writer makes inside the messages it already gets. | Against the second baseline set, before judges who could not tell which CV was the candidate's: 0.56 behind in the manager's seat (0.47), 0.75 behind in the screener's (0.55); one post makes much of both. The night's first judges: 0.00 (0.20) and 0.19 behind (0.43). 9.26 dollars a CV against 8.39. Asked before the draft, six of eight writers chose bullets; asked again after the sentence readers' reports, six of eight changed their answer; in two of the eight final CVs the opening is bullets where the baseline's is a paragraph. A separate check on the baseline's own CVs, with the opening's form switched and nothing else, moved the screener's rank by nothing measurable. |

Two findings would lower what a round costs. One judge a pile ranks a CV within 0.14 of a place (manager's seat) and 0.17 (screener's) of what two give, so the lab's ranking could use half its judges. And asked a second time, eight fresh judges repeat a CV's rank to about a tenth of a place: what separates two CVs is the CVs, so more posts help where more judges do not.

## What is open

A decision for the owner:

- **Whether a cheaper judging goes into the pipeline on cost alone.** There are two candidates. h1 as it ran costs about a dollar less a CV; its rank is not told apart from the baseline's, and its one judge chose a different approach from the baseline's judges in 8 trials of 18. The smaller change h1 would keep (one choosing judge reads the first draft as well; one judge comments in place of two) saves about 0.3 dollars a CV and has not been run. Rank cannot settle either on eight posts: `HYPOTHESES.md` puts 0.3 of a place in the screener's seat at about 32 posts.
- **Closing the round and its tag.** The three tests' branches are pushed and unmerged.

A second judging, done the same night by each test's own session (`round-5/all/rejudge/` in the outside folder):

- **All 56 CVs were judged again by judges that could not tell which was the candidate's**, two piles a post and one judge a pile in each seat, 224 judges, about 38 dollars. None of the 224 showed it could tell, where about three in ten of the first judging's judges had said so. No decision changed. h1: 0.16 of a place behind in the screener's seat (standard error 0.36) and 0.06 in the manager's, inside the 0.3 line that it had missed, and not settled either way. h2 against the clean set: 0.56 behind in the manager's seat (0.47) and 0.75 in the screener's (0.55). gpt-6.2-sol 1.44 and 1.84 behind, gpt-6.1-terra 1.31 and 1.66, Opus 4.8 0.12 ahead and 0.28 behind.
- **What knowing did.** The blind judges placed the candidate's CVs about half a place nearer first in the screener's seat and a quarter in the manager's, in every test alike, so differences between tests held better than levels. Judges who had said they could tell ranked him no differently from those of the same judging who had not. The two judgings are hours apart, and no cause is shown.
- **How the judges were kept blind.** A `claude -p` process started with `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1` and pinned to claude-opus-5-5 starts one launcher agent, and the judges are reader agents of that launcher. A judge that is itself a `claude -p` process is handed the account's email address and the office's session-start text even with the variable, which is the worse leak.
- **Four judges a CV is a coarse reading.** Standard errors grew from about 0.25 to about 0.4. Judge against judge on one pile differs by 0.52 of a place in the manager's seat and 0.88 in the screener's, so the saving pays where it is spent on more posts.

A hypothesis the round met and did not test as a change to the pipeline:

- **What the screener's seat is shown of the candidate's facts.** That seat reads 17 lines. In h2's check on the baseline's CVs, two posts moved by a place and more when the edit pushed a fact above or below the seventeenth line, while the form itself moved nothing. In h2's own CVs the two posts that moved most differ from their control in which facts the opening names. A third look came out untold: inside h1, one sentence giving the candidate's years was added to seven openings and ranked beside unchanged copies, for a gain of 0.20 of a place (standard error 0.18).

What a next round would do differently, from this one's measurements:

- Size a test on the spread measured here: sixteen posts or more, or two CVs a post, where a difference of 0.3 is to be told.
- Rank with one judge a pile.
- Start the directing session with `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1`, and keep commit subjects plain while writers run.

## Conditions of every result

- **In the first judging the judges could tell which CV was the candidate's.** No judge opened anything but its own prompt. A judge started as a reader agent in this repository is handed the repository's status by the harness, and about three in ten wrote that a file name there matched the present employer on one CV. It is the same for every CV of the round. The second judging above removed it; the figures in the table are the first judging's.
- **Writers were shown more than their input.** A Claude writer started as an agent begins with the repository's notes for AI sessions and its latest five commit subjects. For the first baseline set and h1, some of those subjects named the tests: five of the first set's eight writers had been shown that the opening's form was under test. The second baseline set, h3 and h2 were written with only a plain subject in view, and the second set is the control wherever the opening or the screener's seat is in question. h3's columns are set against the mean of both sets, since what the first set's writers saw does not concern who writes.
- **Every CV was written as a second application.** The candidate's record of each post, which a writer is handed as the research on file, says the candidate has already applied, and writers built their briefs on that.
- **Every agent's prompt opens with two lines the pipeline does not have**, a line naming the model and a request for a list of work left undone, because a gate of the directing session refuses an agent start without them. A writer run through Codex is not started as an agent and has neither.
- **One version of each model.** Every runner, judge and reader of every test, and every writer but h3's, ran on claude-opus-5-5, read from the transcripts. An agent's "opus" is the version of the agent that starts it, so every run was started from the one directing session.
- **Hands in a run.** No person touched a run. Four of Opus 4.8's eight runs were carried on once or twice by h3's session, because that column's runner had to be a separate `claude` process, which a hook and a ten-minute limit stopped. In h2, one runner was passed its writer's stop notice by the directing session, the harness having delivered it elsewhere.

## How the round was set up

- **Posts.** Eight of the sixteen that round 3 ranked on piles of their own, taken from the eleven that then stood worse than 2.0 in both seats, in the order of round 2's draw: 01, 29, 09, 31, 08, 23, 16, 34. Post 24 came seventh in that order and was passed over because its advertisement has no title line, which `bin/examine.py advert` mishandles.
- **Versions.** The baseline is the pipeline at `6b8455fb`. h1 is branch `round-5-h1-judges` at `58278d60`, h2 `round-5-h2-opening` at `cb5d4cb2`, h3 `round-5-h3-writers` at `01fae6ee`, which adds the script that drives a writer outside the agent tool and changes nothing else. The candidate's repository is read at its commit `7c4982f19` throughout.
- **Rooms.** One script builds every writer's room from what `confinement/writer/handed.md` lists. A room's path names neither test nor run. Of the candidate's private reference file on the family, a room holds only the three values the candidate file points to.
- **Ranking.** Judges are reader agents on the working account. All CVs of the round are ranked in one folder under codes that name no test.
- **Lines, fixed before any CV.** h1 holding (rank within 0.3 of the baseline in each seat, the judges' and runner's cost lower, no hand in a run) would have put h3 and h2 on h1's version. A writer of h3 at least 0.49 ahead in the screener's seat and within 0.3 in the manager's, with every run unaided, would have written h2's CVs. Neither happened, so h3 and h2 ran on the baseline's pipeline with Opus 5.5.

## Faults of the pipeline met on the way

None favours one test over another, since all ran on the same text. All but the third are listed for repair in `HYPOTHESES.md` under "Repairs owed"; the third belongs in the candidate's repository.

- The body outline a writer shares among its three approaches reaches the choosing judges with the writer's notes and fact ids in it. Judges in every test remarked on it.
- No step typesets the CV. Of the round's 56 CVs, 37 did not typeset as written, because they lack the block of typesetting definitions that the candidate's CV style puts at the top of a CV, and two of those also use a rule that block does not define. For ranking, a typesetting copy was given what was missing and no word of a CV was changed.
- Before the sentence readers read a draft, `bin/examine.py step 4` makes a copy with the style's markup replaced by the words a reader sees. It stops on one mark of the candidate's CV style that the candidate's own replacement rules do not cover; three runners wrote a rule of their own and went on.
- The same command stops where the writer's brief gives its closing sentence on what the reader must not conclude as bullets; two runners wrote the sentence themselves.
