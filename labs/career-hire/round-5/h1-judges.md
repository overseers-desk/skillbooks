# Round 5, h1: one judge over three turns in place of about seven

**State, 22 December 2026:** the change is written and a trial on stored texts is running. No CV has been written under it.

## The question

Whether HIRE can write a CV as good with fewer judges, or with one judge asked several times. The owner on 22 December: "after baseline, h1 should be what ../../labs/career-hire/roadmap.html try to do, which is to have less judge or multi-turn judges. If judges more or less perform the same, the idea was that they can be used to reduce cost for the next rounds."

"Judges" is read here as the pipeline's own, which is what the roadmap's section "The judges redesigned" is about. The lab has other judges, who rank a finished CV, and they cost more (below, "What it can save"). His sentence may be about both. This test does not change them.

## The change

Branch `round-5-h1-judges`, from `6b8455fb`.

| Step of a run | The pipeline at `6b8455fb` | h1 |
|---|---|---|
| 2, the three approaches | Two judges a pair, two more where they differ, the winner meeting the third approach: four to eight judges | The judge's first turn: what the employer needs, from the advertisement alone; then a choice among the three, given at once in an order drawn by lot |
| 3, the writer is told the choice | The agent that runs HIRE sums up what the judges said | The writer is sent the judge's own words |
| 4, the first full draft | A common-sense reader, a fresh agent | The judge's second turn, with the common-sense reader's questions |
| 5, the second version | Two judges, one of each wording | The judge's third turn: it is told now that the document comes from someone the asker is helping, and says what should be different |

One agent answers all three turns, in the seat of the person the post reports to, and keeps what it read. The sentence readers, the writer's prompt, the order of a run and its four versions are as they were. Three of the writer's sentences change, where they said how many people had commented.

The third turn asks the judge to say again what it said before where that still holds, because a judge that has spoken once might leave a standing fault out, and the writer would read the silence as a fault mended.

**What the design rests on.**

- One judge agrees with the majority of four about 95 times in 100, over the 122 rounds step 7 of round 4 counted (93 unanimous, 23 three to one, 6 level).
- A judge that had first judged CVs as an employer and was then told whom it was helping gave the advice whose revisions gained 0.45 and 0.53 of a place in round 3. Judges told from the start gained 0.28, on another night. The two are not told apart. The third turn has the first arrangement.
- The common-sense reader had already raised 15 and 13 of the commenting judges' points in the two rooms counted, so one agent asked both is asked for little twice.

**What could go wrong with it.** A judge that has read three openings no longer reads the first draft cold, and may supply from memory what the draft fails to say. The choice hangs on one reading. The comments lose what a second judge would have added, which was about one change in ten.

## Trial on stored texts

Nine rooms of round 4 keep the three approaches, the first draft and the second version, each judged at the time by four judges a pair and four commenting judges. One judge now answers the three turns on the same texts, on claude-opus-5-5 at medium effort, as the round's judges run. What it has to show was fixed before any reply, in `pretest/LINES.md` in the outside folder.

1. The choice: the approach the four judges chose, in at least 21 of 27 askings (three orders of reading a room), no reading position taking more than 15.
2. The comments: at least 75 in 100 of the changes writers had made from the four judges' comments. One fresh judge carries 81, two 91.
3. What the applicant works on: named as the fresh reader named it; and on two drafts whose opening was replaced by a list of the career, the judge still reports the opening.

## The test

Eight CVs, one a post, on the round's eight posts, under the branch, set beside the baseline's eight.

It holds when all three are true (fixed in the round's plan, since it decides what the two later tests run on): mean rank no more than 0.3 of a place behind the baseline's in each seat; the cost of a CV in all is lower; every room made its four versions with no hand in it.

**How the rooms show that the change ran.** `check-judging.py` in the outside folder reads each room and the agents' transcripts: the three turns and their replies are there and nothing of the old judging is; one agent answered all three and read nothing else of the room; the writer was sent the letter the judge chose with the judge's words, and opened the replies of the second and third turns. A room that fails is not a result.

**What else is read**, beside rank: the judge's cost and the rest of the CV's cost apart; the changes the writer made from each turn, from `examine.md`; the form counts.

## What it can save

In round 4's last step the choosing judges cost 0.34 dollars a CV, the commenting judges 0.38 and the common-sense reader 0.22: 0.94 in all, out of 7.89 to 13.08. That is the most a change to these judges can save, apart from what the agent that runs HIRE spends on starting them. The writer alone has cost from 3.77 to 5.84 on the same pipeline. So the plan's line on the cost of a CV in all can be crossed either way by the writers' own spread, and the judges' part is given beside it.

## Where things are

Outside folder: `/var/local/aesop/career-hire/round-5/h1-judges/`, with `tree/` (the branch's worktree), `pretest/` (the trial) and `check-judging.py`.
