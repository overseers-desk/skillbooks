# Round 5: a baseline and three tests run in one night

Round 5 of the HIRE series opens with a baseline of its own and sets three tests beside it, each carried by a session of its own and directed by a fourth. It ran on 22 December 2026 with the owner away. This file is the round's index and gives each test's answer first; each test has its own record beside it.

The round is not closed. What held has not been combined and run again, and no tag is set.

## Answers so far

| Test | Question | Answer |
|---|---|---|
| Baseline | Where do CVs of the pipeline as it stands rank on posts with room to move? | Eight CVs: mean rank among ten 3.25 in the manager's seat and 2.56 in the screener's. 8.48 dollars a CV, 20 to 26 minutes, no hand in any run. |
| h1, the judges (`h1-judges.md`) | Do two judges in place of about eight give the same CV for less? | Cheaper and unaided, yes: judges and runner 2.17 dollars a CV against 3.15, 7.03 in all against 8.48. Rank: level in the manager's seat (3.22), 0.48 of a place behind in the screener's (3.05, standard error 0.26). The line fixed beforehand was 0.3 in each seat, so by that line it does not hold. |
| h2, the opening (`h2-opening.md`) | Does asking the writer twice for the opening's form improve the CV? | Not yet run. A probe on the baseline's CVs found that the form alone moves the screener's rank by nothing measurable; two posts moved because the edit pushed a fact across the 17 lines that seat reads. |
| h3, the writers (`h3-writers.md`) | Do gpt-6.2-sol, gpt-6.1-terra or Claude Opus 4.8 write as well as Opus 5.5? | Not yet run. |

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
- **One CV a post.** A difference of half a place over eight posts is inside what two CVs of one text may differ by; a second baseline CV a post is written to size that.

## Faults of the pipeline met on the way

- The body outline a writer shares among its three approaches reaches the choosing judges with the writer's notes and fact ids in it.
- No step typesets the document. Three of the baseline's eight final CVs did not typeset as written, for want of the page style's head.
- The step-4 command stops on a label of the candidate's page style that the candidate's renderings file has no rule for; two runners wrote a rule of their own and went on.
- One runner wrote the brief's must-not-conclude sentence into a file itself, because the step command found bullets where it wanted a sentence.
