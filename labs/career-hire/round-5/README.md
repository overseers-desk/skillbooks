# Round 5: a baseline and three tests run in one night

Round 5 of the HIRE series opens with a baseline of its own and sets three tests beside it, each carried by a session of its own and directed by a fourth. It ran on 22 December 2026 with the owner away. This file is the round's index and gives each test's answer first; each test has its own record beside it.

The round is not closed. What held has not been combined and run again, and no tag is set.

## Answers so far

| Test | Question | Answer |
|---|---|---|
| Baseline | Where do CVs of the pipeline as it stands rank on posts with room to move, and how far do two CVs of one text differ? | Two CVs a post, sixteen in all. Mean rank among ten: 3.25 and 3.14 in the manager's seat, 2.56 and 2.86 in the screener's. Two CVs of one text on one post differ with a standard deviation of 0.98 of a place in the manager's seat and 0.85 in the screener's. 8.48 dollars a CV, 20 to 26 minutes, no hand in any run. |
| h1, the judges (`h1-judges.md`) | Do two judges in place of about eight give the same CV for less? | Cheaper and unaided, yes: judges and runner 2.17 dollars a CV against 3.15, 7.03 in all against 8.48. Rank against the two baseline sets' mean: 0.02 behind in the manager's seat (standard error 0.11), 0.34 behind in the screener's (0.25). The line fixed beforehand was 0.3 in each seat, so by the line it does not hold; by the spread of two baseline sets it is not told apart from a third. On its own measurement of the judging, one judge choosing among three approaches named the baseline judges' winner in 10 of 18 askings, so h1 would not carry that part forward. |
| h2, the opening (`h2-opening.md`) | Does asking the writer twice for the opening's form improve the CV? | Not yet run. A probe on the baseline's CVs found that the form alone moves the screener's rank by nothing measurable; two posts moved because the edit pushed a fact across the 17 lines that seat reads. |
| h3, the writers (`h3-writers.md`) | Do gpt-6.2-sol, gpt-6.1-terra or Claude Opus 4.8 write as well as Opus 5.5? | The two Codex writers: no. Against the mean of a post's two baseline CVs, gpt-6.2-sol ranks 1.07 of a place behind in the manager's seat (standard error 0.16) and 1.13 behind in the screener's (0.29); gpt-6.1-terra 0.93 (0.24) and 1.32 (0.33). They cost 4.85 and 3.96 dollars a CV against 8.48, and their CVs run to 374 and 500 words against 663; they set aside the candidate's distinguishing facts as unsupported superlatives, where every baseline CV used them. Opus 4.8: not told apart from Opus 5.5 by rank (0.01 ahead in the manager's seat, standard error 0.23; 0.16 behind in the screener's, 0.36), at 12.22 dollars a CV; four of its eight CVs speak of the candidate as "he", and four of its runs had to be carried on by hand because of the route it was started by. Opus 5.5 stays the writer. |

## How the round was set up

- **Posts.** Eight of the sixteen that round 3 ranked on their own piles, taken from the eleven that then stood worse than 2.0 in both seats, in the order of round 2's draw: 01, 29, 09, 31, 08, 23, 16, 34. Post 24 was passed over because its advertisement has no title line.
- **Versions.** The baseline is the pipeline at `6b8455fb`. h1 is branch `round-5-h1-judges` at `58278d60`, h2 `round-5-h2-opening`, h3 `round-5-h3-writers`. The candidate's repository is read at `7c4982f19` throughout.
- **Rooms.** One script builds every room from what `confinement/writer/handed.md` lists. A room's path names neither test nor run. The family file in a room holds only the three values the candidate file points to.
- **Launching.** Every run is started from the directing session through one launcher agent a batch, then a runner, then the writer, with model and effort named at each start. An agent's "opus" follows the agent that starts it, so runs started from one session stay on one version; every writer, judge and reader of the baseline and of h1 ran on claude-opus-5-5.
- **Ranking.** Reader agents on the working account, two judges a pile on four piles in each seat, all CVs of the round in one folder under opaque codes. The screener's seat reads the first 17 non-blank lines of the typeset page.
- **Lines.** What each test's outcome changes in the next was fixed before any CV: h1 holding (rank within 0.3 in each seat, judges' and runner's cost lower, no hand) would have put h3 and h2 on h1's version; a writer of h3 half a rank ahead in the screener's seat and within 0.3 in the manager's would write h2's CVs.

## Conditions of every result

- **The judges were not blind.** A reader agent started in this repository is shown its status and latest commits. About three judges in ten wrote that they had linked the CV at place 5 to the workspace's owner. It is the same for every CV of the round, so differences between tests stand on equal ground; the ranks themselves are not what sealed judges would give.
- **Writers were shown more than their input.** A Claude writer started as an agent begins with the repository's notes for AI sessions and the latest five commit subjects, which that night named the tests. From 15:32 every commit carries one neutral subject.
- **Every CV was written as a second document.** The registry row in a room says the candidate has already applied, and writers built their briefs on that.
- **Every agent's prompt opens with two lines the pipeline does not have**, a model line and a request for a list of work left undone, because a gate of the directing session's shift refuses an agent start without them.
- **Eight posts cannot see the lines that were fixed.** The second baseline set, written under the same text, ranked 0.11 ahead of the first in the manager's seat and 0.30 behind in the screener's (standard errors 0.34 and 0.30). So 0.3 of a place is about one standard error over eight posts and 0.49 about one and a half; a change that does nothing lands more than 0.3 behind in some seat about one time in three. The lines decided the order of the night as fixed; what a test is said to have shown is held to two standard errors of its own differences. `HYPOTHESES.md` sizes tests on deviations of 0.35 to 0.5 and 0.7, measured with sealed judges; this night's were 0.98 and 0.85.
- **The judges repeat, and half of them would do.** Seven CVs ranked a second time by fresh judges in the screener's seat came out within a tenth of a place on average. A CV's rank from the first judge of each pile differs from its rank from both by 0.14 of a place in the manager's seat (40 CVs, correlation 0.99) and 0.17 in the screener's (62 CVs, 0.98). What separates two CVs is the CVs, and one judge a pile would rank a round for half the cost.
- **The first baseline set is not clean for the opening.** Five of its eight writers had been shown a commit subject saying the opening's form was under test. The second set's writers were shown none and is the control wherever the opening or the screener's seat is in question.

## Faults of the pipeline met on the way

- The body outline a writer shares among its three approaches reaches the choosing judges with the writer's notes and fact ids in it.
- No step typesets the document. Three of the baseline's eight final CVs did not typeset as written, for want of the page style's head.
- The step-4 command stops on a label of the candidate's page style that the candidate's renderings file has no rule for; two runners wrote a rule of their own and went on.
- One runner wrote the brief's must-not-conclude sentence into a file itself, because the step command found bullets where it wanted a sentence.
