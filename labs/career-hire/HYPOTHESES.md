# What the HIRE series could test next

This file lists changes the HIRE series could test next and what is known of each. A round takes up a row. A row leaves the list when a round settles it.

## How large a test has to be

A CV is ranked among nine other candidates' CVs, a pile, and a post has four piles. The judges read either as the person the post reports to, the manager's seat, or as the recruiter who reads applications first, the screener's seat. Round 3's figures below are in the results files under `round-3/` of the outside folder, `/var/local/aesop/career-hire`.

Before sealed judges in the manager's seat, the difference between two versions of a CV has a standard deviation across posts of about 0.35 to 0.5 of a rank; before the screener's seat shown the first 17 non-blank lines of each CV, about 0.7.

| Seat, standard deviation | Gain shown, 8 posts | Gain shown, 16 posts | Loss ruled out, 8 posts | Loss ruled out, 16 posts |
|---|---|---|---|---|
| Manager's, 0.35 | 0.25 | 0.18 | 0.31 | 0.22 |
| Manager's, 0.5 | 0.35 | 0.25 | 0.44 | 0.31 |
| Screener's, 0.7 | 0.49 | 0.35 | 0.62 | 0.43 |

A gain shown stands two standard errors clear of zero, as a true gain of that size does half the time. A loss ruled out is one that the mean plus 1.645 standard errors stays under, four times in five, when the true difference is zero. The largest loss a change may cost is the owner's decision; the series has held changes to 0.26 and to 0.4. The same 16 CVs ranked 0.14 better on a second night (standard error 0.06), so an arm and its control are ranked the same night.

Dollars are at API prices. A CV under the method as it stands costs 7.89 on one post (J11542, run with `bin/examine.py step`): the writer 3.77, the agent that runs HIRE 2.36, judges and readers 1.76 (round 4's step 7 record). A sealed judge reading ten whole CVs, as the manager's seat does, costs 15 to 20 cents; one shown their tops, 8. An arm of 16 CVs costs about 180 dollars to write and 29 to rank, 42 in both seats, and so does its same-day control under the method as it stands, shared by arms run that day.

## The changes

E, Employer's eye, is the method's fourth phase, where the first full draft is read, judged and rewritten twice. Each table is ordered by, in turn: a change whose result needs another's comes after it; how much a result alters later tests; expected gain in rank for its cost; cost.

### What the writer does

| Change | Evidence | Cost | Waits on | Its result changes |
|---|---|---|---|---|
| Beside the Genre Definition, the writer divides the CV before writing sentences: each outline gives the CV's parts, what the readers take from each and each part's share (round 4's version, at the tag `hire-lab-variants`, made again on the pipeline's present text). | Round 4, read and not ranked: against a second CV under the unchanged method on two posts, the version's median bullet was 8.5 and 13 words shorter; first person and bullets of several sentences did not move. Under the whole pipeline with the Genre Definition, the median bullet on the same four posts is 20 to 32 words, inside the comparison CVs' 10.5 to 28 on three posts of four (`round-4/5-genre-definition/`). | Four posts, the Definition with and without the rule, a second CV each for spread: sixteen CVs. | Nothing. | Whether the one post still out of range comes in, and whether shares add anything the Definition does not. |
| A skills list names only what a bullet on the CV shows, at the level of the post. | Round 4's two skills lists under the first version named five tools no bullet showed; under the revised rule one list of four named one such item. The Genre Definition says when CVs carry the section, not what it may hold. | Rides on the row above. | Nothing. | Whether a skills list undercuts the post. |
| What the candidate has learned about the field stays on the CV as a bullet of its own under the post it came from, opening on what was done or seen. | Round 4: findings moved from the summary as they stood became opinion at the head of long bullets; under the revised rule the main findings stayed and about six of ten such bullets opened on what was done. A second writer under the unchanged method also dropped lesser findings, so a loss on one pair is noise. | Rides on the first row. | Nothing. | Whether the candidate's findings survive the genre's short bullet. |
| How much of the CV each post held gets, and which the summary speaks of first, set by what the advertisement asks of each post. | Over 173 of the candidate's CVs the present post is the largest in the experience section on 170 and spoken of first on 69%. A rule saying the newest post need not be the longest raised its share on four AI posts, each writer giving its reason; the candidate's own view of the choice is not recorded. | Four posts, one not about AI. | The candidate's word on whether the present post's share is wrong. | Which post carries the case. |
| In E, the writer starts no sentence reader and no common-sense reader: the first full draft goes straight to the judges for their comments. | The final CV ranks where the first full draft ranked: +0.01 over 16 posts, standard error 0.09. The judges do not hear what the sentence readers repair, so rank alone does not say the readers do nothing. | One arm; saves about 2 dollars a CV. | A person's reading of pairs of CVs, first draft against final CV. | What every later writer runs in E. |
| Each application is written twice, and the method keeps one CV. | In round 1 a set's pair winner ranked 0.62 better than its set of four, and the better of two CVs 0.16 better over 22 posts, standard error 0.08. | One arm; 16 posts show 0.19. | The owner's decision whether the method's own judges choose, or judges ranking among other people's CVs. The Sonnet writer's result. | Whether an application takes two writers. |
| Three arms on the top of the CV: the brief names what the reader wants first and the first lines give it (texts at `round-1/variants/v9-leads.md` and `v10-leads-stays-out.md` at the tag `hire-lab-variants`); a limit on what stands above the first heading; a line under the name naming the kind of post. | In the screener's seat a judge's rewrite of a CV, mostly of its opening, ranks 0.63 better than the final CV; in the manager's, 0.10. | One arm each, both seats. | A person's ranking of the piles. | How much of the CV the screener's seat should show. |
| The writer reads each thing the advertisement asks for as evidence of what the employer wants, where it now owes each a fact. Where the candidate has the thing, the CV says so in the employer's words. Where the candidate lacks the literal thing and has what the ask was written to find, the CV shows that at the strength the candidate can defend and is silent on the literal figure. Where the candidate has nothing for it, the CV says nothing, and never states a shortfall. A fact is on the CV because it helps this employer choose the candidate: the writer weighs whether it helps, hurts or is neutral, and meeting an ask is one way of helping. The change replaces three sentences of `confinement/writer/prompt.md` ("name the question of this reader that it answers", "most facts have one", "Each thing the advertisement asks for is met by a fact with its result") and the question column of `selection.md`. | Not ranked. The brief already establishes what the employer needs done and what its readers lack; the section on writing the CV then asks for a fact for each ask. The owner's example: an advertisement asking for 10+ years with Claude Code, which no applicant has. Round 1's selling frame changed the writer's posture and left this rule alone; it ranked 0.06 better over 22 posts, standard error 0.12. | One arm, both seats. | Nothing. | What decides whether a fact is on the CV, and what `selection.md` records. |
| One small call scores each entry of the candidate file for the post; the writer writes from the upper two thirds of the entries it would keep, or the upper third in a second arm, recording each entry's id, score and use in `selection.md`. | A writer keeps or recasts 38 of 96 entries at the median. Two Sonnet runs of the scores agree at a rank correlation of 0.83 to 0.93. | Two arms, both seats; about 22 posts to show 0.3 in the screener's seat. | A person's ranking of the piles. | Which entries every CV is written from. |
| In E, a script counts sentence length, past-tense openings and passives for the writer to rewrite from. A second arm rewords the example under "State what is the case" that sets "I catalogued N failures" aside as homework. | The method's CVs open 15% of lines on a past-tense verb; other people's CVs 32%, Opus with no method 26%, Sonnet 39%. | Two arms, both seats. | The Sonnet writer's result. A person's reading of pairs. | The method's rules on how a line is built. |
| In E, the writer leaves sentences shared with other applications as they are, or compares only documents going to one recruiter. | Writers ran the comparison up to 21 times. | One arm. | The repair to `examine.py compare` below. | Writers' turns on every CV. |
| A script lists sentences whose subject may be someone other than the candidate, in place of the writer rereading for it. | The method's check passes a CV wholly in the third person; a copy with three third-person sentences lost 8 to 0 in round 1's pairs. | A script; one arm. | No other result. | Whether a clause of the method becomes a tool. |
| In E, every reader and the claims check read the first full draft once and are answered in one rewrite; the judges read the last version. | Not measured. | One arm. | The first row: read only if writers that start no reader lose rank. | How many versions E writes. |

### The judges the writer starts in E

| Change | Evidence | Cost | Waits on | Its result changes |
|---|---|---|---|---|
| The writer revises from one judge's comments in place of four. | Round 3, over 16 posts: on 7 December a revision from four judges' comments ranked 0.28 better than the final CV ranked the same night (standard error 0.09); on 6 December a revision from one judge's comments had ranked 0.45 better (0.10). Set side by side, the four-judge CVs are 0.04 behind the one-judge CVs, standard error 0.08: not told apart. | 16 revisions at about 2 dollars; 65 with ranking. | No other result. | Three judges fewer a CV. |
| E's judges read the CV among nine other people's CVs before they comment on it. | Round 3, 6 December: revisions from the comments of a judge that had read nine other CVs ranked 0.07 better than revisions from a judge that had not, standard error 0.10: not told apart. Round 4, 19 December (`round-4/6-judges-and-readers/2026-12-19-where-the-judges-are-deaf.md`, test 4): with the nine CVs of a pile below the CV, E's judges named a fault of form no more often than with the CV alone. | Other people's CVs in every consumer's folder. | The owner's decision whether a consumer's folder holds other people's CVs. | Whether a consumer's folder needs other people's CVs. |

### How the lab judges CVs

| Change | Evidence | Cost | Waits on | Its result changes |
|---|---|---|---|---|
| Sealed judges rank sixteen CVs of which twelve are spoiled in the genre's form (the opening doubled with repeats, bullets merged into paragraphs, a list of tool-level skills added), in the manager's seat and the screener's top seat; what counts is fixed in `round-4/6-judges-and-readers/test-3-three-spoils-of-form-ranked/LINES.md` in the outside folder, and `READY.md` beside it gives the command. | On the four unspoiled CVs the opening takes 8 or 9 of the 17 lines the screener's top seat sees, and 15 when doubled, so that seat never reaches the first post held. Round 1's judges did not move for a generic summary over an unchanged body. | 320 judges, about 40 dollars. | The owner, who takes the judging up with the session. | Which seat may decide a question of proportion, and whether the screener's seat needs an amount of the CV between the top and the whole (`round-4/6-judges-and-readers/test-3-three-spoils-of-form-ranked/LINES.md` describes one). |
| A person who screens applications ranks the three piles at `/var/local/aesop/career-hire/round-3/t3/person/` | The screener's seat is steady (two askings differ by 0.13) and follows the post (a CV on another post's piles falls 2.55). | Thirty CVs read. | The owner's decision who that person is. | Whether the screener's seat stands for a person. |
| A person says which CV of a pair they would call: first draft or final CV, final CV or a revision from judges' comments, and the CVs on how a line is built. | Every judge so far is a model. Judges shown a first draft and a final CV as a pair chose the final CV 15 times in 16, where the two rank level. | Some pairs from each test. | The owner's decision who that person is. | Whether the judges' verdicts hold for a person. |

### Who runs a step

| Change | Evidence | Cost | Waits on | Its result changes |
|---|---|---|---|---|
| The writer runs on Sonnet 5.5 at medium effort in place of Opus 5.5; a third arm runs GPT through codex. | Sonnet costs half of Opus a token: about 7 dollars a CV if its writer made the same calls. | One arm, 110 dollars to write. | For GPT, the owner's decision whether another company's model may be given the candidate file. | Every later arm's writing cost, by about a third. |
| The writer runs at another reasoning effort, with thinking off, or with the office's instructions loaded. | Round 2's writers, without the office's instructions, built lines as round 1's did with them; rank was not separated. | One arm each. | No other result. | The cost and rank of every CV. |
| The prose-stethoscope skill's sentence readers run on Sonnet or with thinking off. | They cost 1.35 dollars of a CV at the median; two Opus readings agreed at 0.45 to 0.88. | About 430 calls, 30 dollars; no CV. | No other result. | Under a dollar a CV. |

## Not known

- What the common-sense reader's findings change on the document.
- What the construction module's flags change, and whether the sentences it removes read to a person as machine-written.
- Why writers with the construction module cost more: 8.44 dollars at the median against 7.10.
- How far two CVs for one post differ under one text.
- What the judges' comments gain when the writer of a whole run makes the third version from them. The gain was measured on revisions of final CVs, made by a writer that held the candidate file and the first writer's records.
- Whether codex can carry the method's checks, which call Claude Code skills.
- Which of E's checks led to which change on the document.
- Whether E's sources check corrects claims that were not wrong. A check asked to find a step past the source tends to come back with something: it reads a sentence more strongly than its writer meant and faults that reading (the office failure corpus, `behavioural-failures/bones-in-the-egg/`). Corrections of that kind work against the document. This needs no new CVs. Each correction, read against its source in context, shows whether it was real, so the checks' records answer it where they are kept. The method has every check and what came of it written in the application's `examine.md`. The sources check is mentioned there in 18 of round 4's 22 rooms and in 105 of the candidate's 183 application folders; whether each correction is written with its wording before and after is to be seen.
- What any of this costs as a share of the weekly allowance.
- How far two CVs under the version that divides the CV differ; round 4 has a second CV only under the unchanged method, and only for a leadership and a research post.
- Whether an item-by-item reading of a pair, by a reader not told which CV is which, agrees with a person's pick.
- Whether words run together at a line-end hyphen in the text taken from a PDF ("managedfund", "opensourced"), which is what sealed judges read, move a rank. Round 4's readers met it on six CVs (`round-4/2-share-rule/test-2-version-beside-unchanged-method/pairs/`, the readers' replies).
- What round 4's eighteen CVs and its readers cost.

## Repairs owed to `career-hire/`

- The case `judges-whose-verdict-followed-the-model-or-the-order`, and any other whose re-run has judges choose between two versions of a CV, re-runs a step the method no longer has. Mended when each re-runs a step the method has, and passes.
- The cases `a-private-matter-put-in-the-document-without-asking`, `a-true-detail-kept-because-it-was-known` and `an-open-question-written-as-settled` quote wording the method has moved past, which a writer takes as the rule. Mended when each, brought to the method as it stands, passes when re-run.
- `bin/examine.py advert` gives readers an advertisement copy with no title line where the posting's own text has none. One of round 4's writers met it on a research post. Mended when the copy for such a posting opens on the post's title.
