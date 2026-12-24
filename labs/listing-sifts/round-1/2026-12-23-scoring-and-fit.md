# Round 1: how listings are scored and fitted, 23 December 2026

- **Closed at aesop `3c30d7a5`.** The round closed on 23 December 2026, and the pipeline at that commit is the state it closed at. Stars and fit are judged in two turns, by two agents. Fit is two figures, how far a listing's subject is one the applicant has worked in and how well the applicant could carry out its role, and a listing's fit is the square root of their product. The shortlist ranks by stars multiplied by fit. Chance, the figure the scorer judged beside the stars, is gone, with its base, its tags, its list of unmet requirements and its rule on "open" requirements.
- **Listings the applicant can do now rank above those the applicant cannot.** On 39 listings that separate judges had sorted beforehand, one the applicant can do scored above one the applicant cannot in 76% of pairs under the scorer's chance, and in 100% under the one-figure fit, in both of its runs.
- **Two figures order the applicant's own answers better than one.** In a trial of four wordings of fit, a listing the applicant would submit to scored above one the applicant would not in 94% of pairs in both runs of the two figures, against 75% and 78% for the two one-figure wordings of fit run beside them. In the shortlist's order, over 20 answers, the share rose from 76% to 86%.
- **The stars barely moved.** Taking chance out of the scorer's prompt left the mean at 2.69 stars, and 97% of listings moved by half a star or less.

## The question

No hypothesis was written down before the tests. The round began with a fault the owner found on the shortlist. A listing for formal proofs in a proof assistant (the proof listing, below), which asks for a master's degree in mathematics or logic, was shortlisted, though nothing in the applicant profile shows that work. Its `chance_base` was 10, exactly the shortlist's floor. Its list of unmet requirements was empty, and its reason called both core requirements "open".

The cause was one line of the scorer's prompt: "A requirement the profile's facts are silent on is open: it is not listed as unmet, and it takes a smaller cut than an unmet one." The line had come in on 8 December (aesop `4f0d5130`), in place of one that counted whatever the profile does not show as unmet. An applicant profile records what the applicant has done and not what the applicant has not, so a core skill the applicant lacks was nearly always open. Eight listings drawn at chance figures of 0, 3, 5 and 10 showed the pattern. A requirement the profile contradicted, such as a language, a profession or a permit to work, was unmet and brought chance down to between 0 and 5. A core skill the profile does not mention was open, cost little, and left a listing near 10 with no gap listed.

The owner put the question as a choice between two directions. One splits chance into several figures and joins them by a formula. The other asks for one figure, with a prompt that tells the judge it forecasts an outcome and does not check claims against evidence. Three conditions were stated before their results were known:

- for the trial of the two directions, by the session that ran it: one figure wins if the proof listing lands near 0, the listings the applicant can do come out clearly above those the applicant cannot, and two runs agree;
- for the redo, by the owner: a higher fit has to be a really higher fit, and if it is, scoring becomes two turns and every scorable listing is judged again;
- for the stars, the owner's expectation: taking chance out of the scorer's prompt would change the stars little.

The move from one fit figure to two had no condition fixed beforehand. Its wordings were compared on the applicant's answers, below.

## The baseline

The baseline is the pipeline before the round's first change, `e69b2311`; the last SIFTS commit before it is `d6518693`. Its figures are the registry's as they stood on the morning of 23 December, written under that version and earlier ones. That morning, before the trials took their figures, the chance of some listings, 1,916 at 3 stars or more among them, was judged again under `362962da`, the round's first measured change. One scorer judged each batch on both axes: the things the applicant weighs, from which stars are computed, and chance. Chance was `chance_base`, a figure from 0 to 100, multiplied by 1.15 for each of the campaign's tags that applied and capped at 95. The campaign's shortlist was three floors with no size: stars at least 3, chance at least 10, and chance at least 50 − 10 × stars. Stars ordered it, and chance only broke ties.

What the baseline looked like:

- **Chance.** Of 18,459 scored listings, 37% had a `chance_base` of 0 to 3. The figures piled up on a dozen numbers (1, 2, 3, 8, 10, 12, 15, 18, 20, 22, 25, 30) and skipped their neighbours: 9, 11 and 13 were given 107, 29 and 19 times, against about 1,000 each for 8, 10 and 12. No figure had been compared with an outcome.
- **Stars.** Of the 326 shortlisted listings queued for submissions that day, 89% had between 3 and 3.49 stars. 320 scored listings shared one profile of judgements worth exactly 3.05 stars. So among listings at about 3 stars, chance decided which were shortlisted.
- **Who could do the work.** Fourteen judges on Opus were asked, for the 326 queued listings and the proof listing, whether the applicant can do the work each is for (`prompts/audit-can-the-applicant-do-the-work.md`). Of the queued listings, they answered covers for 191, partly for 104 and no for 30, and left one without a verdict. The proof listing, added as a known case, came back no. These verdicts are the "can" and "cannot" of the trials below.

## The boundary

What the round changed:

- **The scorer reads the whole applicant profile** (`362962da`). In the night's run, of 22 to 23 December, 237 of 427 scorers never opened the profile's file that holds the applicant's record. Their listings came to a chance of 20 or more in 7 cases of 100, against 17 where it was read, and on the same 51 listings judged both ways the mean chance was 12.5 without the file and 22.3 with it. The night's session also found that a batch's mean chance ran from 9 to 32 depending on the agent that judged it.
- **The scorer's result format** (`e69b2311`): each judgement is an object with a figure, and `chance_base` is a whole number. It repaired a wording that the night's scorers had read two ways. No measurement of it was recorded.
- **Two turns** (`b31dbce5`, `660ddc37`): the scorer judges the things weighed alone, and a fit judge, a fresh agent that is not shown the stars, judges fit after it. Either turn can be judged again with `--redo`, and `apply` writes a turn's result files in one write.
- **The shortlist's order** (`f295631c`): stars multiplied by fit.
- **Fit as two figures** (`3a97a2f5`): `subject` and `role`, with fit computed as the square root of their product, so that neither makes up for the want of the other.
- **Pay computed from its amount** (`250a183c`): a thing weighed that an amount decides is computed from its column whenever the stars are, a stated range by its middle, and the scorer is no longer asked for it.
- **The judges' agent type** (`fa8c61d6`): `sifts-judge`, which can read and write files and nothing else, in place of a reader agent borrowed from another skill.
- **The methodology's wording** (`3c30d7a5`), set out under the last step below.

What the round held: the things the applicant weighs other than pay, with their guidance and scales, and the formula of the stars; the conditions and how they are settled; the reader, the researcher and the condition checker; the applicant profile.

What changed the same day beside the round and is outside it: the pay a copied listing states counts as the listing's, and the pay floor applies to copies (`12a1c764`, `146c7090`, and the campaign's `cfcdb65640`), which took the shortlist from 3,121 to 2,888; a page that says when its listing will close is no longer taken as closed (`f59e9a8c`); and the shortlist was checked again on two conditions.

## What was run

### One figure or three, for chance

39 listings, judged under two wordings of chance (`prompts/a-chance-one-figure.md`, `prompts/b-chance-three-figures.md`). They were the proof listing, 9 the audit called no, 4 partly, 8 covers, 12 at a chance of 1 to 8 with no gap listed and a reason that called something open, and 5 whose publisher had answered a submission. Of those 5 answers, four declined and one was an automatic acknowledgement. Wording a asks for one figure, the chance of an invitation to a first interview. Wording b asks for three, whether the publisher can engage the applicant at all, whether it would believe the applicant can do the work, and whether it would pick the applicant from those who submit, and multiplies them. `chancetest-compare.py` computed the table.

| | Registry | a, Sonnet, two runs | a, Opus | b, Sonnet, two runs |
|---|---|---|---|---|
| The proof listing | 10 | 1, 1 | 1 | 0, 1 |
| Mean of the 9 the audit called no | 21 | 3, 4 | 4 | 2, 3 |
| Mean of the 8 it called covers | 30 | 19, 18 | 19 | 10, 14 |
| A "covers" listing above a "no", of the 72 pairs | 76% | 99%, 97% | 94% | 89%, 93% |
| Two runs' rank agreement, and their mean gap | | 0.94, 2.5 points | 0.86 against the first Sonnet run, 1.9 points | 0.93, 2.2 points |

One figure met the session's condition. Three figures had been the fallback should one figure fall short. They separated the listings less well than one figure, at 89% and 93% against 94% to 99%, and the owner had warned that an elaborate formula breeds problems that are hard to explain, so b was dropped. Each of the 12 low listings stayed low under a, at 1 to 7, for a skill or a permit the profile does not show. The figures under a ran lower than the registry's, because the wording counts the other applicants and the right to work.

### Fit in one figure

The owner found several problems in wording a and asked for a rewording. Its examples suited one kind of work only, where SIFTS serves every kind of listing. It hardened the owner's words: "nobody" and "everyone" where the owner had said that a profile may not include every detail. In the owner's experience, a line that reads as an exception comes to govern the judgements the prompt leaves to its general rule, and wording a had such lines on degrees, years asked of a tool, what a listing only prefers, and specialities. And most of what wording a asked was how well the applicant fits, while a chance also turns on the competition, which the old figure had never reflected either. So the figure was named for what it measures, fit. Wording c (`prompts/c-fit-one-figure.md`) has no examples and one general rule: where a listing asks for something the profile does not mention, consider whether it is likely, or can reasonably be expected, of a person with such a profile.

Two runs of c on Sonnet, on the same 39 listings:

| | c, first run | c, second run |
|---|---|---|
| The proof listing | 4 | 4 |
| The 9 the audit called no | 12 to 45 | 10 to 50 |
| The 4 it called partly | 35 to 60 | 42 to 62 |
| The 8 it called covers | 48 to 75 | 52 to 78 |
| A "covers" listing above a "no" | 100% | 100% |

The two runs agreed on the order at 0.97, with a mean gap of 5 points on a wider scale than chance's. The 12 low listings came to between 5 and 45. A permit to work or a place came up in 2 of the 39 reasons in one run and in 9 in the other.

### Whether a higher fit is a higher fit

Two judges on Opus were each given 100 pairs drawn from the 39 listings, with no figures, and asked which listing of a pair asks for what the applicant would better be able to meet (`prompts/pairs-which-fits-better.md`). The fit of a listing was the mean of c's two runs.

| Gap in fit | The judges chose the listing with the higher fit |
|---|---|
| 3 to 9 points | 34 of 50 |
| 10 to 19 | 43 of 50 |
| 20 to 34 | 50 of 50 |
| 35 or more | 49 of 50 |

The owner's condition was met. Two listings less than 10 points apart are close to a tie.

### Two turns, and every listing judged again

The two turns were built and tested on copies of the campaign. 449 made-up result files of the stars went in as one write, then 4,600 real ones, and a redo replaced 5,480 fits in one write. `registry-check.py` gave the same 22 findings before and after.

Then the stars were judged again for every scored listing, 17,946 in 449 batches of 40 on Sonnet. A second run of the stars on 400 random listings, planned to tell change from wobble, was dropped on the owner's word, since only the chance had left the prompt.

| Stars | Old | New |
|---|---|---|
| Mean, the first 504 | 2.70 | 2.69 |
| At 3 stars or more, of those 504 | 147 | 147 |
| Mean, all 17,297 | 2.69 | 2.69 |
| At 3 stars or more, of all 17,297 | 5,374 | 5,335 |

`prepare` draws rows in random order, so the first 13 batches to come back were a random draw from the 17,946: 520 listings, 504 of them with old stars to compare. The last comparison covered 17,867 listings, 17,297 of them with old stars. Of the first 504, 56% kept exactly the same stars, 87% moved by 0.25 or less and 98% by 0.5 or less, with no drift either way. Over all 17,297, 97% moved by half a star or less. Of the 504, four of the seven things weighed kept their figure on 96% to 99% of listings and three on 79% to 87%. The owner's expectation held. Many listings sit at the 3-star line, and 17 of the 504 fell below it while 17 others rose to it. So fit was judged from 2.75 stars, for 7,643 listings, which lets the line move either way without another judgement.

The campaign changed over at its commit `cc5312f7ce`. It then held 3,216 open listings at 3 stars or more, in the order of stars multiplied by fit, and 3,221 once the last seven were judged. The proof listing had a fit of 4 and stood at place 2,677.

### Where the shortlist is cut

The session running the round tried cut-offs on stars multiplied by fit (150, 170), a floor of 50 on fit, the old chance line translated into fit, and stars minus 2 multiplied by fit. The owner called choosing a number the wrong thinking. The shortlist is an ordered list, and work goes down it from the top while the next listing is worth a submission.

The session then read 40 listings drawn from places 1 to 1,350 of the shortlist, with the figures hidden, and judged each before looking at its place. It found 18 of 18 worth a submission in places 1 to 370, 4 of 13 in places 380 to 720, and 4 of 9 in places 830 to 1,300. Its verdicts came in four grades, and an order agreed with them on a pair of differently graded listings where it put the better one first. Seven orders were compared: stars multiplied by fit agreed on 73% of such pairs, fit alone on 66% and stars alone on 58%; (stars − 2) × fit agreed on 69%, (stars − 2.5) × fit on 65%, fit + 10 × stars on 70% and fit + 20 × stars on 71%, which 40 listings cannot tell apart.

### The applicant's answers

The applicant was shown listings near the boundaries, each with what bears on the decision, and answered yes, no or either, 16 at first and 20 in all: 16 yes, 3 no and 1 either. The answers are a check on common sense and not decisions the formula has to keep; in the owner's words, "you cannot record my choices as final decision from the user that formula must stick to". Of the first 16, the 8 from places 1 to 650 were all yes, and the 8 from places 950 to 1,700 were 4 yes, 3 no and 1 either.

The single fit put a listing the applicant would submit to at 14 and one the applicant would not at 28. The reasons showed why: a single figure marks a listing down as far for a title the applicant has not held as for a subject the applicant does not know.

### Four wordings of fit

55 listings, the 39 and the 16 answered, were judged under four wordings: c, as in the full run; d, which reads a listing as the work its publisher needs done; g, which asks whether it makes sense for the applicant to apply; and f, which asks for two figures, `subject` and `role`, and takes fit as the square root of their product. The prompts are `prompts/c-fit-one-figure.md`, `d-fit-the-work.md`, `g-make-sense-to-apply.md` and `f-fit-two-figures.md`.

| Wording | Model | Yes above no, the 16 answers (36 pairs) | Covers above no, the 39 | The proof listing |
|---|---|---|---|---|
| c, the full run's figures in the registry | Sonnet | 90% | | 4 |
| c, run again | Sonnet | 75% | 100% | 8 |
| d | Sonnet | 78% | 100% | 8 |
| g, two runs | Sonnet | 67%, 78% | 97%, 100% | 4, 2 |
| g | Opus | 92% | 100% | 3 |
| f, two runs | Sonnet | 94%, 94% | 92%, 90% | 4, 5 |

f gave 94% on the applicant's answers in both runs, the highest of the wordings on Sonnet. It put fewer "covers" listings above "no" ones than c and d did, 92% and 90% against 100%. It went into the pipeline at `3a97a2f5`. Every listing at 3 stars or more, 5,071, was judged again on the two figures in 133 batches on Sonnet, and the campaign took them at its commit `c42b2dd193`. This redo drew the listings whose stars meet the shortlist's floor of 3, where the first had reached down to 2.75; the sources give no reason for the difference. The one-figure fits of the 2,595 listings it did not reach were then emptied, so no listing kept a fit of the old form.

The new figures changed the order and not the count, which stayed at 2,878. That is 10 fewer than the 2,888 the pay floor on copies left: between the two counts, 14 repeated rows were taken out, some listings closed, and pay was judged again where a salary had changed (the campaign's `502335f352` to `746cc69f8b`), and the sources do not split the 10 among these. The session then set a floor of 30 on fit in the campaign's configuration (`a759c39e53`), after reading a sample at each level, which left 1,537 listings. The owner had declined to set the minimum fit.

| Fit | Listings | What the sample showed |
|---|---|---|
| Under 20 | 959 | work the applicant has never done |
| 20 to 30 | 344 | mostly the same |
| 30 to 40 | 385 | mixed; kept |
| 40 or more | 1,190 | kept |

The table counts the 2,878 by fit rounded to a whole number, so 1,575 stand at 30 or more. 40 of those had a fit just under 30, printed as 30, and fell below the floor, and 2 listings came onto the list between the two counts, for a reason the sources do not give; that leaves 1,537.

Over the 20 answers, a yes ranked above a no in 86% of pairs in the new order, against 76% in the order under one figure. All 10 answered listings with a fit of 40 or more were yes.

### Pay computed from its amount

The scorer had judged pay against a fixed table, which a program can look up. Over the campaign's 17,233 live scored listings, the ordinary middle of a stated range matched the pay the scorers had recorded on 98.0%, and the geometric middle on 89.1%, so the ordinary middle was kept. 431 listings' stars changed; 66 rose to 3 stars and 20 fell below. The shortlist went from 1,537 to 1,529, and 98 of its first 100 stayed there, none moving more than 2 places. 46 amounts the program could not read were rewritten in the campaign, and `registry-check.py` lists such amounts. The campaign took the change at its commit `8ca8aa82f0`. `pay-by-program/effect.py` and `pay-by-program/wide.py` measured it.

### Trying a wording before it is used on every listing

Six wordings were tried in the day, each written by hand: a, b, c, d, f and g. c went into the pipeline at `b31dbce5` and f at `3a97a2f5`, and the other four went in nowhere. No wording e appears in the sources, which do not say why the letters skip it. A second run of d was prepared and returned no result. `try-fit-prompt.py` (`2666327d`) does what those trials did: it writes the same listings under each wording, each in an order of its own, and sets the results beside the applicant's answers. Its `compare` reproduced the 75%, 78% and 94% of c, d and f above. `pay-by-program/same.py` found that its batches match an ordinary fit batch in all but the order. The script is kept in this folder, beside the trials it came from.

### What the methodology claims

A reader who had not followed the day read the day's changes through. It found that the methodology said two runs of the fit judge give nearly the same order, which the day's scores did not bear out: one listing scored 46 in a trial and 35 in the full run, and one listing entered twice was judged 62 and 66. `3c30d7a5` removes the claim and names the applicant profile where the text said record.

## The outcome

The round closed on 23 December 2026. The state it closed at is the pipeline at aesop `3c30d7a5`:

- the scorer reads every file of the applicant profile and judges the things weighed, except those an amount decides;
- the fit judge, a separate agent of type `sifts-judge`, judges `subject` and `role` from the listing's description and the applicant profile, without the stars, for listings whose stars meet the shortlist's conditions that rest on stars alone;
- a listing's fit is the square root of `subject` multiplied by `role`;
- the shortlist ranks by stars multiplied by fit, and a campaign may set a floor on either.

## Limits

- **Can and cannot are a judge's verdicts.** The audit's question was close to fit's, so the 100% shows agreement with the audit and does not show that the figures are right.
- **No outcome stands behind any figure.** No publisher's answer has been compared with chance or fit. The one answer in the sample that was not a refusal was an automatic acknowledgement.
- **The applicant's answers are few.** 20 answers with 3 no give 48 pairs, and the trial's 16 give 36. The same wording c gave 90% in the full run and 75% when run again on those 16, so one run moves by as much as most wordings differ. Only f gave the same figure in both runs.
- **A single fit wobbles.** c's two runs on the 39 listings agreed on their order at 0.97, but one listing's figure moved by 11 points between a trial and the full run, and the methodology no longer says that two runs agree.
- **The stars' own wobble was not measured.** The comparison of old and new stars mixes the change with the difference between two runs.
- **Other changes ran the same day.** The pay floor on copies and the condition checks removed listings from the shortlist between the round's steps, so a shortlist count after the morning reflects them as well as the round.
- **The judges' agent.** Until `fa8c61d6`, every judge of the trials and of the redo was a reader agent borrowed from another skill. Its own instructions describe another kind of answer file, and a few judges remarked on it. They wrote the right file, and no figure compares the two agents.
- **A permit to work or a place leaks into fit.** Fit is meant to leave both to the conditions and the stars, but some reasons lower a listing for one of them, unevenly between runs.

## What the round leaves

- **Fit is not a chance.** It says nothing of how many others submit, and the shortlist ranks on it as it is.
- **Where the shortlist ends.** The campaign's floor of 30 on fit rests on the reading of samples. The owner asked for more rounds of questions on listings near the boundary, put to the applicant as a check on common sense.
- **Wide ranges of pay.** A stated range counts by its middle, so a publisher that states the same very wide range on every listing lifts them all. 69 listings with such ranges rose, most of them from two publishers, and 2 of them are on the shortlist.
- **What the campaign's configuration still says of chance.** Its choice on degrees and age named `chance_base`, and the fit judge is not shown it.
- **The invariants.** At the round's close, SIFTS's `INVARIANTS.md` still named chance among the figures computed when someone looks; version 0.1.1 names fit there.
- **Reading is most of a fit batch's cost.** About 85% of a fit batch's cost is reading the listings and the applicant profile, and much of a listing is the publisher's description of itself, benefits and legal text. Cutting that before the judge reads has not been tried.

## Cost

The figures are estimates at API list prices, from batches measured in the day. A trial on 39 listings took about 90 seconds and 50 to 70 cents. A fit batch of 40 listings cost about 46 cents under one figure and 41 under two, and the run on two figures about 55 dollars. A stars batch of 40 cost about 1.60 dollars and took 5 to 8 minutes, and the redo of the stars was put at about 700 dollars before it ran. What the round cost in all was not recorded.

## What it ran under

| Step | Pipeline (aesop) | Campaign's repository |
|---|---|---|
| Baseline | `d6518693`, the last SIFTS commit before the round's first change; the registry's figures were written under it and earlier versions | configuration at `ac5f1a073` |
| The night's scorer fixes | `e69b2311`, `362962da` | the re-scoring of 1,916 listings at 3 stars or more, `876f026241` |
| Two turns, the order by stars multiplied by fit, every listing judged again | `b31dbce5`, `660ddc37`, `f295631c`, merged at `a0af0171` | `cc5312f7ce` |
| Fit as two figures | `3a97a2f5` | `c42b2dd193`; the floor of 30 on fit, `a759c39e53` |
| Pay computed from its amount | `250a183c` | `8ca8aa82f0` |
| The trial script and the judges' agent type | `2666327d`, `fa8c61d6` | |
| The close | `3c30d7a5` | |

The work was done in Claude Code session `d3523edd-8267-4a22-bcd4-4626dfcb36c4`, and the night's scorer fixes in session `c86fa003-6a85-452c-8fa6-27f77b0ccdd7`.

### Kept here

- `prompts/`: each wording tried and each judge's prompt of the tests, as the agents were given them, with `{RECORD}` standing for the applicant profile's paths, `{LISTINGS}` for the listings, `{PAIRS}` for the pairs and `{RESULT}` for the result's path.
- `chancetest-compare.py`: the comparison that gave the table of one figure or three.
- `pay-by-program/`: the measurements of pay computed from its amount (`effect.py`, `wide.py`) and of the trial script's batches (`same.py`), as they ran, with the paths of the machine that ran them.
- `try-fit-prompt.py`: the trial script, run against a campaign's folder.

### Kept outside, on the machine that ran it

These name the applicant, publishers or listings.

| Material | Folder |
|---|---|
| The trials' inputs and results, the audit, the pair test, the listings near the boundaries, the applicant's answers, and the scripts that drew the samples and compared the stars | the campaign's `data/`, which version control ignores and a run may empty; copied to `/var/local/aesop/sifts-round-1/campaign-data/` |
| The session's dialogue, and the scorer's prompt before the round, after the two turns and at the close | `/var/local/aesop/sifts-round-1/` |
| The build and test of the two turns, on copies of the campaign | `/var/local/aesop/sifts-two-turns-2026-12-23/` |
| The redo of every listing, its lists and logs; `formula/` holds the orders tried and the reading of listings near the boundaries | `/var/local/aesop/sifts-redo-2026-12-23/` |
| The test of the two figures on a copy of the campaign | `/var/local/aesop/sifts-two-figures-2026-12-23/` |
| The test of pay computed from its amount | `/var/local/aesop/sifts-pay-by-program-2026-12-23/` |
| The pay floor on copies, outside the round | `/var/local/aesop/copy-rules-2026-12-23/` |
