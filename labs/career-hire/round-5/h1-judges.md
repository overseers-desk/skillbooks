# Round 5, h1: two judges a CV in place of about seven

**State, 22 December 2026:** the change is written and has passed a trial on stored texts. The first CV of eight has been written under it, at `58278d60`, and the other seven have been let start.

## The question

Whether HIRE can write a CV as good with fewer judges, or with one judge asked several times. The owner on 22 December: "after baseline, h1 should be what ../../labs/career-hire/roadmap.html try to do, which is to have less judge or multi-turn judges. If judges more or less perform the same, the idea was that they can be used to reduce cost for the next rounds."

"Judges" is read here as the pipeline's own, which is what the roadmap's section "The judges redesigned" is about. The lab has other judges, who rank a finished CV, and at the lab's unit prices they cost about 2 dollars a CV. His sentence may be about both. This test changes only the pipeline's.

## The change

Branch `round-5-h1-judges`, from `6b8455fb`.

| Step of a run | The pipeline at `6b8455fb` | h1 |
|---|---|---|
| 2, the three approaches | Two judges a pair, two more where they differ, the winner meeting the third approach: four to eight judges | One judge says what the employer needs, from the advertisement alone, then chooses among the three, given at once in an order drawn by lot |
| 3, the writer is told the choice | The agent that runs HIRE sums up what the judges said | The writer is sent the judge's own words |
| 4, the first full draft | A common-sense reader, a fresh agent | The same judge's second turn, with the common-sense reader's questions |
| 5, the second version | Two judges, one of each wording | One fresh judge, in the first of the two wordings |

The sentence readers, the writer's prompt, the order of a run and its four versions are as they were. In the writer's steps, the sentences that tell it of the choice and of the comments change, since each now comes from one reader.

## The trial on stored texts

The plan was one judge for all three jobs. A trial changed that before any CV was bought.

Nine rooms of round 4 keep their three approaches, first draft and second version, with the replies of the four judges a pair and four commenting judges of the time. One judge answered three turns on the same texts, the third asking what should be different on the second version. What it had to show was fixed before the replies were read (`pretest/LINES.md` in the outside folder); the line on the first draft was added after the first three were read and before its own replies.

| What was asked | Line | Found | |
|---|---|---|---|
| Does one judge, given three approaches at once, choose the one the four judges chose? Three judges a room, each reading in another order | 21 of 27 | 22 of 27. The version read first, second and third was chosen 11, 9 and 7 times | holds |
| Does its third turn ask for the changes the writers made from the four judges' comments? | 75 in 100 | 41 of 68, 60 in 100. In the same count two of the fresh judges of the time asked for 55 and 54, and for 59 between them | fails |
| Does it still notice an opening that only lists the career? Two drafts were given such an opening | Noticed where a fresh reader notices it | Both the judge and a fresh reader said that the opening never says what the applicant does | holds |
| Does its second turn, on the first draft, lose points as its third does? | No more than 10 in 100 below the fresh common-sense reader | 33 of 68 against 35 | holds |

**Why the third turn failed.** The judge spoke of what had changed since it last read ("The revision is better than the version I saw before") although it had been asked to say again what still held. Comparing in that way was seen in eight of the nine third turns. So a judge that has read a version is not asked to comment on the next one. A fresh judge in the present wording carries 81 in 100 of those changes, against 87 for the two together, and costs about what the third turn did (0.19 dollars against 0.18).

**What the two shares rest on.** One classifier read the replies under letters, once. It put the two fresh judges at 81 and 79 in 100, where round 4's hand count puts one judge at 81.

**The one-sentence question finds less than it was kept for.** On the two drafts with a listed career, both the judge and the fresh reader still answered it well, from the body of the CV. What reported the fault was the question on each paragraph. All fourteen common-sense replies kept from round 4's last step answer it too.

**One sentence differs from what was tried.** In the trial the choosing judge was "the person at" the employer, by name, whom the post reports to. Four of the round's eight posts are advertised by recruiters, where that sentence would seat the judge at the recruiter, and the trial's posts, all from employers themselves, could not show it. It now says "the person at the hiring company", as the commenting judge's prompt does. The correction went in before any judge of this test had started, and the nine rooms were not asked again.

The trial cost about 9 dollars at API prices. Every turn of its judges and readers ran on claude-opus-5-5, checked turn by turn in their transcripts.

## The test

Eight CVs, one a post, on the round's eight posts, under the branch, set beside the baseline's eight.

It holds when all three are true, fixed by the session that directs the round, since they decide what the two later tests run on: mean rank no more than 0.3 of a place behind the baseline's in each seat; the judges' and the runner's dollars a CV, taken together and averaged over the posts, lower than the baseline's; every room made its four versions with no hand in it. The line on cost first read the cost of a CV in all. It was changed on 22 December, before any CV of this test, because the writers' spread is larger than the part the change can move. The cost in all is reported and decides nothing.

**How the rooms show that the change ran.** `check-judging.py` in the outside folder reads each room and the agents' transcripts. The judges' inputs and replies are there and nothing of the old judging is. One agent answered both turns, another the comments, and neither read anything else. The writer was sent the letter the judge chose with the judge's words, and opened the later replies. A room that fails is not a result.

**What else is read**, beside rank: the judges' cost, the runner's and the writer's, each apart; the changes the writer made from each judge's reply, from `examine.md`; the form counts.

### The first room

Post 01, a chief technology officer's post advertised by a recruiter, beside the baseline's CV for the same post. One post shows whether the change runs, and not what it does.

| Post 01 | Baseline | h1 |
|---|---|---|
| Judges, agents | 9 | 2 |
| Judges, dollars | 1.15 | 0.40 |
| Runner, dollars | 2.43 | 1.64 |
| Writer, dollars | 4.18 | 3.22 |
| Sentence readers, dollars | 1.51 | 1.22 |
| In all, dollars | 9.27 | 6.47 |
| Words, first full draft and final CV | 972 and 602 | 688 and 489 |
| Bullets, final CV | 20 | 18 |
| The word "I", final CV | 0 | 0 |

The room passed every part of `check-judging.py`, made its four versions in 19 minutes, and its runner met nothing it could not follow. The h1 CV is the shorter, and was so from the first full draft, which no judge had read. Whether that comes of the judge's words on the approaches or of chance is to be read over the eight.

## What it can save

In round 4's last step the choosing judges cost 0.34 dollars a CV, the commenting judges 0.38 and the common-sense reader 0.22: 0.94 in all, out of 7.89 to 13.08. The trial's prices put h1's two judges at about 0.42: 0.23 for the two turns, and 0.19 for one of round 4's commenting judges. That is about 0.5 dollars a CV, and whatever the agent that runs HIRE saves by starting two agents where it started about seven.

## Decisions taken with the owner away

- "Judges" is read as the pipeline's own. The ranking judges are left to the session that directs the round.
- The writer is sent the judge's words and not a summary of them. With one judge there is one reply to pass on, and the summary was the one place where the agent that runs HIRE put words of its own before the writer (skillbooks issue 307).
- The two test branches were pushed without a cold read of their text. It is owed before either is merged into `aesop`.

## Where things are

- Branch `round-5-h1-judges`, and `round-5-h1-h2`, which holds this change and the opening test's together, for the opening test to run on if h1 holds.
- Outside folder: `/var/local/aesop/career-hire/round-5/h1-judges/`, with `tree/` and `tree-h1-h2/` (the branches' worktrees), `pretest/` (the trial: `LINES.md`, `rooms/`, `choices.py`, `classify.py`, `cost.py`), `dry/` (the step command walked through with stored replies), `runs/` (a folder a post, each with a link to its room), `check-judging.py`, and `cost-run.py`, which prices a run by job from the transcripts.
