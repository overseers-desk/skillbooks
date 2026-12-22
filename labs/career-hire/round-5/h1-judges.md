# Round 5, h1: two judges a CV in place of about seven

**Accepted by the owner on 22 December 2026: the run's judges are reduced.** What went into the pipeline (`9e034c3e`) is the part the measurements support, and not h1 as it ran:

| Step of a run | In the pipeline now | h1 as it ran |
|---|---|---|
| 2, the three approaches | Two judges a pair, two more where they differ, as before | One judge for all three |
| 4, the first full draft | Read by one of the judges that chose, continued, with the common-sense reader's prompt unchanged | The same, by the one judge |
| 5, the second version | One fresh judge, in the first wording | The same |

This form saves two agents a CV and about 0.3 dollars. It has been walked through with stored replies from step 2 to step 5, and no CV has been written under it. The lab's own ranking is reduced too, to four judges a CV; `../HYPOTHESES.md` gives what that costs in posts.

**Answer, 22 December 2026: two judges a CV in place of about eight cost less, and whether they cost any rank in the screener's seat is not settled.** Judges and runner together cost 2.17 dollars a CV against 3.15, and every run went through unaided. The line fixed beforehand allowed h1 to rank 0.3 of a place behind the baseline in each seat. In the manager's seat it is level. In the screener's seat the first ranking put it past the line, and a second ranking, by judges who could not tell whose CV was whose, puts it within:

| h1 behind the baseline, screener's seat (standard error) | First ranking, 8 judges a CV | Judged again, 2 judges a CV |
|---|---|---|
| Against the first baseline set, the one the test was set up on | 0.48 (0.26) | 0.25 (0.35) |
| Against the second set | 0.19 (0.33) | 0.06 (0.48) |
| Against the mean of the two | 0.34 (0.25) | 0.16 (0.36) |

Neither ranking can settle a line of 0.3. The two baseline sets were written under one text, and in the first ranking they differ from each other by 0.30 in that seat (standard error 0.30). Two CVs of one text for one post differ by 0.67 of a place on average. A loss of 0.3 takes about 32 posts to show, and there were eight.

**One part is not to be carried forward, whatever the ranks say.** One judge choosing among the three approaches at once is no stand-in for the baseline's judges. On the baseline's own approaches it named their winner in 10 of 18 askings. That was measured on the choice itself, and does not rest on the ranks.

The two later tests ran on the pipeline without this change, by the first ranking and the rule fixed before it.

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

**What else was to be read**, beside rank: the judges' cost, the runner's and the writer's, each apart; the changes the writer made from each judge's reply, from `examine.md`; the form counts.

### The eight rooms

Means over the eight posts, one CV a post in each set, priced from the transcripts by one script. All ran on claude-opus-5-5.

| | Baseline | h1 |
|---|---|---|
| Judges a CV, agents | 7 to 11, mean 8.25 | 2 |
| Judges, dollars | 1.14 | 0.47 |
| Runner, dollars | 2.00 | 1.70 |
| **Judges and runner, dollars** | **3.15** | **2.17** |
| Writer, dollars | 4.06 | 3.61 |
| Sentence readers, dollars | 1.27 | 1.25 |
| In all, dollars | 8.48 | 7.03 |
| Minutes from start to return | 19 to 25 | 19 to 22 |
| Words, first full draft and final CV | 920 and 616 | 863 and 622 |
| Bullets, final CV | 19 | 21 |
| Words in the opening, final CV, by the lab's counter | 145 | 105 |
| The word "I" | 0 | 0 |

- **Cost holds.** Judges and runner together cost less under h1 on every post. Of the 1.45 dollars between the two totals, 0.98 is theirs and 0.45 the writer's, which this test cannot lay on the judging.
- **Unaided holds.** Every room made its four versions. In one h1 room and one baseline room the step command stopped at a style label the candidate's renderings file does not cover, and the runner wrote a renderings file to get past it. It is a fault of the pipeline as both sets had it, and is counted alike.
- **The change ran** in all eight rooms, by every part of `check-judging.py`.
- **Form.** The counts fall outside the range of other people's CVs about as often in either set. The difference in the opening comes mostly of two baseline CVs (192 and 330 words) and is not read as h1's.
- The one judge chose the approach it read first on four posts and the one it read second on four.

### The ranks

Mean rank among ten, 1 being first, from eight reader agents a CV in each seat. "First" and "second" are the two baseline sets, both written on the pipeline at `6b8455fb`.

| Post | Manager's: first | second | h1 | Screener's: first | second | h1 |
|---|---|---|---|---|---|---|
| 01 | 4.50 | 3.38 | 3.88 | 2.25 | 3.75 | 3.38 |
| 29 | 3.50 | 4.75 | 4.62 | 4.38 | 3.75 | 4.50 |
| 09 | 4.00 | 3.12 | 3.12 | 2.88 | 2.75 | 4.38 |
| 31 | 3.62 | 2.12 | 3.12 | 3.00 | 2.25 | 2.38 |
| 08 | 2.75 | 3.62 | 3.12 | 1.75 | 1.88 | 1.75 |
| 23 | 2.12 | 2.25 | 2.50 | 1.00 | 1.25 | 2.25 |
| 16 | 2.12 | 2.50 | 2.25 | 2.25 | 2.75 | 2.62 |
| 34 | 3.38 | 3.38 | 3.12 | 3.00 | 4.50 | 3.12 |
| Mean | 3.25 | 3.14 | 3.22 | 2.56 | 2.86 | 3.05 |

In the manager's seat h1 is 0.02 behind the mean of the two sets (standard error 0.11).

The second set was written after a fault in the first was found. An agent started in the repository is shown its latest five commit subjects, and that evening they named the tests. Five of the first set's eight writers were shown one about the opening of the CV, and of h1's writers only the one on post 01. The second set's writers were shown none.

### Judged again

About a quarter of the first ranking's judges wrote that they could tell which CV was the candidate's. Claude Code hands every agent it starts in this repository the repository's status, and a file name there matches the present employer on the CV. The 24 CVs were therefore judged again, on the first two piles of each post, one judge a pile and seat, by judges not handed that status. Each had the prompt of the first ranking's first judge, byte for byte.

| Mean rank | First baseline | Second | h1 |
|---|---|---|---|
| Manager's seat, first ranking | 3.25 | 3.14 | 3.22 |
| Manager's seat, judged again | 3.38 | 3.12 | 3.31 |
| Screener's seat, first ranking | 2.56 | 2.86 | 3.05 |
| Screener's seat, judged again | 2.62 | 2.81 | 2.88 |

- None of the 96 new judges could tell. The same count finds 25 among the first ranking's judges of the same 96 prompts.
- Set beside the first ranking's judge of the same prompt, the new judges place his CVs higher, by 0.54 of a place in the screener's seat (standard error 0.19) and 0.23 in the manager's (0.13). In the screener's seat the three sets move alike, by 0.50 to 0.56, so the differences between the sets stand on equal ground in both rankings.
- With two judges a CV the second ranking is the coarser of the two. Its merit is that the judges were blind.

The sections below read the first ranking.

### Where the screener's seat was lost

**Two posts are left to explain, and no cause is found.** Against the first set the loss lay in posts 01, 09 and 23. The second set takes 01 away, where h1 ranks between the two baseline CVs. On 09 h1 is behind both by at least 1.50, and on 23 by at least 1.00. Two posts of eight may be chance too.

Three causes were looked into while only the first set was ranked, and none accounts for the loss: the approach the one judge chose, the form of the opening, and the years of experience missing from h1's openings. The comments of one judge in place of two, and the judge's words sent whole to the writer, were not tested apart.

**The seat repeats, and a small change of text still moves it.** Seven CVs were ranked again unchanged, by fresh judges. Each came within 0.25 of its first rank, 0.07 on average. So a difference between two CVs is not the judges' chance. It need not be a difference in quality either: one sentence added to a CV moved its rank by up to a whole place, on a post where no judge mentioned the sentence.

**The years of experience, tested.** Six of the eight advertisements ask for a number of years. On five of those posts one CV of the two gives his at the top, and on all five that CV ranked better. Seven CVs that lacked them were given one sentence at the end of the opening's first paragraph, "Over 20 years in technology, since founding a first software company in 2003.", and ranked beside unchanged copies. What each result would mean was fixed before (`years/LINES.md` in the outside folder).

| Post and CV | Unchanged | With the sentence | Gain |
|---|---|---|---|
| 08, h1 | 1.75 | 2.00 | −0.25 |
| 09, h1 | 4.25 | 3.62 | +0.63 |
| 16, h1 | 2.62 | 1.62 | +1.00 |
| 23, h1 | 2.25 | 2.25 | 0.00 |
| 29, h1 | 4.62 | 4.75 | −0.13 |
| 08, baseline | 1.75 | 2.00 | −0.25 |
| 31, baseline | 2.75 | 2.38 | +0.37 |
| Mean | | | +0.20 (s.e. 0.18) |

- 0.35 or more would have shown that the years move this seat, and 0.15 or less that they do nothing. The result lies between, so it is not told.
- They do not explain h1's loss. With the gains taken off, h1 is still 0.34 behind the first set, where the line was 0.24.
- None of the sixteen judges who read the changed CVs of 09 and 16, where the gain was largest, speaks of the years. Two of the eight on 31 do. That the CVs with the years had ranked better on five posts of five is therefore not to be read as their doing.

**The form of the opening.** On 01, 09 and 34 the baseline opens on bullets and h1 on a paragraph. The opening test's probe changed that form alone and moved the rank by 0.00 of a place over six posts.

### Whether the way of choosing made the loss

Tested after the ranks, on the approaches of the sixteen rooms, with what each result would mean fixed before the replies (`choice-test/LINES.md` in the outside folder). 72 judges on claude-opus-5-5, 6.45 dollars. No CV was ranked, so it says which approach is taken and not which is better.

| Asked | Line | Found |
|---|---|---|
| The baseline's judges, two a pair, on h1's approaches: does the one h1 took lose both votes to another? | On at least two of 01, 09 and 23, for the choosing to be a live cause | On none of the three. It does on 29 and 34, where the ranks differ by 0.12 |
| h1's one judge, on the baseline's approaches in three reading orders, on the six posts where the baseline's judges were decided: does it name their winner? | 14 of 18 | 10 of 18. All six askings on 31 and 34, and 4 of 12 on 09, 16, 23 and 29 |

So on the posts that were lost, the baseline's judges would not have thrown out h1's approach. The choice did not make the loss. The three approaches on offer were already different in the two sets, each written by its own writer before any judge read them.

The second line fails, and it corrects the trial. The trial's rooms were mostly ones where four judges had agreed on every pair, so it asked for easy choices. On 09, 16 and 23, where the baseline's judges took the approach that opens on his record as a leader, the one judge mostly took the one that opens on AI at work. It is asked to list what the employer most needs before it chooses, and in its reasons it goes by the hardest of those needs. That may be the cause and has not been tested.


## Decisions taken with the owner away

- "Judges" is read as the pipeline's own. The ranking judges are left to the session that directs the round.
- The writer is sent the judge's words and not a summary of them. With one judge there is one reply to pass on, and the summary was the one place where the agent that runs HIRE put words of its own before the writer (skillbooks issue 307).
- The two test branches were pushed without a cold read of their text. It is owed before either is merged into `aesop`.

## What would come next for the judges

Rank cannot settle a change of this size at a price worth paying: with two CVs of one text as far apart as they are, 0.3 of a place in the screener's seat needs about 32 posts. What can be measured on the judging itself, on texts already on disk, cost 6 to 9 dollars a question here. The parts of the change, by what those measurements say:

| Part | Measured | Dollars a CV |
|---|---|---|
| One judge chooses among three approaches | Not a stand-in: the baseline's winner in 10 of 18 askings | 0.11 against 0.50 |
| The judge that chose reads the first draft | As much reported as by a fresh reader: 33 of 68 changes against 35 | 0.16 against 0.25 |
| One fresh judge comments on the second version, not two | 81 in 100 of the writers' changes against 87 | 0.20 against 0.39 |
| The writer is sent the judge's words and not a summary | Not measured | saves the runner a summary |

So the second and third parts went into the pipeline with the baseline's choosing judges kept, one of them going on to read the first draft.

**Whether the common-sense reading is needed at all is with the owner.** He asked on 22 December what problem it exists to solve. It came from one question of his on 23 November, about one bullet of one CV: "If you see a CV about this job an applicant about this person, would you expect this level of detail on that point?" A session made it a step of every run the next day, and later ones added three further questions. The sentence readers were given a question for the same fault in the same commit, `grain.md`. Over this round's sixteen first drafts both found something too fine in every one; whether they name the same lines was not compared. In round 4's count the reading had already raised 15 of 38 and 13 of 32 of the commenting judges' points. Taking it out would save up to 0.25 dollars a CV more. What a CV loses without it has not been measured.

## Faults met that are not h1's

- The candidate file gives no number of years, only dated posts. Writers whose post asks for one work it out, and differently: over 20 years in technology leadership, more than 20 building software, over ten leading teams, leading since 2003. The first says more than the dates do, since 2012 to 2015 was investing and consulting. A figure he has agreed to, in the candidate file, would end that.
- The outline handed to the choosing judges carries the writer's notes and the ids of the candidate file's facts. A judge wrote that "a real hiring manager would see these".
- The candidate's renderings file has no rule for the label `<lead-en>`, which some writers put on the opening, so the step command stops there.
- `--party`, the employer's name, is still asked for by the step command, and under h1 no prompt uses it.

## Where things are

- The pipeline: `9e034c3e` on `aesop`. h1 as it ran: branch `round-5-h1-judges`. A second branch, `round-5-h1-h2`, joined this change to a form of the opening test that has since been given up. Nothing was run on it and nothing is to be built on it.
- The second judging: `/var/local/aesop/career-hire/round-5/all/rejudge/h1/`, with `RESULT.md`, the replies, and how the judges were started.
- Outside folder: `/var/local/aesop/career-hire/round-5/h1-judges/`, with `tree/` and `tree-h1-h2/` (the branches' worktrees), `years/` (the sentence on the years: `LINES.md`, `edits.tsv`, `build.py`, `read.py`), `choice-test/` (the way of choosing, asked both ways: `LINES.md`, `build.py`, `read.py`), `pretest/` (the trial: `LINES.md`, `rooms/`, `choices.py`, `classify.py`, `cost.py`), `dry/` (the step command walked through with stored replies), `runs/` (a folder a post, each naming its room), `check-judging.py`, `cost-run.py`, which prices a run by job from the transcripts, `lengths.py`, and `finals/` (the sixteen CVs as a reader gets them, with the lab's form counts).
