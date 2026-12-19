# Round 4's tests of its judges and of E: rank barely hears a spoiled form, and the long opening is written before E and lengthened in it

Five tests, run on 19 December 2026 on CVs the round had already written. No CV was written for them and nothing in the method changed. Paths starting `round-4/` are in the outside folder, `/var/local/aesop/career-hire`; each test's folder holds a `LINES.md`, fixed before it ran, its scripts and its tally.

## The problem

Round 4 holds that the CV's departure from its genre lies where the series' two means of improvement, competition between versions and review by judges, cannot reach it. That claim has parts, and none had been measured: whether the judges' ranking hears a fault of form, whether their comments do, whether the sentence readers do, and which part of E moves a CV's form after the first full draft. Two questions on who writes and who judges stood beside it: whether a judge favours writing by its own vendor's model, and whether the sentence readers' flags can choose between writers.

## What was found

| Test | Folder | Result |
|---|---|---|
| 1. Which step of E changes the form | `round-4/t4` | Under the pipeline E adds almost no first person: two words net over four rooms. It lengthens the opening by 48 words net over those rooms, mostly where the writer answers the judges' comments. Three quarters of the opening's excess over other people's is already in the first full draft. |
| 2. The sentence readers on other people's CVs | `round-4/t5` | Other people's CVs draw 2.8 flags per 100 words, round 4's 3.0, the pipeline's 1.7. The count of flags does not tell a CV in the genre from one out of it. |
| 3. Sixteen CVs, twelve spoiled in form, ranked | `round-4/t1` | The screener's seat sees none of three spoils. The manager's seat marks a doubled opening down by 0.19 of a rank and a list of tool-level skills by 0.75, and does not see bullets merged into paragraphs. |
| 4. Judges' comments with other CVs in view | `round-4/t6` | No difference. Alone, half of the judges already name a fault of form; none objects to a consistent first person in any arm. |
| 5. Each vendor's writer before each vendor's judges | `round-4/t7` | Nothing shown either way. Every draft ranks between first and third. |

## Test 1: which step of E changes the form

**Rooms.** The twelve full-HIRE rooms of 18 December on the round's four posts: four under the pipeline with the Genre Definition, and eight under the method before it (the redo's two arms).

**Measure.** A script counts every version a room kept. A second lists each sentence that is new in a version and holds a first-person word or stands in the opening, 315 in all. One reader a room set each against the writer's own record in `examine.md` and named the step the record gives as its cause. The net change in first-person words and in the opening's words at each version was then shared among the steps its new sentences were traced to.

| | Pipeline, four rooms | Method before the Definition, eight rooms |
|---|---|---|
| First-person words, net, first draft to last version | +2 | +18 |
| of which traced to the sentence readers' rows | +0.3 | +11.5 |
| of which traced to the judges' comments | −2.3 | +1.0 |
| Opening's words, net | +48 | +57 |
| of which traced to the judges' comments | +21.6 | +44.2 |
| of which traced to wording said again after the comparison | +11.1 | +6.4 |
| of which traced to the sentence readers' rows | −0.9 | −3.2 |

- **Under the pipeline the rise in the first-person rate is mostly a shorter CV.** The rate rose on two posts of four while the count of first-person words hardly moved, because E cut 5 to 13 per cent of the CV's other words on three posts. On two of the four the first full draft already stood above the comparison CVs' range, at 1.45 and 1.43 per 100 words, in the opening and in the line under each post.
- **Before the Definition, E did add the first person,** and most of what it added came where the writer answered a sentence reader's row.
- **The opening grows in E under both texts,** and the judges' comments are the largest source: 45 per cent of the growth under the pipeline, 78 per cent before it. The openings at the stop are 85 to 162 words under the pipeline, where other people's median is 82.
- **Most of the opening's excess is written before E.** Under the pipeline the four first full drafts' openings run 84 to 139 words, 148 words over other people's median of 82 between them, and E adds 48: of the excess at the stop, 76 per cent was in the first full draft. Under the method before the Definition the eight first full drafts run 96 to 142, and 82 per cent of the excess at the stop was there.
- **At the first full draft the opening has as many sentences as other people's, and longer ones.** Medians under the pipeline: 126 words in 4.5 sentences of 28 words at the first full draft, and 138 words in 6.5 sentences of 21 at the stop. Eight of other people's CVs, the ones test 2 set out as Markdown, their openings found by a rough rule and running from 35 to 200 words: 76 words in 4.5 sentences of 23. So E shortens the opening's sentences to other people's length, and the opening ends with two more of them (`round-4/t4/opening-sentences.py`).

**Against the line.** The line fixed beforehand counted new sentences by step, and by that count the sentence readers lead with 38 per cent, in all twelve rooms, with the judges' comments at 19 per cent. That count measures how much each step makes a writer reword. The net counts above were added after the first tally, because they answer the question the test was run for. The record named no step for 13 per cent of the sentences.

## Test 2: the sentence readers on other people's CVs

**CVs.** Ten of the thirty other people's CVs the lab ranks against, drawn by seed among those of 700 to 1,300 words and set out again as Markdown with no word changed. Two were set aside before any reader ran, their text garbled in extraction. Eight were read by flow, faults, construction, stance and detraction with HIRE's grain, each module a reader of its own, with the reader line the round's other readings used.

| Vector | Other people's CVs, flags per 100 words | CVs flagged of 8 | Pipeline's four | Round 4's four |
|---|---|---|---|---|
| All five modules | 2.8 (1.1 to 4.6) | | 1.7 (1.2 to 2.0) | 3.0 (1.4 to 5.3) |
| detraction.backfiring-qualifier | 0.53 | 8 | 0.13 | 0.09 |
| faults.glib | 0.29 | 5 | 0.03 | 0.31 |
| flow.repetition | 0.27 | 6 | 0.10 | 0.40 |
| construction.long-winding | 0.20 | 5 | 0.56 | 0.31 |
| construction.agent-demotion | 0.09 | 3 | 0.20 | 0.50 |
| flow.missing-link | 0.04 | 2 | 0.00 | 0.20 |
| flow.unprompted-specificational | 0.00 | 0 | 0.00 | 0.13 |

- **Flags are no measure of the genre.** A person's CV in the genre's form draws as many as round 4's CVs, which departed from it on every count.
- **What the readers flag on other people's CVs is mostly those CVs' own faults:** a quality claimed by label ("demonstrating strong technical and leadership…"), a qualifier that shrinks the claim. The line fixed beforehand, which called a vector one that "flags the genre" by its rate alone, could not tell this from the genre and is set aside for the reading of the flagged sentences (`where.txt`). `flow.repetition`, the body repeating the summary, is the one leading vector that reports the form.
- **The vectors built from this candidate's CVs are near silent on other people's:** agent-demotion, missing-link, forgotten-beat, the specificational sentence. They hear what a Claude writer does. A writer of another vendor who does not do it draws few flags and is not shown the better writer by that.
- **Agent-demotion does not flag the verb-led bullet.** Its seven flags, on three of the eight CVs and among 178 bullets, each land on a thing standing where the doer would; none is raised by a bullet leaving its subject unstated. The inference that it draws a writer toward "I" has nothing under it here.
- **No vector hears** how often a CV says "I", how long its opening is, or how many bullets it has.

## Test 3: three spoils of form, ranked

The round's prepared test (`round-4/t1/LINES.md`): four final CVs of round 3 and three spoiled copies of each, at place 5 on the post's four piles.

| Spoiled copy less its original, mean over four posts (standard error) | Screener's seat, top of each CV | Manager's seat, each CV whole |
|---|---|---|
| Opening made twice as long with repeats | −0.12 (0.16) | +0.19 (0.06) |
| Each post's bullets merged into one paragraph | +0.12 (0.22) | +0.12 (0.22) |
| A list of tool-level skills added | −0.12 (0.07) | +0.75 (0.32) |

Above zero, the spoiled copy ranks worse.

- **The screener's seat sees none of the three.** On the two posts that stand mid-pile, the doubled opening ranks half a place and a quarter of a place better than the original. The skills list sits below what that seat is shown.
- **The manager's seat sees the skills list, and the doubled opening by a fifth of a rank.** It does not see merged bullets.
- By the line fixed beforehand the manager's seat may decide a question of the opening's length or of a skills list, and neither seat may decide one of bullet form.

**Conditions that differ from the test as prepared.** One judge a pile, four a CV, where ten were planned. The judges were reader agents on the working account, the sealed judges' account being at its weekly limit until 22 December; these ranks are not to be set beside sealed ranks. Two of the four originals rank first on every pile and could only fall. All 128 replies gave a whole order.

## Test 4: judges' comments, with and without other CVs in view

**Material.** The second version and the advertisement of the pipeline's four rooms. Three arms of four judges a post: the comments the rooms' own judges gave, holding the CV alone; the same request with the nine CVs of the post's first pile below the document; the same request with one sentence in the seat saying the judge has read some hundred applications this year. One reader a post classified the twelve comments in a shuffled order.

| Arm | Comments | Requests | About form | Name the first person | Name the opening's length or repetition | Either |
|---|---|---|---|---|---|---|
| CV alone | 16 | 371 | 6% | 4 | 7 | 8 |
| Nine other CVs in view | 16 | 346 | 4% | 2 | 8 | 8 |
| A seat that has read many | 16 | 356 | 6% | 4 | 5 | 7 |

- **Other CVs in view add nothing to what the comments hear.** Neither line was met, and an arm with writers is not called for on this account.
- **The judges hear a change of person and not the person.** On the advisory post, whose second version mixed an implied subject with "my own" and "I designed", ten of the twelve judges pointed at the slip: all four who held the CV alone, two of the four with other CVs in view, and all four in the changed seat. On the technical post, whose opening says "I built" throughout, no judge in any arm objected, and one praised the summary.
- **On the opening they hear repetition.** Their remarks say the summary tells what the bullets tell. None says it is long beside other people's.
- **The seat held.** In every arm about one request in twenty concerns form.

Two comments of the second arm mention the other applications and so showed their arm to the classifying reader.

## Test 5: each vendor's writer before each vendor's judges

**CVs.** The eight first drafts written under the pipeline for the leadership and the technical post by Opus 5.5, Opus 4.8, Codex and Codex at high effort. Each at place 5 on its post's four piles, one judge a pile, in both seats, judged once by Claude reader agents and once by Codex in an empty folder with the same prompt.

| Mean rank, both posts | Claude judges | Codex judges |
|---|---|---|
| Screener's seat: Claude writers | 1.81 | 1.31 |
| Screener's seat: Codex writers | 1.94 | 1.62 |
| Manager's seat: Claude writers | 1.31 | 1.44 |
| Manager's seat: Codex writers | 1.25 | 1.44 |

No judge is shown to favour its own vendor's writing: the difference the line names is +0.50 on one post and −0.12 on the other in the screener's seat, and within 0.12 of zero in the manager's. No writer ranks better before both vendors' judges on both posts. Every draft stands between first and third on its piles, so the test had little room; a post where the candidate stands mid-pile would show more.

## What the five say together

- **Rank is close to deaf to form, and the seat the series ranks in first is the deafer.** A change of form is therefore read by the form counts and by a person, and rank is kept as the check that nothing was lost.
- **The judges' comments are less deaf than their rank.** They hear a slip of person and a summary that repeats the body. They do not hear a consistent first person, nor an opening that is long beside other people's.
- **The opening is where the fault now sits, and most of it is written before E.** Three quarters of its excess over other people's is in the first full draft, in sentences longer than theirs. E adds the rest, mostly where the writer answers the judges' comments, which themselves say the summary repeats the body. What R asks of an opening is therefore the first place to look for the cause.
- **The sentence readers neither measure the genre nor work against it.** A module for the genre would be asking for something no present vector asks: how an entry reads alone, how many acts it holds, in whose person the CV speaks.
- **Flags cannot choose the writer,** and these eight drafts cannot either.
- **Whether E's later versions are worth their cost over the first full draft is not answered.** On form E adds nothing and lengthens the opening, and in rank the two are level. A reading by a person was not asked for: every final CV of the pipeline's four says "I", "my" or "me" at 1.1 to 1.9 per 100 words, where other people's median is 0.15, and a CV at that rate is rejected by the count without being read.

## Measured the same day, for the cost of later runs

Three counts on records the lab already held, by the scripts in `round-4/t9`. None is a test of the round's theme.

- **The judges who choose between a writer's approaches mostly agree.** Of 151 rounds of four judges kept in the rooms of round 4, of the Genre Definition round and of three tests of December, 111 were unanimous, 26 went three to one and 14 two to two; the version read first was chosen 302 times of 604. A rule that asks two judges first, one wording of the brief in one reading order and the other wording in the other, and two more only where those two differ, would have used 360 judges where 604 ran, and gives the four judges' verdict in each of the 137 rounds the four decided. In 31 rooms that judged all three pairs of approaches, 28 had a winner, and the first pair's winner set against the third approach gives that winner in all 28. Both follow from how the rules are built; the counts say how often each case arises.
- **Two ranking judges of one pile give a CV the same place in 62 to 74 per cent of pairs,** with a standard deviation of about half a place. Round 3's three results, recomputed with one judge a pile drawn at random in place of ten a CV, over eight posts each: a revision from four judges' comments against the final CV, +0.33 for +0.32; first full draft against final CV, +0.02 for +0.02; an edit from one judge's advice against the final CV, +0.48 for +0.49. The standard errors are 0.15, 0.16 and 0.22 for 0.13, 0.12 and 0.20.
- **Reader agents open what they are given.** Of the 288 reader agents started in the session that ran the Genre Definition round, 286 opened only the file they were launched with and the files it names. The other two were sentence readers sent the next module's prompt in turn, as the reading skill's procedure has it.

## Cost

About 40 dollars at the lab's unit prices, not measured: some 290 reader agents on Opus, six runner agents on Sonnet, and 64 Codex judgings on a subscription.
