# Round 5, h2: the writer decides, twice, whether the opening is bullets or a paragraph

**This test did not try the owner's hypothesis as he meant it.** It gave each of the writer's two decisions a turn of its own: a message that asked only for the decision, and a stop. He had asked for two decisions kept apart, and the first draft and the second version are already asked for in separate messages, so a clause in each would have done. His words on 22 December: "every user requirement converted into a unit of something rather than optimizing the exist. This experiment has failed because I never intended to be a turn." What follows is what the test found of the turns.

**Answer, 22 December 2026: no gain is shown, and the change stays out of the pipeline.** Before judges who could not tell whose CV was whose, CVs whose writers decided the form of the opening twice ranked behind the control in both seats. The line asked for 0.49 ahead in the screener's.

| Eight posts | This test | Control | Difference (standard error) | The night's first judging |
|---|---|---|---|---|
| Manager's seat | 3.69 | 3.12 | 0.56 behind (0.47) | level, 0.00 (0.20) |
| Screener's seat | 3.56 | 2.81 | 0.75 behind (0.55) | 0.19 behind (0.43) |

Being more than 0.3 behind keeps it out by the round's line. It is not shown to do harm, since neither difference is two standard errors from zero, and one post of the eight, 01, makes most of the first and two fifths of the second.

The first three columns rest on two judges a seat for each CV, over two of the four piles. The last rests on eight judges, who could tell more than they should ("Judged again", below).

**What the rooms do show.**

- Asked before the draft, six writers of eight chose bullets. No writer of the control, who was not asked, wrote any.
- Asked again after the readers had reported, five of the six went back to a paragraph, and one writer who had begun with a paragraph went to bullets.
- So two final CVs of eight differ in form from the control. That is fewer than the three the line asked for, and nothing in the ranks is put down to the form.

A CV cost 9.26 dollars against the control's 8.39.

## The question

Whether a CV ranks better when its writer is asked to decide the form of the opening section, the text between the header and the first post. The hypothesis is the owner's, of 20 December: "if AI the writer has to make a decision if the opening section has to be bullets or a paragraph. It might improve. Such a decision can be made twice. the first time when initially writing the draft, and the second time after prose-stethoscope finish the flagging, and before the writer edit response to the flagging in the second turn." And on the two askings: "You have to be given 2 times separately without the first time revealing that there's second time coming."

## What happens without the question

Nobody asks it, and each writer settles it unasked. The answers were all alike in round 4 and in round 5's second baseline, and not in round 5's first.

| CVs | How they open |
|---|---|
| Round 4's last step, 62 versions of CVs on four posts | One paragraph, on every one |
| Round 5's second baseline, 32 versions of CVs on eight posts | One paragraph, on every one |
| Round 5's first baseline, the eight final CVs | One paragraph on four (posts 08, 16, 23, 29); several paragraphs, most with a bold label, on one (31); bullets on one (09); prose and then bullets on two (01, 34) |

The first baseline's writer of post 23 changed form without being asked: prose with bullets in the first two versions, one paragraph in the last two.

So what the change adds is a choice made on purpose, with its reason written, and made again after the readers have reported. The control's writer is free to choose too, and in the second baseline none used it.

Two things in a writer's room lean towards a paragraph. The candidate's page style calls the section "the opening paragraph" and sets it in a block of its own. The Genre Definition describes a summary as "a few lines of prose, or a few labelled lines".

### What the writers had been shown

An agent started in this repository is shown its latest five commit subjects. Until the evening of 22 December those subjects spoke of the round's tests, this one among them, and writers saw them at their start.

| Writers | Shown a subject about the opening's form | Of those, final CVs with bullets |
|---|---|---|
| Baseline 01, 08, 09, 29, 31, and h1's 01 | yes | 2 of 6 (baseline 01 and 09) |
| Baseline 16, 23, 34, and h1's other seven | no | 2 of 10 (baseline 34, h1's 31) |
| Second baseline, eight | no | none |
| Round 4's rooms that kept a transcript, eighteen | no | none |

Why the first baseline and h1 hold four CVs with bullets and the second baseline none is not known. The subjects about the opening do not explain it, since two of the four writers had not been shown them. Round 4's writers had been shown subjects about their own round, and none wrote bullets. Chance could do it: with four such CVs among 24, all four fall outside a given eight about one time in six. The first baseline's writer of post 01 had been shown the question itself, "the writer decides twice whether the opening is bullets or a paragraph". So the control is the round's second baseline, whose writers are shown no such subject, and the first baseline stands beside it.

## The change

Branch `round-5-h2-opening`, from `6b8455fb`. Steps 3 and 4 of the writer's `turns.md` are each sent as two messages. The first of each asks for the decision and its reason, and ends the turn. The second asks for the writing, with the opening in the form decided.

| Asked | When | Written in |
|---|---|---|
| First | The approach has been chosen, and no draft exists | `selection.md` |
| Second | The readers of the first draft have reported, and nothing has been changed | `examine.md` |

Both messages put the question in the same words, "for this post and this reader", and both say that the form the section has now, and the form the page style has for it, leave the question open. Nothing the writer is sent or handed before the second asking speaks of one. The runner's text, `hire.md`, does say it, and says that the writer is not told.

`examine.py step` prints a divided step as two messages. The number of steps and versions, the readers, the judges and the Genre Definition are as they were.

## The wording tried, with no CV written

Four of the rooms of round 4 were rebuilt as they stood just before step 3, and again as they stood just before step 4. Eight fresh agents, on Opus 5.5 at medium effort, were each given one room and sent that step's first message, and no other. Their transcripts show Opus 5.5 for every answer.

| Post | Asked before the first draft | Asked after the readers' reports |
|---|---|---|
| Research engineer | bullets | bullets |
| Chief AI officer | bullets | bullets |
| Director of AI engineering | a paragraph | a paragraph |
| Software engineer | a paragraph | a paragraph |

- On these four posts the question changed the form. All 62 versions written unasked opened on a paragraph.
- The answer went with the post, or with the approach chosen for it. The two agents asked about one post had not seen each other's work, and agreed on all four.
- All eight wrote the decision where they were told to, and stopped. None drafted a CV or changed one.
- One agent asked at step 4 gave the page style's slot for a paragraph as a reason. Only step 3's message had said that the page style leaves the question open. Step 4's says it now, and has not been tried again since.
- The reasons are more than a choice of form. Asked after the reports, an agent also settles what the opening should drop and how long it should be. So the extra turn may change the CV where the form stays the same.

## The first asking put on the baseline's posts

The control's writers choose a form unasked, so eight CVs could have shown nothing about the form if asked writers chose alike. The first asking was put to one fresh agent on each of the eight baseline rooms, rebuilt as it stood just before step 3. All ran on Opus 5.5, at 3.51 dollars in all. It was fixed beforehand that agreement with the baseline's final form on six posts or more would mean that this test could put nothing down to the form.

| Post | The chosen approach's top | The baseline's first draft | The baseline's final CV | The agent asked |
|---|---|---|---|---|
| 01 | bullets | bullets | bullets | **prose** |
| 08 | prose | prose | prose | **bullets** |
| 09 | bullets | bullets | bullets | bullets |
| 16 | prose | prose | prose | **bullets** |
| 23 | bullets | bullets | prose | **bullets** |
| 29 | prose | prose | prose | prose |
| 31 | prose, labelled | prose, labelled | prose, labelled | **bullets**, labelled |
| 34 | bullets | bullets | bullets | bullets |

They agreed on three posts and differed on five. Against the baseline's first drafts they differed on four, since the writer of post 23 left bullets only at the third version.

Unasked, a writer takes the form from the approach: all eight first drafts kept the form of the chosen top, and seven of the eight final CVs still had it. Asked, the agents left the top's form on four posts. So the question does change what is written, on enough posts for this test to bear on the form. These are single answers from agents that wrote no CV. The eight had also been shown the commit subject "the baseline's writers already vary the opening's form unasked", which told them that the form was under study, though not what the baseline had chosen for their post. The four posts of the earlier trial were asked before any such subject existed. A whole run asks again after the readers have reported, and judges and readers act on the opening after that, so the final CVs may differ on fewer posts or on more.

## Lines, fixed before any CV

Eight CVs, one a post, are set beside the control the round's plan names: the CVs of the same posts, on the same base and by the same writer, without the change.

**The change was carried out in a room** when all four are true. A room that fails one is not a result.

1. The writer was asked twice, each time in a message that did not also ask for writing.
2. No version of the CV was written or changed between an asking and the writer's stop.
3. The first draft opens in the form decided first, and the second version in the form decided second.
4. Nothing said before the second asking told of it, no commit subject shown to the writer at its start speaks of the opening, and the writer opened none of the pipeline's own files.

**What the ranks decide**, from the mean over the posts:

| Result | Decision |
|---|---|
| At least 0.49 of a place ahead in the screener's seat, and no more than 0.3 behind in the manager's | The change goes into the pipeline |
| More than 0.3 behind in either seat | It stays out |
| Anything between | No gain shown at this size. It stays out, and the row in `HYPOTHESES.md` keeps the figures |

**What the forms decide.** An opening counts as bullets if it holds any, and as prose if it holds none. A difference in rank is put down to the form only if the final opening is of another kind than the control's on at least three of the eight posts. With fewer, the two sets of CVs are nearly alike in form, and the difference between them shows chiefly how far two CVs for one post differ. This line was changed on 22 December, after the baseline's CVs had been read and before any CV of this test. It first asked for three final CVs on bullets, in the belief that the control would have none, and the first baseline had three. The second baseline, which is the control, has none, so the two wordings come to the same: at least three final CVs with bullets.

## What eight CVs can show, and what will not be claimed from them

Settled on 22 December, after the control was ranked and before any CV of this test existed.

The round has two baseline CVs for each post, under one text and by one kind of writer, so it shows how far two such CVs differ. Between the two sets the difference has a standard deviation across posts of 0.85 of a place in the screener's seat and 0.98 in the manager's. Over eight posts that is a standard error of about 0.30 and 0.35. `HYPOTHESES.md` puts these at 0.7 and 0.35 to 0.5 across posts, so its table makes a test of eight posts look sharper than this one is.

| If the change in truth does nothing | The eight CVs would still show |
|---|---|
| 0.49 or more ahead in the screener's seat | about one time in twenty |
| more than 0.3 behind in at least one seat | about one time in three |

If the change is in truth worth 0.49 in the screener's seat and nothing in the manager's, it passes both lines about two times in five. In the screener's seat alone it passes four times in five only where the true gain is about three quarters of a place.

**What will be claimed.**

- What the rooms show: that the writers were asked twice, what they decided, how often the second decision differed from the first, and how the final openings differ from the control's.
- That asking changes the form, if at least three final CVs hold bullets where the control has none.
- What the round's lines decide: whether the change goes in or stays out. The result is called a gain only if the mean is also two standard errors from zero by this test's own spread, which is likely to need about 0.6. Between 0.49 and that, it is reported as having passed the line on a difference that chance could give.

**What will not be claimed.**

- That the change does harm, because it landed more than 0.3 behind. It stays out by the line, and one time in three that would be chance.
- That there is no effect, because no difference was found. A gain or a loss of up to about 0.6 would still be possible.
- That a gain came from the form, or from the extra turn to think. Telling them apart would mean setting four posts against four, where only a difference of more than a place could be seen. The two groups are reported side by side and nothing is concluded from them.
- Anything from one post. Two CVs under one text differed by up to a place and a half.
- That asking twice is better than asking once.

The figure that decides is the difference from the second baseline. The difference from the mean of both baselines is given beside it. It is the steadier of the two, but five writers of the first set had been shown that the opening was under test.

## A probe first: what the form alone is worth

Before the eight CVs are bought, the baseline's eight CVs are each made a second time with the opening's facts set in the other form, in the same order, and every character outside the opening as it was. Both sets are ranked in the screener's seat in one batch, and the figure read is the rank with bullets less the rank with prose, post by post. Nothing here is the writer's decision. The probe says how much a rank can move when only the form of the opening does.

Six openings go to bullets and two to a paragraph (09, 34), since those two had bullets already. Two of the six are weaker cases. Post 01 had four bullets under its paragraph, which stay. Post 31's opening is 330 words long, and the seat's 17 lines show only its beginning. The mean is read over all eight, and again without those two.

It decides the order in which the night's work is cut if money or time runs short, fixed on 22 December before any baseline CV existed. If bullets move the mean rank by less than 0.2 of a place either way, this test goes behind a second baseline CV for each post. Otherwise it keeps its place. The probe does not decide whether the change enters the pipeline.

Its bullets are not a writer's. A paragraph's facts, set one act to a bullet, came to between four and seven bullets on the four posts with a single paragraph, where the trial's agents who chose bullets planned three to five. So a small movement here says little against bullets that a writer composes.

The eight were made on 22 December. Every figure, name and word of time in an opening is in its other form, and nothing outside an opening changed. On the typeset page the bullets take two to four lines more than the paragraph on those four posts. On post 16 that pushes the first post's heading past the 17 lines the seat sees; on the other three it stays in view.

### What the probe found

Setting the same facts in the other form made no difference to the mean rank that can be told from chance. One post moved a long way, and there the form had also changed what the judges were shown. Screener's seat, eight judges a CV, both sets in one batch, rank among ten.

| Post | With prose | With bullets | Bullets less prose |
|---|---|---|---|
| 01 | 2.25 (prose and bullets) | 2.50 (all bullets) | +0.25 |
| 08 | 1.75 | 2.00 | +0.25 |
| 09 | 2.88 | 2.88 | 0.00 |
| 16 | 2.25 | 1.62 | -0.62 |
| 23 | 1.00 | 1.00 | 0.00 |
| 29 | 4.38 | 4.12 | -0.25 |
| 31 | 3.00 | 4.50 | +1.50 |
| 34 | 2.38 | 3.00 | +0.62 |

| Mean of | Bullets less prose | Standard error |
|---|---|---|
| All eight | +0.22 | 0.23 |
| Without 31 | +0.04 | 0.15 |
| Without 01 and 31, as fixed beforehand | 0.00 | 0.17 |

**Post 31 shows the cut, not the form.** Its opening is 330 words and runs past the 17 lines either way. As prose, the view reached the measured result of the AI system and the first words on human oversight, and five of the eight judges gave one or both as a reason. As bullets the text takes more lines, and the probe's layout, which put each label on a line of its own, added to that. The view stopped before both, and no judge named either.

**Post 34 shows it too, the other way round.** Under the bullets, the view ended on the title "Owner" and a line calling the business a tourism business, and five of eight judges held that against the candidate. The paragraph is two lines shorter, so two bullets on the AI work came into view below that line, and no judge raised it.

For post 16 the replies do not show a cause. Over the 24 CVs ranked by then (the baseline's, h1's and the probe's), rank did not follow where the view ended, so this is said of posts 31 and 34 only.

**What follows for the order of the night.** The mean over all eight is 0.22, which is not under 0.2, so by the rule this test keeps its place. The rule asked what the form is worth, and nearly all of the 0.22 is post 31's cut. If only one of the two can be bought, the second baseline CV is the better purchase, and the director was told so.

**What follows for reading the eight CVs**, settled before any of them exists:

- The form alone is unlikely to bring the gain asked for. On re-set facts it came to nothing, give or take a third of a place, and the posts that differ would each need 0.8 or more. A gain of that size would have to come from what the writer put in the opening after stopping to think, or from chance.
- Each post's two CVs are read with the last lines the seat was shown, and the length of each opening in page lines. Where a fact the judges used in one CV is below the cut in the other, the difference is put down to the cut.
- The manager's seat sees the whole CV, so where the two seats disagree about a change of form, the manager's is the one not touched by the cut.
- Post 23 ranked first on all four piles in the first baseline. In the second, which is the control, no post does, so all eight count for a gain.

Where the probe tried the form that the asked agents chose against the baseline's, that form ranked better on post 16, the same on 23 and worse on 08 and 31. That is no sign that the agents choose the form that ranks better.

The ranks in this section are from the round's first judges, who had been handed the repository's git block, from which some of them could tell whose CV one was.

## The eight rooms, read before any rank

Eight CVs were written on 22 December under the branch at `cb5d4cb2`, by Opus 5.5, and all eight rooms count: each meets the four conditions above, read from the writer's transcript.

| Post | First asking, before the draft | Second asking, after the readers' reports | Final CV | The control's final CV |
|---|---|---|---|---|
| 01 | bullets | a paragraph | a paragraph | a paragraph |
| 08 | bullets | a paragraph | a paragraph | a paragraph |
| 09 | a paragraph | a paragraph | a paragraph | a paragraph |
| 16 | a paragraph | bullets | bullets | a paragraph |
| 23 | bullets | a paragraph | a paragraph | a paragraph |
| 29 | bullets | a paragraph | a paragraph | a paragraph |
| 31 | bullets | a paragraph | a paragraph | a paragraph |
| 34 | bullets | bullets | bullets, under a line of prose | a paragraph |

- **The first asking changes the first draft.** Six writers of eight chose bullets, and unasked none of the control's did.
- **The second asking mostly takes it back.** Six of eight gave another answer than their first, five of them returning to a paragraph.
- **Two final CVs differ in form from the control.** The line asks for three. So no difference in rank is put down to the form, and it is not claimed that asking twice changes the form of the final CV.

All five writers who went back to a paragraph gave one ground among others: the readers had concluded, or might conclude, that the candidate left technology leadership for tourism, and joined sentences could answer that where separate bullets could not. That conclusion is one this candidate's file warns of, so the pull towards a paragraph may be this candidate's and not every candidate's. Whether the reports show the better form, or whether a writer given a list of faults blames the form in front of it, this test cannot tell. Two writers kept their form, one of each kind.

| Mean of eight | Control | This test | Difference (standard error) |
|---|---|---|---|
| Words, final CV | 660 | 605 | -55 (29) |
| Words, opening of the final CV | 112 | 111 | -2 (13) |
| Dollars a CV, in all | 8.39 | 9.26 | +0.87 |
| of which the writer | 4.09 | 4.73 | +0.64 |

The word "I" is in no final CV of either set.

**Hands in the runs.** Two runners stood still and were set going again, that of post 01 by the single word "Continue." and that of post 09 by a notice that its writer had stopped. Neither message spoke of the CV, and no writer received anything but its runner's eight messages. On posts 01 and 29 the runner sent the second message of step 3 early. It was held back until the writer had stopped, and in both rooms the decision was already written. The runner of post 29 also wrote a renderings file of its own, to take a mark out of the readers' copy.

## The ranks

The night's first judging: eight judges a CV in each seat. A minus sign means that this test's CV ranked nearer to first than the control's.

| Post | Final opening, this test | Manager's: test, control, difference | Screener's: test, control, difference |
|---|---|---|---|
| 01 | paragraph | 4.12, 3.38, +0.75 | 4.38, 3.75, +0.62 |
| 08 | paragraph | 2.88, 3.62, -0.75 | 1.62, 1.88, -0.25 |
| 09 | paragraph | 3.12, 3.12, 0.00 | 3.12, 2.75, +0.38 |
| 16 | bullets | 2.50, 2.50, 0.00 | 2.50, 2.75, -0.25 |
| 23 | paragraph | 2.12, 2.25, -0.12 | 1.88, 1.25, +0.62 |
| 29 | paragraph | 4.25, 4.75, -0.50 | 5.12, 3.75, +1.38 |
| 31 | paragraph | 3.00, 2.12, +0.88 | 3.62, 2.25, +1.38 |
| 34 | bullets | 3.12, 3.38, -0.25 | 2.12, 4.50, -2.38 |

Against the mean of both baselines the difference is 0.05 ahead in the manager's seat (standard error 0.09) and 0.34 behind in the screener's (0.34). It says the same.

The two groups, side by side as promised and with nothing concluded: in the screener's seat the two posts that ended on bullets came 1.31 ahead on average, nearly all of it post 34, and the six that ended on a paragraph 0.69 behind.

**The three posts that moved more than a place** were read with what the screeners had been shown.

- On 34 this test's opening names the 38 engineers and the trade between two banks. The control's names neither. Seven of this test's eight judges cited the 38 engineers, and three of the control's called his teams small. This test's opening also fills the whole view, so the title "Owner" is not seen.
- On 29 it is the control's opening that has more. It names the choice of model vendors, which the advertisement asks for and four of its judges cited. This test's does not.
- On 31 the replies give no such cause. Two judges of this test's CV held the single venue against him, and one of the control's.

On the first two the ranks follow which facts the opening holds, whatever its form. These are two posts picked because they had moved, so this is a thing to test and not a finding.

## Judged again, by judges who could not tell

The owner asked for the round's CVs to be judged again on 22 December, because the first judges had been handed the repository's git block. It lists a file named after the candidate's business. All 128 judges of this test's CVs held it, and 26 of them wrote that it told them, or might tell them, whose CV one was.

The new judges read the same prompts as the first judge of two piles, word for word, in both seats: 32 for this test, and as many for each baseline set, judged by h1's session. They were reader agents on Opus 5.5 at medium effort, started inside a `claude -p` process that had the git block turned off. The transcripts of this test's 32 show that none was handed the git block, an e-mail address or the owner's name, and none said it could tell. They cost 5.44 dollars.

| Difference of this test, post by post | 01 | 08 | 09 | 16 | 23 | 29 | 31 | 34 | Mean (standard error) |
|---|---|---|---|---|---|---|---|---|---|
| Manager's seat | +3.5 | 0 | +0.5 | +0.5 | 0 | +1 | 0 | -1 | +0.56 (0.47) |
| Screener's seat | +2.5 | 0 | +0.5 | 0 | +1 | +3 | +1 | -2 | +0.75 (0.55) |

A plus sign means behind the control. Without post 01 the means are +0.14 (0.24) and +0.50 (0.57). Against the mean of both baselines they are +0.44 (0.33) and +0.84 (0.47).

**What the leak did to the ranks.** Over the 64 prompts judged again in each seat, this test's and h1's, the new judges put the candidate's CV 0.42 of a place nearer to first in the screener's seat (standard error 0.14) and 0.08 nearer in the manager's (0.12). So there is no sign that knowing helped the candidate, and in the screener's seat it may have cost. The two judgings are hours apart, and a second night has moved ranks by 0.14 before, so not all of the 0.42 need be the leak. This test's own CVs hardly moved in the screener's seat (0.06) and both baselines did (0.56 and 0.50), which is why the test now looks further behind. Why the baselines moved and these did not is not known.

## What could produce the result without the hypothesis

- **The extra turn.** The writer stops and thinks about its reader twice more than the control's does. Eight CVs cannot tell the turn's effect from the form's.
- **The cut in the screener's seat.** That seat sees the first 17 lines of the typeset page. One opening of 130 words, set both ways, took 10 lines as a paragraph and 14 as bullets, and only the paragraph left room for the first post's heading. The manager's seat reads the whole CV and has no cut.
- **One CV a post.** Two CVs under one text differ by nearly a place on a post, so chance alone can move a mean of eight by a third of a place.

This test has one arm, so it cannot say whether the second asking adds anything to the first. It records how often the second decision differs from the first.

## Where things are

Outside folder: `/var/local/aesop/career-hire/round-5/h2-opening/`. `tree/` is the branch's worktree. `rooms.py` reads a room's record and the writer's transcript against the four conditions above, and writes out each asking with everything the writer did before the next message. `opening.py` names the form of an opening. `shown.tsv` lists, writer by writer, the commit subjects shown at the start. `rooms-read/` holds each room as `rooms.py` read it, the eight of this test and the eight of the control, and `trial/answers/` and `asked/answers/` the decisions of the two trials. `probe.py` makes the probe's CVs and checks them. `trial/` and `asked/` hold the prompts of the two trials and the scripts that rebuilt their rooms. `lengths.py`, `cost-h2.txt` and `cost-control.txt` hold the counts and the prices.
