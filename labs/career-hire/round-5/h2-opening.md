# Round 5, h2: the writer decides, twice, whether the opening is bullets or a paragraph

**State, 22 December 2026:** the change is written, and its wording has been tried at both askings: agents chose bullets for two posts of four. No CV has been written under it. It runs last of the round's tests, and its base and its writer are set by what the other two find.

## The question

Whether a CV ranks better when its writer is asked to decide the form of the opening section, the text between the header and the first post. The hypothesis is the owner's, of 20 December: "if AI the writer has to make a decision if the opening section has to be bullets or a paragraph. It might improve. Such a decision can be made twice. the first time when initially writing the draft, and the second time after prose-stethoscope finish the flagging, and before the writer edit response to the flagging in the second turn." And on the two askings: "You have to be given 2 times separately without the first time revealing that there's second time coming."

## What happens without the question

Nobody asks it, and the answer has always been the same. Round 4's last step left nineteen rooms, on four posts, whose writer worked from a prompt of its own. They hold 57 approaches' tops and 62 versions of a CV, and every one opens on a paragraph. In the versions it is 81 to 153 words long.

Two things in a writer's room lean that way. The candidate's page style calls the section "the opening paragraph" and sets it in a block of its own. The Genre Definition describes a summary as "a few lines of prose, or a few labelled lines". Whether either is the cause was not tested.

## The change

Branch `round-5-h2-opening`, from `6b8455fb`. Steps 3 and 4 of the writer's `turns.md` are each sent as two messages. The first of each asks for the decision and its reason, and ends the turn. The second asks for the writing, with the opening in the form decided.

| Asked | When | Written in |
|---|---|---|
| First | The approach has been chosen, and no draft exists | `selection.md` |
| Second | The readers of the first draft have reported, and nothing has been changed | `examine.md` |

Both messages put the question in the same words, "for this post and this reader", and both say that the form the section has now, and the form the page style has for it, leave the question open. Nothing the writer is sent or handed before the second asking speaks of one. The runner's text, `hire.md`, does say it, and says that the writer is not told.

`examine.py step` prints a divided step as two messages. The number of steps and versions, the readers, the judges and the Genre Definition are as they were.

## The wording tried, with no CV written

Four of the nineteen rooms were rebuilt as they stood just before step 3, and again as they stood just before step 4. Eight fresh agents, on Opus 5.5 at medium effort, were each given one room and sent that step's first message, and no other. Their transcripts show Opus 5.5 for every answer.

| Post | Asked before the first draft | Asked after the readers' reports |
|---|---|---|
| Research engineer | bullets | bullets |
| Chief AI officer | bullets | bullets |
| Director of AI engineering | a paragraph | a paragraph |
| Software engineer | a paragraph | a paragraph |

- The question changes the form. The same four posts had only paragraphs when nobody asked.
- The answer went with the post, or with the approach chosen for it. The two agents asked about one post had not seen each other's work, and agreed on all four.
- All eight wrote the decision where they were told to, and stopped. None drafted a CV or changed one.
- One agent asked at step 4 gave the page style's slot for a paragraph as a reason. Only step 3's message had said that the page style leaves the question open. Step 4's says it now, and has not been tried again since.
- The reasons are more than a choice of form. Asked after the reports, an agent also settles what the opening should drop and how long it should be. So the extra turn may change the CV where the form stays the same.

## Lines, fixed before any CV

Eight CVs, one a post, are set beside the control the round's plan names: the CVs of the same posts, on the same base and by the same writer, without the change.

**The change was carried out in a room** when all four are true. A room that fails one is not a result.

1. The writer was asked twice, each time in a message that did not also ask for writing.
2. No version of the CV was written or changed between an asking and the writer's stop.
3. The first draft opens in the form decided first, and the second version in the form decided second.
4. Nothing said before the second asking told of it, and the writer opened none of the pipeline's own files.

**What the ranks decide**, from the mean over the posts:

| Result | Decision |
|---|---|
| At least 0.49 of a place ahead in the screener's seat, and no more than 0.3 behind in the manager's | The change goes into the pipeline |
| More than 0.3 behind in either seat | It stays out |
| Anything between | No gain shown at this size. It stays out, and the row in `HYPOTHESES.md` keeps the figures |

**What the forms decide.** A difference in rank is put down to the form only if at least three of the eight final CVs open on bullets. With fewer, the two sets of CVs are nearly alike in form, and the difference between them shows chiefly how far two CVs for one post differ.

The trial suggests that about half the posts will change form. If the form is all that matters, a mean gain of 0.49 over eight posts then needs a gain of about a whole place in the four that changed. A smaller gain from the form is likely to be missed by this test.

## A probe first: what the form alone is worth

Before the eight CVs are bought, the baseline's eight CVs are each made a second time with the opening's one paragraph set as bullets: the same facts in the same order, and every character outside that paragraph as it was. Both sets are ranked in the screener's seat in one batch. Nothing here is the writer's decision. The probe says how much a rank can move when only the form of the opening does.

It decides the order in which the night's work is cut if money or time runs short, fixed on 22 December before any baseline CV existed. If bullets move the mean rank by less than 0.2 of a place either way, this test goes behind a second baseline CV for each post. Otherwise it keeps its place. The probe does not decide whether the change enters the pipeline.

Its bullets are not a writer's. A paragraph's facts, set one act to a bullet, came to five to seven bullets in the trials, where agents who had decided for bullets planned three to five. So a small movement here says little against bullets that a writer composes.

## What could produce the result without the hypothesis

- **The extra turn.** The writer stops and thinks about its reader twice more than the control's does. If posts where the form stayed a paragraph gain as much as posts where it changed, the gain is the turn's and not the form's.
- **The cut in the screener's seat.** That seat sees the first 17 lines of the typeset page. One opening of 130 words, set both ways, took 10 lines as a paragraph and 14 as bullets, and only the paragraph left room for the first post's heading. The manager's seat reads the whole CV and has no cut.
- **One CV a post.** How far two CVs under one text differ is not known, so a single post's difference says nothing.

This test has one arm, so it cannot say whether the second asking adds anything to the first. It records how often the second decision differs from the first.

## Where things are

Outside folder: `/var/local/aesop/career-hire/round-5/h2-opening/`. `tree/` is the branch's worktree. `rooms.py` reads a room's record and the writer's transcript against the four conditions above, and writes out each asking with everything the writer did before the next message. `opening.py` names the form of an opening. `probe.py` makes the probe's CVs and checks them. `trial/` holds the trial's prompts and the script that rebuilt its rooms, and `checks/` the two typeset pages and the replay of the step command.
