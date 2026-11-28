# Round 2: the selling frame, ranked

Baseline: the method at `33dd2626`. Under test: the method at `80350f5b`, which is `33dd2626` with `hire-methodology.md` written as selling (the title "Putting a Candidate Forward", the opening told from the person filling the post, each phase opening with the writer's sentence "I am a salesperson and my goal is to sell the candidate", a reader's remark taken as a customer's answer, each change to the page marked `sell` or `check`). Nothing else in the folder differs. Started 29 November 2026 on the owner's word.

## The question

Does a CV written under the selling frame rank better among other candidates' CVs than one written under the method without it?

## What is compared

- **Selling CV:** one writer a post under `80350f5b`.
- **Control:** the CV already ranked for that post under `33dd2626` (round 1's test `final method` in `../round-1/placements.tsv`, and the other applications written again under `33dd2626` after round 1, once ranked). No control is written again, so a drift in the writers since 28 November is not checked.
- **The same for both:** the room tool, the candidate file at `d99ba53e` of the candidate's repository, the career folder copied at the commit the post's control was copied at (`4c85d67f` for stage 1's posts, `d99ba53e` for the others), Opus at medium effort, and the judges the post's control had: for stage 1's posts eight, two on each of the post's four piles; for the others ten, four on the first pile and two on each of the three built from its orders.

## Stages

- **Stage 1:** posts C, G, I, K, H, E, A and F, whose controls rank 4.88, 3.62, 2.62, 2.50, 2.25, 2.25, 2.12 and 2.00. J (1.62) and L (1.00) are at the top and left out.
- **Stage 2, on the owner's word after stage 1:** the other applications whose control, once ranked, has a mean rank of 2.00 or more, the line stage 1 draws, one selling CV each. New posts are added in place of a second CV on a post already tested: a second selling CV on a post still meets that post's one control, whose own run-to-run spread stays in the difference.

## What counts, fixed before any CV was judged

- A CV's rank is the mean of its four piles' mean places among nine rivals, 1 being best.
- A post's gain is the control's rank minus the selling CV's rank, so a positive gain is a better-ranked selling CV.
- The result is the mean gain over the posts, with its standard error from the spread of the posts' gains.
- Better shown: the mean gain is two standard errors or more above zero. Worse shown: two or more below. Otherwise not shown, with the estimate given.
- After stage 1 the result is read before anything is added, and the reading goes to the owner: whether the gain is already good progress, or whether the writers under the selling text did not work as sellers and the frame could be written better. His words: "Does data mean that we already achieved good progress with reframing? Or does it indicate reframing was incorrectly done and could have done a lot better? Before incorporating more test results." Whether the writers worked as sellers is read from their records apart from rank: the changes marked `sell` against those marked `check` in each `examine.md`, and what each page leads with.
- Stage 2, or a change to how the frame is written, follows on his word. His words: "In case the first 8 tests didn't yield significantly better, such as +0.25, that additional test becomes needed or adjusting sales framework is needed", and "if the first 8 show significant improvement, the additional tests are not needed." Where stage 2 runs, the result over all posts is the one reported.
- Reported beside the result, and deciding nothing: each post's gain beside its room (the control's rank less 1) and as a share of it, and the middle and rear posts (C, G, I, K) apart from those near the top (H, E, A, F).
- The owner's bar of 0.26 is not used. His words: "the bar of .26 was the bar that I set up for the combination of 4-direction move. For only one-directional move, I did not need such a high bar." He named no figure for this test.

## What the test can show

A CV written twice from one prompt and one text is two CVs: post I written three times alike ranked 2.38, 3.12 and 3.50, while the judges, shown one CV twice, ranked it 1.69 and 1.75. A selling CV against a control is expected to differ by a standard deviation of about 0.7 a post, as the round-1 CVs did against the CVs before the round. Stage 1's eight posts give a standard error of about 0.25, so a gain near half a rank shows; fourteen posts give about 0.19.

## The other CVs of round 1, on the owner's word

His words, 29 November: "I agree to expand the test and rewrite every cv so far written by end-of-round-1 and haven't been rewritten to sales-soul, to use the current (whic I believe is end-of-round-1-plus-sales-soul - do not proceed if it is not what we tested), in batch of n", the number found from "the machine's ability to run the batch plus running a browser session with some basic browsing such as YouTube", "using opus (the ~/.jail...)".

- **The method** is `sales-hire/` as it stands, which is `80350f5b`: the method at the end of round 1 (`33dd2626`) with `hire-methodology.md` written as selling and nothing else changed. It is what stage 1 tested. None of the three changes discussed for speed is in it.
- **The posts** are the eighteen with a CV under `33dd2626` and none under `80350f5b`: the sixteen other applications written again after round 1, and J and L. Four of the eighteen have a control already at the top (J 1.62, L 1.00 and two of the sixteen at 1.38 and 1.12); they cannot show a gain and can show a loss. The eight applications whose rewrite was cut off have no CV of round 1 and are not in it.
- **Each selling CV** is written as its control was: the same room tool and prompt, the candidate file at `d99ba53e`, the career folder copied at the control's commit (`d99ba53e` for the sixteen, `4c85d67f` for J and L), Opus at medium effort with the office's instructions and plugins loaded, and the control's judges (ten for the sixteen, eight for J and L).
- **The account** differs from stage 1's: these writers, the readers they start and the judges all sign in with the judges' token, on the owner's word. Stage 1's writers ran on the office's account. The model is the same.
- **Writers at a time: three**, after the first half hour at four. Measured with a browser and the owner's other sessions open, four writers and everything they start used 0.6 to 0.9 of the 8 cores on average and 2.4 GB, and the machine as a whole was 31 to 42% busy with 10 GB or more free. The load average was nonetheless 12 at the median and 33 at its highest, and tasks waited for a processor 13 to 23% of the time: a writer starts its readers and its own judges several at once, each a burst, and four writers' bursts meet. The owner had found a load of 29 too high. The load is logged each minute in the test's `load.log`, and the number is in its `writers-at-once`. The judges that rank a page stay at two rooms at a time, one page at a time; a writer's own judges are not under that limit.
- What counts is as fixed above. The result over all posts with a control at 2.00 or more is the one reported, with the posts at the top beside it.

Outside folder: test `round-2/b5`.

## Kimi as the writer

The owner's words: "do 4 tests using kimi (~/.claude-kimi as profile) out of the same 8's set, to see if ranking is better than the before/after round 1". One CV each for posts C, G, I and K, the middle and rear posts, under `80350f5b`, with the same prompt, room tool, candidate file, career-folder copy, effort and judges as stage 1. The writer runs under the Kimi profile, where the model named opus is Kimi K3.1 Pro; that profile has the office's skills plugin at the version the Opus writers had, so the writer runs prose-stethoscope and the other skills the method names, and it has its own instructions and none of the office's other plugins. Each CV's rank is set beside the post's page before round 1, its page under `33dd2626`, and stage 1's Opus CV under `80350f5b`. Four posts give a standard error of about 0.35 on a mean difference, so only a difference near 0.7 shows. Outside folder: test `round-2/b4`.

Inside a Kimi room everything the writer starts runs on Kimi too: the sentence readers, whose script asks for Opus by name and is answered by Kimi's service, the common-sense reader and the writer's own judges between versions. Only the judges that rank the page are the same as stage 1's. The test is therefore of Kimi writing and checking its own page.

**Cut off, 29 November.** All four writers were stopped after 26 to 27 minutes by Kimi's 5-hour usage limit, which the profile's other sessions share; the error names no time of reset, and the service took requests again ten minutes later. Each had a first draft by minute 11 to 13 (Opus: minute 8 to 11 on the same posts) and was part-way through the checks. The room tool ranked the pages as they stood: I 2.88, K 2.38, G 4.12, C 4.75. These are ranks of unfinished pages, G's of a text that lost 58 words in rendering, and are not the result. Each writer's session is saved and can be resumed in its room; a page finished that way is ranked under a label of its own.

**Resumed, 29 November.** The writers of I and C were resumed first, G and K to follow. I's writer ended cleanly after 24 more minutes, 51 in all against 27 for Opus, and its page of 642 words ranked 2.75 by eight judges: the page before round 1 ranked 1.69, the page under `33dd2626` 2.62 and Opus's under `80350f5b` 1.38. C's writer was cut off by the same limit a second time, 47 minutes on and 74 in all against 42 for Opus, and its page is not ranked; G and K were not started again. One finished CV of four says nothing about Kimi as a writer: CVs of one text differ by about a rank.

## Where the material is

Outside folder `/var/local/aesop/sales-voice`, test `round-2/b3`: rooms `b2-<post>-80350f5b-1`, pages, batches and sealed judges, `b2-run.log`.

## Results

### Stage 1, 29 November

Eight selling CVs, 64 judges, none void; the writers cost 117.43 dollars at API prices (26 to 59 minutes each), the judges ran on the judges' account.

| Post | Control | Selling CV | Gain | Room | Gain as share of room | Changes marked sell : check |
|---|---|---|---|---|---|---|
| C | 4.88 | 3.88 | +1.00 | 3.88 | +26% | 24 : 8 |
| G | 3.62 | 3.00 | +0.62 | 2.62 | +24% | 8 : 14 |
| I | 2.62 | 1.38 | +1.25 | 1.62 | +77% | 11 : 13 |
| K | 2.50 | 2.88 | -0.38 | 1.50 | -25% | 21 : 14 |
| H | 2.25 | 2.25 | 0.00 | 1.25 | 0% | 22 : 22 |
| E | 2.25 | 2.25 | 0.00 | 1.25 | 0% | 11 : 13 |
| A | 2.12 | 2.62 | -0.50 | 1.12 | -44% | 20 : 16 |
| F | 2.00 | 1.62 | +0.38 | 1.00 | +38% | 8 : 16 |

Post I's control has sixteen judges, the others eight. The counts of changes are the writers' own, from the end of each `examine.md`.

- **Not shown.** The mean gain is +0.30 with a standard error of 0.22 (1.3 standard errors); better on four posts, level on two, worse on two. The standard error is the one expected for one CV a post.
- **The gain is on the middle and rear posts:** +0.62 on C, G, I and K, three of them better, against -0.03 on H, E, A and F. Four posts a side do not establish the split, and part of it can be the controls' own luck: a control that ranked low partly by its run's draw is beaten more easily by any CV written again. No control was written again, so the two are not told apart; leaving out the two controls at the top tilts the whole mean the same way, by less.
- **The writers worked as sellers.** Every writer wrote the salesperson sentence in its notes, and 125 of 241 changes (52%) were marked sell, against 11 of 34 in round 1's one run under the selling text and 2 of 40 under the text without it. The frame was taken up; it was not done half-way.
- **Nothing in the records says how the frame would be written better.** A writer's share of sell changes does not go with its gain (C 75% and +1.00, K 60% and -0.38, A 56% and -0.50, G 36% and +0.62). The selling CVs are longer than their controls on seven posts of eight. Of the two facts judges cited most in round 1, the "20+ systems of record" line is on seven selling CVs and the status line is off the top of both I's (gained) and K's (lost).

Against the page each post sends, which for C, G, I and K is an earlier page than its control, the selling CV ranks better on C (3.88 against 4.50), I (1.38 against 1.69) and F (1.62 against 2.00), level on G, H and E, and worse on K (2.88 against 2.38) and A. C and F send the selling CV since 29 November (candidate's repository `a86cf46f`). I keeps its page of 26 November on the owner's word, which was given before the selling CV's rank was known; a level post keeps the page it sends. Choosing pages is delivery to the candidate, not part of the test.

The reading goes to the owner; what follows is on his word.

Of the other applications, sixteen have a ranked control (`delivery/ranks.tsv` in the outside folder); fourteen stand at 2.00 or more and are stage 2's posts, and two, at 1.38 and 1.12, are at the top. The eight applications whose rewrite was cut off join once written and ranked.
