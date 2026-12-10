# how-many-scores

How many scores the prose-stethoscope skill should have, derived from what its readers tell apart and from what its author's recorded objections need, with today's list of scores used only as the test.

For whoever continues this work: the `private/` folder beside this page holds `state.md`, `runner-notes.md` and `peer-position.md`, the supervising session's notes.

## Problem

A reader of the skill scores each sentence of a draft 0 to 9 on named scores, and 4 or more is a flag. There are 23 scores today: `flow.md` asks nine (forgotten-beat, unanchored-reference, missing-link, out-of-order, repetition, contradiction, purpose-unclear, register-shift, long-dependency), `faults.md` five (total, defensive, glib, explained-to, lowered-standing), and nine modules one each: height, level, frame, learning-path, work, must-not-conclude and infantilization in the skill, and restate and grain in the private job-application method that calls it, whose files this repository does not hold.

The scores were added one at a time, each when the author, who owns the skill and wrote most of the texts it was tested on, objected to something. A set built that way is as long as the list of objections it came from. Merging pairs of scores that look alike shortens the list, but the number still comes from the list. Two things lie under it, and both are on record:

- what the readers' scores tell apart. Two scores that rise and fall together over thousands of sentences are one hearing written down twice;
- what the author's recorded objections need. A score earns its place by hearing something he objected to that no other score hears, without scoring what he kept on purpose.

This page derives the number from those two and checks the 23 against it.

The request for this lab also carried a design under test, which puts the scores into eight modules (listed in the last section of results), and three rules of the author's for what a module is, which that section applies:

- a score that only some kinds of text load (CVs, essays, briefs) does not share a module with scores that other kinds load;
- one score should not swamp its module's count, since a report cites a module by name where one module is broken most;
- two scores that grade the same are one score.

Neither the design nor the rules is recorded elsewhere in this repository.

## The reshape the tests support

Issue 278 proposes that the skill ask five modules, each one question, in place of its nine module files. Objections, kept lines and their summed shares of runs are defined under "Second rule for tests 3, 5 and 6". A run-line is one objection in one run, scored when the run gives 4 or more at one of its sentences.

| Module | Scores | Tests | What decided it | Built from |
|---|---|---|---|---|
| flow | its nine, with out-of-order widened, and restate asked as a second question | 5, 7, 21, 24, 25 | Seven scores, two dropped or folded in, hear the objections within flow's own split; but forgotten-beat then scores the deferral 004:14, a kept line, in 4 of 11 runs, where flow as shipped scores it in 0 of 10. Out-of-order as widened flags an ask placed before its story in 12 of 12 runs, against 3 of 9. Restate scores a sentence its author could not make out 2 as a clause of long-dependency and 4 or 5 asked after the nine | `skills/prose-stethoscope/questions/stumbles.md` and `questions/restate.md` |
| faults | total, defensive, glib, explained-to, shouted | 5, 8 | No score fails (test 8). Height alone meets lowered-standing's one objection, 015:10, in 4 of 4 runs. Shouted flags the four loud lines of brief 030 in 4 of 4 runs and nothing on the other 18 texts | `candidates/faults-swap/faults.md` |
| footing | height | 11, 15, 17, 20 | Every pasting lowered height: beside lowered-standing its flags a run on the essays fall from 4.00 to 2.00 (test 20). Test 11 carried its question as must-not-conclude's fact without loss, but no essay loads impression. No whole wording was tried | `skills/prose-stethoscope/height.md` |
| impression | level, unwanted (must-not-conclude renamed), with frame a clause of unwanted | 3, 6, 9, 10, 13, 14, 16, 18, 22 | Pasted beside must-not-conclude, level scores its objections in 57% of run-lines; written as a whole, test 22's third wording holds it at 71%, as level pasted beside frame does, and costs must-not-conclude nothing | `candidates/whole-3/impression.md` |
| selection | learning-path, work | 12, 13, 16, 19, 23 | Written as a whole, work's flags are scored as work alone scores them | `candidates/whole-selection/selection.md` |

Asked a turn each of one sealed reader, three runs on each of CVs 101, 102 and 104, the five modules score the CVs' 10 objections in 9.67 summed shares of runs and their 9 kept lines in 4.33, against 9.33 and 4.75 for the shipped eight turns, at $0.26 a run against $0.29 ("A module as a question, asked in turns").

What it costs, as measured:

- **Level.** The third wording scores level's 7 objections on CVs 101 and 102 in 40 of 56 run-lines, 71%, where level alone scores 47 of 55, 85%. Level alone gives 82% and 89% in its two sets of runs, so 71% is a loss and not noise. It stands on the CVs the wording was tuned on; CV 104, held out, carries no objection for level. A turn each, level meets 101:16,17 and 101:18,19 in 2 of 3 runs, against 3 of 3 shipped.
- **Level sits lower.** Its mean score at those objections is 4.54 against 4.82 alone; pasted beside frame, must-not-conclude or work it is 4.25, 3.93 and 3.25. Read at a cut-off of 3, the third wording scores 54 of the 56 run-lines and the three CVs' kept lines in 9 of 68, where level alone at 4 scores 8 of 68, and it raises 29.8 flags a run against 16.4.
- **Unwanted.** Must-not-conclude's 4 objections are scored in 24 of 32 run-lines, as alone (12 of 16). Unwanted flags 2 to 4 sentences a CV that must-not-conclude alone does not; of the 20 sentences that must-not-conclude or frame alone flag in most runs, unwanted leaves 5. Frame has no recorded objection.
- **Selection.** Work's five recorded flags are scored as alone: 101:40 and 101:51,52 in 8 of 8 runs, 101:25 in 1 of 8. Of learning-path's seven, all of strength `reading`, alone it scores 104:21–23 in 8 of 8 runs and 102:24,25 in 5 of 8; the whole question scores them in 8 of 8 and 3 of 8.
- **Faults.** Defensive's flags a run fall from 8.00 to 5.75, which the rule calls undecided; its objections stay within the spread.

### The files to build from

The three new wordings are `candidates/whole-3/impression.md`, `candidates/whole-selection/selection.md` and `candidates/faults-swap/faults.md`. Each, filled by `fill()` in `scripts/candidates.py`, gives byte for byte the prompt stored with every sealed run of it, and `cv-whole` in `scripts/turns.py` names the same three files. None has changed since the commit that added it before its calls: d5bc7aad, d21432a2 and 64edff51. `whole-3` keeps the column name `must-not-conclude` for the score its criterion calls Unwanted, so the record's objections count. Flow and footing are `flow.md` and `height.md` as the skill held them at 8ff02596, which give every control prompt on record and which the scripts read from git.

Every other folder under `candidates/` is superseded and is not to be built from. Three carry a module's name and hold something else: `impression/` is test 6's pasted pair, `selection/` is test 19's work with must-not-conclude, and `footing/` is test 15's three scores. The rest are `whole-1` and `whole-2` (test 22), `selection-lp` (12), `faults-three` (5), `flow-three`, `flow-five`, `flow-seven` and `flow-merged` (5, 7, 21), `must-not-conclude-frame` (3), `conclusions-level` and `conclusions-all` (9, 10), `author` (13), `standing` (14), `chosen` (16), `stance` (18) and `stance-plain` (20).

### Reprinting the figures

With the two private roots named as under Running:

```
python3 -I scripts/candidates.py judge --root cv=<CV root> --root essay=<essay root> --test N
python3 -I scripts/turns.py judge --root cv=<CV root> --root essay=<essay root> cv-shipped,cv-whole own101,own102,own104
```

`--test 22` prints impression's figures above, `--test 23` selection's and CV 101 a turn each, `--test 8` faults', `--test 20` footing's, and `--test 21` flow against itself with the deferral. `turns.py judge` prints the five-turn figures. Each test from 3 to 21 prints its verdict on the runs it was given on.

### Withdrawn, and not proven

Withdrawn:

- Part 4's twelve scores and the ten under "What the tests now support". The reshape keeps every score of flow and faults that part 4 drops but lowered-standing, and keeps forgotten-beat and work, which test 4 drops.
- Asking scores and not showing them, test 5's fallback.
- The recut of seven modules and 19 scores (tests 7 to 12), reached by subtraction.
- Five scores in one module because five existed (test 13).
- The claim that the eleven pasted designs of tests 6 to 20 show that each score above the sentence needs a question of its own: every one joined wordings tuned alone.
- The two principles for which scores can share a question ("Results of tests 13 to 21"). Together they predicted two of seven results.

Not proven:

- Whether a fourth wording would bring level to what it hears alone. The limit of three wordings was kept.
- Whether more than two scores can share a question written as a whole. Three and five were only pasted.
- A new question's place in the turns. `cv-whole` asks impression fourth and selection fifth; neither was tried as the opening turn.
- The skill's own reader on the new files. Every test used a sealed `claude -p` reader.
- Scores kept with no objection heard for their own reason in part 2's reading: explained-to, repetition, contradiction, long-dependency, register-shift, out-of-order and purpose-unclear. Repetition raises 6.66 of flow's 14.83 flags a CV check. Forgotten-beat scores the hiccup, 001:19,20, in 2 of 14 sealed runs of flow as shipped. Work scores its one `owner` objection, 101:25, in 1 of 8 separate runs alone or in selection, and in 3 of 3 asked a turn each.
- Shouted on the owner's own texts. Its flags here are on brief 030, made for the lab; the urgency labels he struck are in a procedure outside this repository.
- A text that loads neither footing nor impression loses what lowered-standing heard. No such case is on record.
- Breadth. The record is one author's texts, and level's objections lie on two versions of one CV.
- The names impression, shouted and unwanted, and a name for faults, await the owner's word.

## Records

Terms used throughout:

- **Run, reply.** A run is one reader call of one module on one text. Its reply is the table it writes, a row for each sentence where some score reaches 2.
- **CV check.** One CV read by the ten modules a CV gets in the calling job-application method, two runs each. Those ten are the skill's flow, faults, height, level, frame, learning-path, work and must-not-conclude, and the method's own restate and grain. They ask 22 of the 23 scores; infantilization runs on no CV.
- **Reader line.** The sentence a call is given saying who reads the text, such as a recruiter filling a named post.
- **Fact.** The sentence a module such as level or must-not-conclude needs from whoever runs it, about the author or the reader (SKILL.md, "Modules for what lives above the sentence").
- **Flag and quiet.** A flag is a score of 4 or more. In a text's expectations, a flag is a place a score should flag and a quiet is a line the author kept on purpose, where none should. A quiet is broken when a score flags it. A place is written text:sentence, as 101:25 for sentence 25 of CV 101, sentences numbered through the whole text.
- **Strength.** Each expected flag carries the strength of its source. The private roots give it in brackets at the head of the label: `owner`, he objected in words; `accepted`, someone working with him objected and he accepted it; `audit`, an AI cut the line and he did not restore it; `reading`, a supervising session's reading alone (the session that wrote the reader-stumble-scores lab's held-out expectations, not the one that wrote this page). The public lab's labels carry no bracket, so its lines are sorted here into three more: `author`, the line gives his own words, ruling or hand edit, or stands on a text whose role says he rejected what it marks, so it weighs as `owner` does and differs only in where it is recorded; `constructed`, the line stands on a text made for the lab knowing the expectation, such as 030, whose labels cite his rules for procedures; `unmarked`, texts 007 and 010, neither of which has a run in the shipped wording. `owner`, `author` and `accepted` count as strong.
- **Cell.** That lab's record of every run of one wording of a module on one text, in batches, one batch per sitting.
- **Three readers.** The cells' calls received the start-up text that a plugin on the workstation adds to every session; this page calls them primed. The single-pass lab also made separate calls in sealed rooms, a fresh home and configuration that receive none of it, and with the skill's own reader, the subagent the skill launches today.

The records:

- **The corpus**, `../corpus/2026-11-29-pages.tar.zst`, 16,517 reader calls. `../2026-11-single-pass-versus-multipass/scripts/overlap.py` counts 657 CV checks in it; 14 of them hold a call that failed (8) or were read by Sonnet (6), and are left out here. That leaves 643 checks and 34,175 sentences. They hold 10,905 distinct sentence texts, since most checks are versions of one author's CVs. One reader line accounts for 224 of the checks. Every call of the skill's eight CV modules in the 643 uses the module's shipped wording, checked against the module files by `common.py`. Restate and grain were checked by hand against the method's files: every call of each uses one wording.
- **Texts with expectations**: 36 texts carrying 97 expected flags and 79 quiets. They are the reader-stumble-scores lab's texts 001 to 010 and 013 to 031 (011 and 012 carry none), and four CV versions (101 to 104) and three versions of a whole chapter in two private roots read through `--root`. The chapter is one of the author's essay chapters, written `essay:021` to `essay:023` here; the public texts 021 to 023 are other texts that share the numbers. The essay root also holds 013 to 016, whose bodies match the public ones, so each is read as one text carrying both roots' lists.
- **Runs on those texts**: the primed cells in each module's shipped wording, counting a batch only when its prompt is the one the files now assemble (the rule of the lab's `tally.py`), and the single-pass lab's sealed and skill-reader runs from its `private/`. Calls that shared one reader between modules are left out. `expectations.py --near` also counts earlier formats that ask the same criterion. `--primed-only` keeps the cells alone; `--only clean` or `--only agent` keeps the sealed or the skill-reader runs alone.

The CVs, the chapters and the author's words are private. Results on them are counts, score names and sentence numbers. Anything holding their text, the readers' reasons among it, sits in `private/`, which git ignores.

## Method

### What the readers tell apart

Each sentence of a check is a row. Each of the 22 scores a CV check runs gives two columns, one per run. A sentence a reply leaves out scores 0, and a score below 2 counts as 0 for every score, since a one-score module's reply cannot tell 0 from 1.

Two scores are compared only across replies. Score a in one run is set beside score b in the other run of b's module, and the two directions are averaged. For scores of two modules that means any two calls; for two scores of one module, that module's two calls. A score set beside its own second run gives its reliability. Dividing a pair's correlation by the root of the two reliabilities gives r*, the correlation of what the readers hear in the two scores once run-to-run noise is taken out (Spearman's correction).

The correction needs one assumption: the noise of a fresh reader is independent between calls. Then the covariance across replies is the covariance of the expected scores, and a score's covariance with its own second run is their variance. Two checks support it:

- On the same pairs it reproduces, to two decimals, a flag index computed on this corpus before this lab: the Jaccard overlap of two scores' flags across runs over the root of each score's overlap with its own second run. That index is not on disk elsewhere; `dimensions.py` prints it.
- The agreement one reply adds by scoring two columns at once is small: a mean r of 0.104 inside one flow reply against 0.088 across replies, and 0.125 against 0.113 in faults. The largest gain is unanchored-reference with out-of-order, 0.27 against 0.19.

Counting dimensions:

Two matrices result: the cross-reply matrix, the 22 scores' correlations across replies with each reliability on its diagonal, and R*, the same matrix corrected, with 1 on its diagonal.

1. The eigenvalues of R* against a parallel analysis. Its null shuffles sentences score by score, keeping each score's two runs together, so every reliability stays and every link between scores breaks; 200 shuffles.
2. A principal-axis factoring of the cross-reply matrix, with the reliabilities as communalities, rotated by varimax. Loadings are divided by the root of the reliability, so they are on the scale of what the readers hear.
3. An average-linkage tree on r*.
4. Each score's unshared share, 1 minus its squared multiple correlation with the other 21 in R*.

Intervals come from 400 bootstrap draws of checks.

Parallel analysis by itself does not answer the question. It counts directions that several scores share, and a score that shares nothing is a direction of its own that it never counts. Two scores that grade the same would show as an r* near 1 and an eigenvalue of R* near 0. So the count is reported three ways: the shared directions, the participation ratio of R* ((sum of eigenvalues)² / sum of their squares, which is k for k equal and unrelated hearings), and the largest r*.

Variants: each check centred; each sort of sentence within a check centred, where the sort is the sentences in its paragraph (1, 2, or 3 and more) by its length (under 12 words, under 25, longer), which separates a CV's list lines from its prose; flags only; and parts of the corpus. On essays and briefs the same correction runs over the lab's texts with every pair of runs from different replies, and the intervals come from resampling sentences.

### What the record needs

For each expected flag and quiet, every score that ran on that text is judged by the rule of `tally.py`. A flag is met by a score when more than half of that score's runs score 4 or more at one of the flag's sentences; a flag a score meets in exactly half its runs is called at half below, and is not met. A quiet is broken by the same rule, counted together with neighbouring sentences of the same quiet. A quiet over a whole text is judged only for the scores it names.

Strengths are those defined under Records. The hiccup, 001:19,20, counts as `author`: a paragraph that ends on a model's answer the next paragraph never takes up, which he caught by hand and on which the reader-stumble-scores lab was built.

Chance is the share of the text's other stretches, as many sentences long as the flag and not touching it, that the same runs meet by the same rule. It tells a long flag that a frequent score meets by accident from one the score hears. A cover is a set of scores that between them meet every flag some score meets; the smallest are found by trying every set in order of size.

Then a reading, not a measurement. At every strong flag met by a score other than the one it names, the reasons the readers gave say whether that score hears the objection or another fault at the same line. The reasons on private texts were read in `private/` and are given here as counts.

## Results

### 1. What the readers of a CV tell apart: six shared directions, about thirteen in all, and no score heard twice

Measured, over the 643 checks:

- **No pair is one score.** The largest r* is 0.65 (unanchored-reference with restate, interval 0.64 to 0.67). No pair's interval reaches 0.9. The smallest eigenvalue of R* is 0.23 (0.21 to 0.24), so no score is a combination of the others. On flags alone the largest r* is 0.57 (frame with must-not-conclude).
- **Six shared directions.** Six eigenvalues of R* exceed the null: 4.30, 2.05, 1.82, 1.43, 1.23 and 1.15, against null 95th percentiles of 1.03 to 1.06. The seventh is 0.99. The cross-reply matrix also gives six; centred within sentence sort, and on flags alone, R* gives seven.
- **About thirteen in all.** The participation ratio of R* is 12.7; it is 13.7 within sentence sort and 16.6 on flags.
- **Stable.** Over the 231 pairs, r* from each sentence's first appearance only correlates 0.979 with the whole corpus's; from the most common reader line alone 0.996, from the others 0.999, and from each half of the checks 0.979 and 0.975. The largest change in any pair is 0.19. Centring each check moves no pair by more than 0.01.

The groups. The factor loadings are on the corrected scale, and only loadings of 0.30 or more are shown:

| Direction | Scores that load on it |
|---|---|
| joins | unanchored-reference 0.71, restate 0.66, missing-link 0.64, forgotten-beat 0.51, purpose-unclear 0.51, out-of-order 0.44 |
| tone | glib 0.81, defensive 0.71, register-shift 0.62, total 0.48, forgotten-beat 0.40, learning-path 0.35, missing-link 0.35 |
| impression | frame 0.80, must-not-conclude 0.78, level 0.67 |
| footing | height 0.79, learning-path 0.59, lowered-standing 0.54 |
| length | long-dependency 0.80, grain 0.62, restate 0.50, work 0.44, unanchored-reference 0.40, total 0.30 |
| repetition | repetition 0.84, work −0.52 |
| none | contradiction, explained-to |

The strongest pairs, as r* across replies: unanchored-reference / restate 0.65, long-dependency / restate 0.51, register-shift / glib 0.50, missing-link / purpose-unclear 0.49, defensive / glib 0.48, forgotten-beat / glib 0.47, missing-link / restate 0.47, glib / learning-path 0.45, frame / must-not-conclude 0.44, height / learning-path 0.40, level / frame 0.39, level / must-not-conclude 0.33, height / lowered-standing 0.30.

Each score's unshared share runs from 0.35 for restate to 0.94 for explained-to. Restate is the score the others predict best: the other 21 account for 65% of what it hears, chiefly unanchored-reference, long-dependency and missing-link. Five scores keep 85% or more to themselves: explained-to 0.94, contradiction 0.93, repetition 0.92, total 0.89 and out-of-order 0.85.

Two of the families are partly the shape of a CV, and one is not:

- **Length.** Centred within sentence sort, long-dependency / restate falls from 0.51 to 0.37 and long-dependency / grain from 0.41 to 0.25. Much of that family is long sentences.
- **Tone.** Its pairs hold within sentence sort (register-shift / glib 0.48, defensive / glib 0.46, forgotten-beat / glib 0.46), so they are not prose against list lines. My reading: on a CV, the same line draws all of them.

**On the lab's essays and chapters the CV families come apart.** These are 19 texts and 1,389 sentences, flow on 273 of them. Measured:

| Pair | r* on essays (95% interval) | on CVs |
|---|---|---|
| defensive / glib | 0.01 (−0.05 to 0.09) | 0.48 |
| register-shift / glib | 0.08 (−0.08 to 0.30) | 0.50 |
| forgotten-beat / glib | 0.03 (−0.07 to 0.50) | 0.47 |
| height / learning-path | −0.09 (−0.12 to −0.05) | 0.40 |
| forgotten-beat / missing-link | −0.01 (−0.07 to 0.19) | 0.41 |
| missing-link / purpose-unclear | 0.29 (0.14 to 0.41) | 0.49 |
| unanchored-reference / missing-link | 0.45 (0.29 to 0.60) | 0.41 |
| height / lowered-standing | 0.41 (0.04 to 0.62) | 0.30 |
| total / glib | 0.35 (0.26 to 0.45) | 0.23 |
| missing-link / register-shift | 0.63 (0.37 to 0.79) | 0.33 |

So a grouping fitted to CV correlations does not carry to essays. My reading: the tone family is how one kind of CV line draws several scores at once, not one hearing, since in an essay the same scores fall on different lines. On briefs, two lab texts of 32 sentences, infantilization goes with defensive (0.67, interval 0.31 to 1.00) and with explained-to (0.57, 0.13 to 0.83).

### 2. What the author's record needs

Measured, with every separate run in the shipped wording:

| Strength | Flags | Met by some score | Two or more modules ran there |
|---|---|---|---|
| owner | 20 | 17 | 20 |
| accepted | 2 | 2 | 2 |
| audit | 7 | 4 | 7 |
| reading | 18 | 9 | 18 |
| author | 23 | 15 | 19 |
| constructed | 19 | 19 | 8 |
| unmarked | 8 | 0 | 0 |

Coverage limits everything below:

- Restate and grain never ran on a text with expectations.
- Frame ran only on the three texts made for it (027 to 029), and alone there.
- Infantilization ran only on 030 and 031.
- Flow ran on 001, 004, 015, 016, 101, 102 and 104.
- Faults ran on 001, 004, 013 to 017, 019, 021 to 026, 030 and 031, and on the CVs 101, 102 and 104.
- Height ran on 001, 004, 013 to 016, 018 to 020, the CVs 101 to 104, and the whole chapter.

A score that meets nothing where it never ran has not been tested.

Each score against the record:

| Score | Flags where it ran | Met | Strong among them | Expected by chance | Met where no other score that ran there meets it | Quiets broken that name it |
|---|---|---|---|---|---|---|
| forgotten-beat | 49 | 0 | 0 | 0.2 | 0 | 0 |
| unanchored-reference | 49 | 4 | 3 | 4.6 | 0 | 0 |
| missing-link | 49 | 6 | 3 | 2.8 | 1 | 0 |
| out-of-order | 49 | 0 | 0 | 0.0 | 0 | 0 |
| repetition | 49 | 3 | 1 | 4.0 | 3 | 0 |
| contradiction | 49 | 1 | 0 | 1.0 | 0 | 0 |
| purpose-unclear | 49 | 0 | 0 | 0.2 | 0 | 0 |
| register-shift | 49 | 0 | 0 | 0.0 | 0 | 0 |
| long-dependency | 49 | 1 | 1 | 1.2 | 0 | 0 |
| total | 73 | 9 | 6 | 3.8 | 2 | 0 |
| defensive | 73 | 5 | 2 | 1.6 | 1 | 0 |
| glib | 73 | 14 | 9 | 4.4 | 4 | 1 |
| explained-to | 73 | 3 | 0 | 0.8 | 0 | 0 |
| lowered-standing | 73 | 2 | 2 | 0.5 | 0 | 0 |
| height | 71 | 12 | 6 | 3.0 | 2 | 1 |
| level | 32 | 10 | 6 | 3.2 | 4 | 1 |
| frame | 3 | 3 | 0 | 0.0 | 0, ran alone | 0 |
| learning-path | 42 | 9 | 6 | 0.5 | 4 | 0 |
| work | 49 | 2 | 0 | 1.2 | 1 | 1 |
| must-not-conclude | 32 | 5 | 3 | 2.4 | 2 | 1 |
| restate | 0 | | | | | |
| grain | 0 | | | | | |
| infantilization | 8 | 8 | 0 | 2.9 | 1 | 0 |

The smallest covers, measured:

- **Every strength.** 66 flags are met by some score. The smallest cover holds 12 scores, and there is one: missing-link, repetition, total, defensive, glib, height, level, frame, learning-path, work, must-not-conclude and infantilization. Each of the 12 is the only score to meet some flag, so every cover holds them, and between them they meet the rest.
- **Strong only.** 34 strong flags are met. The one smallest cover holds 9: missing-link, repetition, total, defensive, glib, height, level, learning-path and must-not-conclude.
- **Primed cells only.** Without the sealed and skill-reader runs, repetition leaves the strong cover, which becomes 8.
- **With the earlier flow format (`--near`).** Forgotten-beat meets the hiccup and joins the cover.
- **Scores that meet no flag:** forgotten-beat, out-of-order, purpose-unclear, register-shift, and restate and grain, which never ran. Among strong flags, add contradiction, explained-to, frame, work and infantilization.
- **Scores that meet only flags another score also meets:** unanchored-reference, contradiction, long-dependency, explained-to and lowered-standing; among strong flags, unanchored-reference, long-dependency and lowered-standing.

Read for their reasons, the cover overstates what the scores hear. A score hears a flag for its own reason when the reasons its readers give there name the fault the author objected to. 19 times a strong flag is met by a score other than the one it names (this count is the reading):

- in 7, the score hears the same objection in its own terms, and all 7 lie among height, lowered-standing and learning-path;
- in 2, glib hears the saying shape of a line objected to as a total or as defensive;
- in 1, one reply puts total and glib at 4 with total's reason;
- in 9, the score hears another fault at the same line: a name not introduced, a long construction, a repetition, or a stretch of thirteen sentences that a frequent score meets by chance.

Repetition's place in the strong cover rests on one of those 9. It meets an `owner` flag written for work (CV 101, sentence 25), for another reason. On text 001 it runs the other way: missing-link hears the jump the author mended by splitting a paragraph, and unanchored-reference the names he anchored, each for its own reason.

Of the 45 strong flags (this count is the reading), 30 are heard by some score for their own reason, 3 are at half, and 12 are heard by none. The three at half are the hiccup (forgotten-beat, 3 of 6 runs; 4, 4 and 4 in the earlier format), the total at 013:7 (3 of 6), and CV 101's sentence 25 (work, 3 of 6: the primed cells give 4 and 4, the sealed and skill-reader runs 4, 3, 3 and 2). Of the 34 strong flags met, then, 30 are heard for their own reason; 013:7 and 101:25 are met only by another score for another reason while their own score is at half, and 013's opening is met twice only by chance. The 12 heard by none:

- three hand edits in text 001;
- four totals in 013 and 017;
- 013's opening (sentences 1 to 13), objected to as explaining what the reader knows, which total and glib meet only by chance;
- the analogy placed before the account in 015;
- the machine-written opening of 016;
- CV 101's sentence 9, written for level;
- 013's opening again, as a second flag: objected to as a picture before the problem.

Each score with the strong objections it hears for its own reason (reading):

| Score | Strong flags heard | Of them, objections no other score hears for its reason |
|---|---|---|
| total | 4 | 4 |
| glib | 4 | 4 |
| defensive | 2 | 2 |
| level | 6 | 5 |
| must-not-conclude | 3 | 2 |
| height | 6: two sentences of chapter V (015:10 and 015:11), each carrying two flags, and two on CV 103 | 1 |
| learning-path | 6 | 1 (sentence 25 of the whole chapter's two earlier versions, which height scored 0) |
| missing-link | 1 | 1 |
| unanchored-reference | 1 | 1 |
| lowered-standing | 2, both on the one sentence height hears for the same reason | 0 |
| forgotten-beat | none met; the hiccup at half | 1 at half |
| work | none met; CV 101's sentence 25 at half | 1 at half; also two `audit` flags no other score meets |
| infantilization | none in a text with expectations; on the brief outside the lab, the urgency label the author struck, 4 in 3 of 3 runs, with no faults row in any (measured from the corpus) | 1 |
| every other score | 0 | 0 |

Quiets broken that name the score: glib breaks one line of 016 that the author kept. Height breaks two kept sentences of the whole chapter, and level the line on CV 104 the author shaped himself. Must-not-conclude breaks the prediction of no row on CV 104, which the supervising session then judged right. Work breaks a line the author kept, in a chapter it is not shipped for. Firing at a kept line written for another score: learning-path 4 (all in a chapter, where it is not shipped), total 3, glib 3, repetition 2, unanchored-reference 2, missing-link 2.

### 3. Each score

Measured over the 643 checks, except infantilization, which no CV check runs:

| Score | Flags a check | Overlap with own second run (Jaccard) | Share of one run's flags the other run raises | Flags no other score raises (per run) | Unshared share in R* | Nearest score (r*) |
|---|---|---|---|---|---|---|
| forgotten-beat | 0.47 | 0.39 | 0.56 | 8% | 0.60 | glib 0.47 |
| unanchored-reference | 2.08 | 0.39 | 0.56 | 17% | 0.47 | restate 0.65 |
| missing-link | 1.51 | 0.49 | 0.65 | 16% | 0.53 | purpose-unclear 0.49 |
| out-of-order | 0.36 | 0.36 | 0.53 | 28% | 0.85 | unanchored-reference 0.30 |
| repetition | 6.66 | 0.70 | 0.83 | 64% | 0.92 | total 0.13 |
| contradiction | 0.40 | 0.25 | 0.39 | 33% | 0.93 | lowered-standing 0.14 |
| purpose-unclear | 0.40 | 0.32 | 0.48 | 12% | 0.64 | missing-link 0.49 |
| register-shift | 0.50 | 0.48 | 0.65 | 10% | 0.67 | glib 0.50 |
| long-dependency | 2.45 | 0.51 | 0.68 | 26% | 0.58 | restate 0.51 |
| total | 1.21 | 0.51 | 0.67 | 38% | 0.89 | glib 0.23 |
| defensive | 0.59 | 0.51 | 0.68 | 15% | 0.69 | glib 0.48 |
| glib | 1.85 | 0.66 | 0.79 | 15% | 0.44 | register-shift 0.50 |
| explained-to | 0.03 | 0.32 | 0.49 | 22% | 0.94 | glib 0.18 |
| lowered-standing | 0.05 | 0.23 | 0.38 | 10% | 0.73 | level 0.32 |
| height | 0.65 | 0.46 | 0.63 | 39% | 0.73 | learning-path 0.40 |
| level | 1.73 | 0.44 | 0.61 | 27% | 0.63 | frame 0.39 |
| frame | 3.41 | 0.54 | 0.70 | 23% | 0.61 | must-not-conclude 0.44 |
| learning-path | 0.63 | 0.49 | 0.66 | 10% | 0.65 | glib 0.45 |
| work | 1.76 | 0.42 | 0.59 | 44% | 0.74 | frame 0.30 |
| must-not-conclude | 3.51 | 0.64 | 0.78 | 25% | 0.68 | frame 0.44 |
| restate | 3.82 | 0.55 | 0.71 | 14% | 0.35 | unanchored-reference 0.65 |
| grain | 1.86 | 0.46 | 0.63 | 25% | 0.69 | long-dependency 0.41 |
| infantilization | 7.0 a run on text 030, 6.3 on the brief outside the lab | | 0.90 on 030, 0.53 on the brief | 5% of its flags no faults score raises on 030, 84% on the brief | | defensive 0.67 on briefs |

"No other score raises" counts a score of the same module only in the module's other run, since one reply scoring two columns is not two hearings.

Seldom repeating and seldom alone, an overlap under 0.40 and under 20% alone, are forgotten-beat, unanchored-reference, purpose-unclear and lowered-standing. Near the line are out-of-order (0.36, 28%), contradiction (0.25, 33%) and explained-to (0.32, 22%).

Flags per 100 sentences by kind of text show which scores only some kinds load (measured; CVs from the corpus, the rest from the lab's shipped runs):

| Score | CV | essay or chapter | brief |
|---|---|---|---|
| repetition | 12.5 | 1.1 | |
| explained-to | 0.06 | 0.0 | 6.2 |
| defensive | 1.1 | 0.8 | 10.0 |
| total | 2.3 | 5.1 | 11.2 |
| glib | 3.5 | 7.6 | 1.2 |
| long-dependency | 4.6 | 0.7 | |
| learning-path | 1.2 | 6.0, where it is not shipped | |

Level, frame, work, must-not-conclude, restate and grain run on CVs alone, and infantilization on briefs alone.

### 4. Conclusion: twelve scores

The derivation: keep a score when it hears, for its own reason, a strong objection that no kept score hears; merge two scores only when they grade the same. Two kinds of evidence are let in beside a flag met: a flag at half, which test 4 under "What needs new reader calls" settles, and the one objection on record outside the texts with expectations, the label the author struck from a real brief. On the evidence above (measured unless marked), twelve pass, nine of them on flags met and three (forgotten-beat, work, infantilization) on those two kinds. No two of the twelve grade the same: their largest r* on CVs is 0.48, glib with defensive, which is 0.01 on essays. Twelve and the thirteen dimensions of part 1 are different counts: part 1 counts what the readers hear in a CV, and twelve counts what the record asks of them, which leaves the length and repetition directions unused.

| Kept | Why |
|---|---|
| total | 4 of the author's totals heard, none heard by another score for that reason; 89% of what it hears unshared |
| glib | 4 rulings on the saying shape heard; most repeatable score after repetition (0.66) |
| defensive | 2 objections heard; on briefs it is what infantilization comes nearest |
| height | the disowning lines of chapter V; takes in lowered-standing |
| level | 6 strong flags, 5 heard by no other score |
| must-not-conclude | 3 strong flags; takes in frame's question as a fact, subject to test 3 |
| learning-path | the whole chapter's sentence 25, which height scored 0; CVs only, as shipped |
| missing-link | the jump in text 001 the author mended |
| unanchored-reference | the names in text 001 he anchored; subject to test 1 |
| forgotten-beat | the hiccup, the lab's founding case, which no other score hears; at half, subject to test 4 |
| work | CV 101's sentence 25 at half, and two audit cuts no other score meets; 44% of its CV flags alone; subject to test 4 |
| infantilization | the urgency label the author struck from a real brief, which faults did not hear; briefs only |

Dropped or merged, each on its evidence:

| Score | Evidence |
|---|---|
| lowered-standing, into height | Its two strong flags lie on one sentence, which height hears for the same reason. Height alone hears the next sentence. It raises 0.05 flags a check and has the lowest repeat of all, 0.23. Height / lowered-standing is 0.30 on CVs and 0.41 on essays. |
| frame, into must-not-conclude's fact | The record holds no objection of the author's about framing; it met only lines written for it on texts where it ran alone. It shares the impression family with must-not-conclude (0.44; 0.57 on flags, the highest pair on flags) and level (0.39), and like them is steered by a fact. |
| explained-to | Its one strong objection, the opening of 013, it does not hear. It raises 0.03 flags a check on CVs and none on essays. On the lab's brief every flag of its falls where infantilization also flags; on the real brief it flags lines the author left alone, undecided. |
| repetition | It hears no objection for its own reason: its one strong meet is another fault on a line objected to for work. It fires at two kept lines of the CVs, and raises 6.66 flags a check, the most of any score. It is also the steadiest score and the most its own (0.70, 0.92). The rule drops it; whether the author holds an objection the record lacks is his to say, and of all the drops this is the one to put to him first. |
| contradiction | No flag heard for its reason. Its overlap with its own second run is 0.25, the lowest after lowered-standing. The author's ruling on how its rows should read is in its favour; no recorded place where it should fire is. |
| long-dependency | No strong flag heard for its reason. Its family is largely sentence length (with restate 0.51, falling to 0.37 within sentence sort). |
| out-of-order, purpose-unclear, register-shift | No flag met, under any variant. Each raises 0.36 to 0.50 flags a check. Another score also raises 88% of purpose-unclear's flags and 90% of register-shift's. Out-of-order and purpose-unclear repeat at 0.36 and 0.32. |
| restate, grain | Never run on a text with expectations, so the record can neither keep nor drop them. They are the job-application method's modules, not the skill's; tests 1 and 2. |

The eleven of the twelve that run on CVs raise 16.00 of the 35.95 flags a CV check raises today, 44.5%. The rest come mostly from repetition 6.66, restate 3.82, frame 3.41, long-dependency 2.45 and grain 1.86 (measured). In the readers' hearing, two of the six shared directions, length and repetition, carry no objection on record.

Several of the twelve rest on a single objection (forgotten-beat, missing-link, unanchored-reference, learning-path's chapter line, infantilization), and two of those at half. That is the most the record can carry, and the number is twelve only so far as the record goes. If restate and grain pass their tests the count becomes thirteen or fourteen, or stays twelve with restate in unanchored-reference's place. If forgotten-beat and work fail test 4, it falls to ten.

### Where the evidence disagrees with the eight-module design

The design under test: clarity (restate, unanchored-reference, long-dependency), flow (missing-link, forgotten-beat, out-of-order, purpose-unclear), consistency (repetition, contradiction, register-shift), trust (total, glib, defensive, explained-to), footing (height, lowered-standing), impression (level, frame, must-not-conclude), selection (work, grain, learning-path), peer (infantilization).

- **Consistency is not a family** (measured). Its three scores' pairs are r* 0.01 to 0.08. Register-shift hears with glib on CVs (0.50) and with missing-link on essays (0.63). Repetition would be 88% of the module's flags on a CV, which breaks the author's rule that one score should not swamp its module's count. None of the three meets a strong flag for its reason.
- **Selection is not a family** (measured). Work / grain 0.07, work / learning-path −0.05, grain / learning-path 0.23. Learning-path hears with height (0.40) and glib (0.45), grain with long-dependency (0.41) and restate (0.39). The only ground for the module is that all three run on CVs alone, and that ground is real.
- **Trust holds a score of briefs** (measured). Explained-to raises 6.2 flags per 100 sentences on briefs, 0.06 on CVs and 0 on essays, and 94% of what it hears is its own. By the author's rule on kinds of text it does not share a module with glib, which essays load most.
- **Footing's second score adds nothing.** Lowered-standing is 7% of the module's flags on a CV (measured), and its only strong objection is heard by height for the same reason (reading).
- **Clarity and flow are cut through a family.** Restate, unanchored-reference and missing-link load together (0.47 to 0.65, measured), across the line between the two modules. Long-dependency's link to restate is mostly sentence length.
- **Trust's groups do not travel.** Glib's pairs with defensive and register-shift (0.48, 0.50 on CVs) are 0.01 and 0.08 on essays (measured), so a module fitted to CV correlations would group differently from what an essay reader hears.
- **Agreement.** Impression (level, frame, must-not-conclude) is the one family the data draw as the design draws it, though frame there has no objection behind it. Peer agrees.

## What needs new reader calls

Each test runs with the skill's current reader, a subagent launched as the skill launches it, three runs a text unless said otherwise, and is judged by the rule of `tally.py`.

1. **Restate against unanchored-reference.** Texts 016, 001 and 015, and CVs 101, 102 and 104. The first arrangement is restate alone; the second is flow as shipped, with new runs to match. Restate earns a place if it meets 016's opening (2,3), an `owner` flag no score meets today, in 2 of 3 runs without breaking a quiet of 015 or 016. If it also meets 001:15, the names the author anchored, which unanchored-reference hears today, it replaces unanchored-reference. If it meets neither, it stays out.
2. **Grain.** Texts 013 and 014, chapter VI before and after the author's rewrite, and the whole chapter in its latest version for its kept stories. Grain alone on each; the two arrangements are the draft and the rewrite. Grain earns a place if it meets 013's opening (1 to 13, an `owner` flag work was written for and misses) in 2 of 3 runs, at a chance below one half, and breaks no quiet on 014's opening or the chapter's stories.
3. **Frame as a fact of must-not-conclude.** Texts 027 to 029, CVs 101, 102 and 104, and the single-pass lab's corpus CVs cv1 to cv6. The first arrangement is frame and must-not-conclude in separate calls, as shipped; the second is must-not-conclude alone, its fact extended by the frame sentence. Fold frame in if the second meets the three constructed frame flags (two lines each) in 2 of 3 runs, keeps must-not-conclude's three strong flags on 101, and flags in most runs at least 80% of the sentences the first arrangement's two scores flag, breaking no kept line of 101 or 102. Otherwise frame stays, and the count is one more.
4. **The two scores at half.** Six more runs of flow as shipped on 001 and on 004, whose 004:14 is a question the text answers on purpose two paragraphs later, and six of work on CV 101. Each score stays if its flag (001:19,20; 101:25) is met in more than half of all its runs, now 3 of 6 each, and forgotten-beat does not break 004:14. A score that fails goes.
5. **The trimmed calls.** Flow asking only forgotten-beat, unanchored-reference and missing-link, and faults asking only total, defensive and glib, against the shipped nine and five. The texts are 001, 004, 013 to 017, 019, 021 to 026 (glib's quiets) and 101, 102 and 104. The trimmed calls ship if each kept score meets every flag it meets under the shipped call and breaks no quiet it does not break now. A score asked in one call moves with what else that call asks: a rewording of glib moved the totals. If a kept score loses a flag, the dropped questions stay in the call, unreported.

## Tests with new reader calls

Every test on this page is run and judged. "Undecided" is the second rule's verdict between pass and fail; "measured" marks runs with no rule set before them.

| Test | State | Decision | Commit holding the result |
|---|---|---|---|
| 1: restate | decided | Stays out: meets neither 016:2,3 nor 001:14,15 | 17edfb1b |
| 2: grain | decided | Stays out: meets 013's opening in 0 of 3 runs | 17edfb1b |
| 3: frame folded into must-not-conclude | undecided | Both falls pass the spread and are under a third | 4a887296 |
| 4: the two scores at half | decided | Both go: forgotten-beat 3 of 7, work 3 of 8 | 17edfb1b |
| 5: flow and faults cut to their kept columns | decided under both rules | First rule: all three cuts fail. Second rule: flow-five and faults-three fail, each on one run in four scoring a kept line | first rule ed37873a; second rule ab1165a9 |
| 6: level and must-not-conclude pasted into one module | undecided | Level falls at four of its five `owner` objections on 101, by 1.75 where 1.92 fails | d5218289 |
| 7: flow asking seven | decided | Fails on three objections' shares | 8b1d7070 |
| 7, four more runs a side on 001 and 101 | measured | The two flows hear the objections about alike | 8b1d7070 |
| 8: shouted in lowered-standing's place in faults | undecided | No score fails; defensive's flags a run fall 8.00 to 5.75 | 8b1d7070 |
| 9: level's question in must-not-conclude's fact | decided | Fails | 8b1d7070 |
| 10: level's, frame's and learning-path's questions there | exploratory | Fails | 8b1d7070 |
| 11: height's question as must-not-conclude's fact | decided | Stands | 8b1d7070 |
| 12: learning-path and work pasted | decided | Fails | 8b1d7070 |
| The recut, a turn each | measured | Hears the objections as the shipped eight turns do | 8b1d7070 |
| 13: five scores as one question | decided | Fails | c04ca4f3 |
| 14: level and frame | decided | No score fails | 99cb15c0 |
| 14, eight runs a side | measured | Level loses about a sixth of its run-lines | d3ae5fac, 7dddab4f |
| 15: height, lowered-standing, learning-path | decided | Height fails | 99cb15c0 |
| 16: level and work | decided | Both fail | d3ae5fac |
| 17: test 15's question on CV 103 and the chapter | undecided | Height's flags a run fall 32% | d3ae5fac |
| 18: height, level, frame | decided | Height and level fail | d3ae5fac |
| 19: work and must-not-conclude | decided | Work fails | d3ae5fac |
| 20: height and lowered-standing | decided | Height fails | d3ae5fac |
| 21: flow with two scores folded in | decided | Fails | d3ae5fac |
| Flow against itself; three more arrangements a turn each | measured | Flow's failures in 7 and 21 lie within its own split, but for the deferral 004:14 | d3ae5fac |
| 22: impression written as a whole | decided | No wording passes tuning; the third, the best of three, is frozen | 8e28b487, 87423a6b |
| 23: selection written as a whole; five modules a turn each | measured | Work scored as alone; five turns score the objections as the shipped eight do | 8e28b487 |
| 24: out-of-order widened to a sentence met before the reader is ready for it | measured | Shipped: an ask ahead of its story is flagged in 12 of 12 runs against 3 of 9, and the guards hold | ae42bca6 |
| 25: restate as a clause of long-dependency, and as flow's second question | measured | Shipped as a second question: 2 as a clause, 4 or 5 asked after the nine | ae42bca6 |

Tests 1 to 6 were written before their calls and committed before the first. All six are run: 219 calls and $10.51 by the runner's ledger, under the caps of 220 and $22; no call was reported not clean.

The first rule of tests 3, 5 and 6 was replaced on 29 November 2026, as set out under "Second rule for tests 3, 5 and 6". Test 5's calls had all been made, and its result under the first rule was in hand, when the rule changed, so its second rule is a different test. Tests 3 and 6 had no call under the first rule.

### How they run

- **Readers.** Every call is a separate reader in a sealed room, made by the single-pass lab's `arrange.py --mode clean` under the owner's test account, a new room per call.
- **Controls.** Every candidate is set against a sealed control made the same way. That is the single-pass lab's `private/runs-clean` where it covers the text and module, and new sealed runs where it does not.
- **Prompts.** A candidate's prompt is the skill's `template()` filled with three things: its module file, the text block of the control's material, and the text's front matter. So it differs from its control's prompt only in the module file. `scripts/candidates.py build` checks that the shipped files, filled the same way, give each of the 45 control prompts byte for byte, and they do.
- **Budget.** Calls go to `private/calls/runs`, whose ledger caps them at $15. The plan below is 144 calls, under the cap of 150, which leaves six for reruns. The tests run in the order 5, 6, 3, 1, 2, 4, so that a shortfall cuts from the end.
- **Reruns.** A reply without END, or a call the runner reports NOT CLEAN, is run once more. A comma where the TAB belongs is read as `arrange.parse` reads it.

Judging follows the rule of `tally.py` as `expectations.py` applies it:

- A score meets a flag when it scores 4 or more at one of the flag's sentences in more than half its runs: 2 of 3, or 2 of 2 on the CVs, whose controls have two runs.
- It breaks a quiet by the same rule, counting the quiet's neighbouring sentences.
- Every score is judged at every expectation of its text, whichever score the expectation was written for. A quiet over a whole text is judged only for the scores it names.
- Texts 013 to 016 carry both roots' expectations. Strengths are as defined under Records.

### The tests

**Test 5: the cut calls.**

- *Arrangements.* Flow as shipped (nine scores) is set against two cuts:
  - `candidates/flow-three/flow.md`: forgotten-beat, unanchored-reference and missing-link;
  - `candidates/flow-five/flow.md`: those three, with contradiction and long-dependency. Contradiction keeps its instruction on real or apparent.

  The second cut was added at the request of the session that owns the runner, before any call. It argues from named cases that contradiction and long-dependency hear what nothing else does. Faults as shipped (five scores) is set against `candidates/faults-three/faults.md`: total, defensive and glib.
- *Texts and runs.*
  - Flow: 001, 004, 015 and 016 with three runs; 101, 102 and 104 with two, as their controls.
  - Faults: 001, 004, 013 to 017, 019 and 021 to 026 with three runs; 101, 102 and 104 with two.

  Every control is on record. 84 calls.
- *What decides it.* A cut stands if none of its scores loses a flag it has today. That is, every expected flag that a kept score meets under the shipped call, whatever score the flag was written for, the same score meets under the cut. Flow-five is judged the same way for its five scores.
- *Reported with it:*
  - the analysis's second condition, that no kept score breaks a quiet it does not break under the shipped call. Where it disagrees with the rule above, I say so;
  - what the cut columns raise under the control: their flags a run, the expected flags they meet and the quiets they break;
  - for each flag lost, how many control runs and how many candidate runs met it. A flag the control meets in 2 of 3 runs can be lost to noise alone, and test 4's three new runs of the shipped flow on 001, set against its control, measure that noise on one text.

**Test 6: level and must-not-conclude as one module.**

- *Arrangements.* Level and must-not-conclude as shipped, each in its own call, against `candidates/impression/impression.md`: one call that asks both, each criterion word for word.
- *Texts and runs.* 101, 102 and 104, two runs each, against the two sealed control runs of each module on record. 6 calls.
- *What decides it.* The merged module stands if both of these hold:
  - every flag of strength `owner` or `accepted` that level or must-not-conclude meets apart, the same score meets in the merged module;
  - it breaks no line the author kept. These are the quiets at named sentences on the three CVs: 101:28, 30, 33–34 and 45–46; 102:3, 9–10, 33 and 40–42; 104:27.
- *Known before the calls.*
  - Apart, level meets three such flags on 101 and must-not-conclude three, one of them shared (101:24).
  - Level apart already breaks 104:27, a line the author shaped himself, in both its runs. So under the rule as written, the merged module passes only if it does better there than level does alone.
- *Reported beside it.* The comparative reading: it breaks no kept line that the two apart leave unbroken. The whole-text predictions on 104 are reported and do not decide.

**Test 3: frame folded into must-not-conclude.**

- *Arrangements.* Frame and must-not-conclude as shipped, each in its own call, against `candidates/must-not-conclude-frame/must-not-conclude.md`. That is must-not-conclude with frame's sentence in its criterion and frame's fact as a second fact.
- *Texts and runs.*
  - 027, 028 and 029, three runs of each arrangement. These texts carry a frame fact and no must-not-conclude fact, so there the first arrangement is frame alone, and the candidate runs with its must-not-conclude fact empty, as `--fact must-not-conclude=""` would send it.
  - 101, 102 and 104, two runs. No frame fact for that post is on record: no frame call in the corpus has their reader line. So frame's fact is filled with the text's `taken-for` sentence, which has the frame facts' own form ("The author is to be taken for …"), in both the frame control and the candidate. Frame runs new there; must-not-conclude's control is on record.
  - The analysis's corpus CVs cv1 to cv6 are left out. The 36 calls they need do not fit under the cap beside the other tests.

  30 calls.
- *What decides it.* Frame folds in if every expected flag that frame or must-not-conclude meets apart, the candidate meets too.
- *Reported with it.* The analysis's further conditions:
  - the candidate flags, in most of its runs, at least 80% of the sentences that either score flags in most runs apart, here over 027 to 029 and 101 to 104;
  - it breaks no kept line of 101 or 102.

**Test 1: restate.**

- *Arrangements.* Restate alone, the job-application method's file as it stands. Flow as shipped, on record with three runs, is the control for unanchored-reference.
- *Texts and runs.* 016, 001 and 015, three runs each. 9 calls.
- *What decides it.*
  - Restate earns a place if it meets 016:2,3, which is of strength `owner` and written for unanchored-reference, and which no score meets today; and if it breaks no quiet of 015 or 016.
  - If it also meets 001:14,15, the flag that holds sentence 15, which unanchored-reference meets today, it may replace unanchored-reference.
  - If it meets neither, it stays out.

**Test 2: grain.**

- *Arrangement.* Grain alone, the method's file as it stands. There is no control, since nothing shipped asks what grain asks.
- *Texts and runs.* 013 and 014, three runs each. 6 calls.
- *What decides it.* Grain earns a place if it meets 013:1–13 at a chance below one half, and breaks neither quiet on 014's opening (014:1–14, written for work and for explained-to).
  - 013:1–13 is of strength `owner` and was written for work; the same sentences also carry a flag of strength `author` written for explained-to.
  - The analysis also named the whole chapter, for its kept stories. That text is left out, as the request for these tests sets the texts at 013 and 014.

**Test 4: the two scores at half.**

- *Arrangements.* Flow as shipped on 001 and 004, and work as shipped on 101, three new sealed runs each. 9 calls.
- *What decides it.*
  - Forgotten-beat stays if it meets 001:19,20 in more than half of all its runs, those on record with the new ones, and does not break 004:14 over those runs. The count is now 3 of 6 (primed cells 1 of 3, sealed 2 of 3), so it needs at least 2 of the 3 new.
  - Work stays if it meets 101:25 in more than half of all its runs. The count is now 3 of 6 (cells 2 of 2, sealed 0 of 2, the skill's own reader 1 of 2), so it needs at least 2 of the 3 new.
- *Reported beside it.* The sealed runs alone.

### The candidate files

Each is in the form of the skill's shipped modules and keeps each kept score's present column name. Each criterion it keeps is the shipped one word for word. What changed from the shipped file:

- **`flow-three/flow.md`.**
  - "nine" became "three" in the lead and in the output line.
  - Criteria 4 to 9 are gone.
  - "except as the special instruction below requires" and the special instruction are gone, since both concern contradiction.
- **`flow-five/flow.md`.**
  - Contradiction and long-dependency are renumbered 4 and 5.
  - "nine" became "five".
  - The special instruction's "(6)" became "(4)".
- **`faults-three/faults.md`.** Criteria 4 and 5 are gone, and "five" became "three".
- **`must-not-conclude-frame/must-not-conclude.md`.** The one criterion change, which test 3 requires. After the `{must-not-conclude}` fact, the criterion adds `{frame}` and "Nor should the reader take the author for someone other than that, in another line of work or at another stage of it.", which are frame's fact and its question's words.
- **`impression/impression.md`.**
  - Level's and must-not-conclude's criteria, word for word, as items 1 and 2.
  - The lead, the row rule and the order of the reason's words take the form of the shipped modules of several scores ("the two offences below", "where any offence scores 2 or more", "the two scores comma-separated").
  - Must-not-conclude's rule on the reason now reads "Where must not conclude (2) scores 4 or more".

Each file's `can-start` line is `untried`.

### Second rule for tests 3, 5 and 6

Changed on 29 November 2026 by the supervising session, after test 5's 84 calls were made and its result under the first rule was in hand, and before any call of tests 3 and 6.

**Why it changed.** The first rule asks that every flag be kept, on two or three runs a cell. A score agrees with its own second run on about half its flags, so a candidate can lose a flag, or keep one, by chance alone, and a rule of that kind decides by noise. Test 5's first result shows it: most of the flags it lost were met by the control in 2 of 3 or 2 of 2 runs.

**The second rule.**

- *Runs.* Four runs a cell on both sides. Where the sealed control on record has fewer, the further control runs are made the same way.
- *Measures.* Each kept score is measured over the texts of its test in three ways:
  - *flags a run*: the mean, over runs, of the sentences it flags, summed over the texts;
  - *objections met*: for each recorded objection of strength `owner`, `author` or `accepted` on those texts, the share of runs in which the score scores 4 or more at one of its sentences, summed over the objections;
  - *kept lines scored*: the same share over the quiets at named sentences on texts the author wrote. A quiet on a text constructed for the lab (019, 021 to 029) is not a line he kept, so it is reported apart and does not decide.

  An objection or a quiet that appears twice on the same sentences counts once. Whole-text quiets are predictions and are left out.
- *The yardstick.* The control is measured against itself. Its four runs on each text are split into two pairs, and each measure is taken on each pair. The spread is the absolute difference between the two pairs, averaged over the three ways of pairing four runs. That average is my choice, made because no one pairing is better than another.
- *What decides it.*
  - A candidate stands if, for every kept score, its difference from the control lies within the spread on all three measures.
  - It fails if any kept score falls by more than the spread and by at least a third on flags a run or on objections met, or rises by more than the spread and by at least a third on kept lines scored.
  - Anything between is reported as undecided, with its figures, and is not rounded to a pass.
- *Test 3's control.* For test 3 the kept score is must-not-conclude, carrying frame's question. Its control is frame and must-not-conclude taken together: in run *n*, a sentence is flagged if either module's run *n* flags it.
- *What the measures leave out.* Frame's flags on 027 to 029 are of strength `constructed`, so test 3's objections measure holds only must-not-conclude's. The share of runs meeting frame's constructed flags, and breaking its constructed quiets, is reported and does not decide.

**Calls.** The budget is raised to $22 and 220 calls, counting the 84 already made, which leaves 136. Four runs a cell for everything would take 156. To fit all six tests:

- Flow-three is not run to four runs. The supervising session's instruction keeps the five-column cut in full and the three-column cut only with what is left. Its result under the first rule stands.
- Test 3's texts become 027, 028, 029 and 101. These hold frame's flags and must-not-conclude's three strong flags, and 101 holds kept lines. CVs 102 and 104 are left out; no condition of the analysis names 104.
- Test 4 takes two new runs a cell in place of three, decided before any of its calls. Its rule stays: more than half of all its runs, now 5 of 8.
- The fourth control run of the shipped flow on 001 and 004 in test 5 is also one of test 4's new runs.

That plan is 135 calls: test 5 60, test 6 24, test 3 32, test 1 9, test 2 6 and test 4 4. Tests 1, 2 and 4 keep their rules.

Two replies slipped in form and were rerun once, which the plan had no call to spare for:

- a fourth shipped flow on 004 gave one row ten scores;
- a level control on record answered in a table.

The second rerun's call came from test 4, before any call of test 1, 2 or 4. Forgotten-beat's first new run on 001, made as test 5's fourth control, did not meet 001:19,20. That leaves the hiccup at 3 of 7 runs, and one more run can bring it to at most 4 of 8, which is not more than half; the same holds for 004:14, at 0 of 7. So forgotten-beat's second new runs on 001 and 004 are not made. Work keeps its two new runs on 101.

### Results

**Test 5 under the first rule: all three cuts fail** (measured). Three runs a cell on the essays and lab texts, two on the CVs, as their controls; 84 calls, every reply complete, no call reported not clean.

| Cut | File | Expected flags its kept scores meet under the shipped call | Of them, met under the cut | Lost | Gained | Quiets newly broken |
|---|---|---|---|---|---|---|
| flow-three | `candidates/flow-three/flow.md` | 11 | 5 | 6 | 1 | 3 lines at 2 places |
| flow-five | `candidates/flow-five/flow.md` | 12 | 7 | 5 | 2 | 1 |
| faults-three | `candidates/faults-three/faults.md` | 22 | 21 | 1 | 6 | 3 lines at 2 places |

The losses, each with the runs that scored the flag 4 or more, control then cut:

- *Flow-three:*
  - forgotten-beat at 001:19,20, the hiccup (`author`): 2 of 3, then 1 of 3;
  - missing-link at 001:14,15 (`author`): 2 of 3, then 0 of 3;
  - missing-link at 101:20–22 (`owner`, written for level): 2 of 2, then 0 of 2;
  - missing-link at 101:22 (`reading`): 2 of 2, then 0 of 2;
  - missing-link at 102:36 (`reading`): 2 of 2, then 1 of 2;
  - unanchored-reference at 101:40 (`audit`): 2 of 2, then 1 of 2.

  It newly broke forgotten-beat at 004:14, the deliberate deferral, and unanchored-reference at 015:20, a line the author kept.
- *Flow-five:*
  - forgotten-beat at 001:19,20: 1 of 3;
  - missing-link at 001:14,15: 1 of 3;
  - missing-link at 101:20–22, at 101:22 and at 102:36: each 0 of 2.

  It gained unanchored-reference at 101:18,19 (`owner`, written for level) and contradiction at 101:11 (`reading`). It newly broke unanchored-reference at 016:71–73, a line the author kept.
- *Faults-three:*
  - total at 017:85 (`author`): 3 of 3, then 1 of 3. Glib meets it there instead, in 2 of 3.

  It gained defensive at 015:45,46 (`owner`: 1 of 3, then 3 of 3) and five other flags. It newly broke total at 016:53,54 and 016:54, lines the author kept.

Missing-link on CV 101 fell in both flow cuts, from 3.5 flags a run to 0.5. Every other loss but faults-three's at 017:85 is of a flag the control met in no more runs than the rule needs.

What the cut columns raise under the shipped calls (measured, flags a run summed over the texts):

- *On the seven flow texts:* repetition 20.8, long-dependency 4.8, contradiction 4.3, purpose-unclear 3.8, register-shift 2.2, out-of-order 0.5. The expected flags they meet there:
  - register-shift at 001:11 (`author`);
  - long-dependency at 101:23 (`owner`, written for level), which flow-five keeps;
  - repetition at 101:25 (`audit` and `owner`, both written for work).

  They break two kept lines, repetition at 101:30 and 102:33.
- *On the 17 faults texts:* explained-to 0.8, lowered-standing 1.0. Lowered-standing meets 015:10 (`author` and `owner`); they break no quiet.

**Test 5 under the second rule: flow-five and faults-three fail** (measured). Four runs a cell on both sides. That took 60 further calls, and one rerun of a control call (the fourth shipped flow on 004) whose reply gave one row ten scores for flow's nine; the rerun is counted in its place. Flow-three was not brought to four runs and is not judged by this rule. Each figure is control / cut / spread, summed over the test's texts; flags and objections are per run.

| Cut and score | Flags a run | Objections met | Kept lines scored | Score |
|---|---|---|---|---|
| flow-five: forgotten-beat | 2.25 / 3.50 / 0.83 | 0.50 / 0.25 / 0.33 | 0.00 / 0.25 / 0.00, fails | fails |
| flow-five: unanchored-reference | 15.00 / 22.00 / 2.00 | 2.75 / 3.75 / 0.50 | 1.75 / 1.75 / 0.50 | undecided |
| flow-five: missing-link | 9.00 / 9.25 / 2.67 | 2.25 / 2.25 / 1.17 | 0.50 / 0.50 / 0.33 | stands |
| flow-five: contradiction | 4.25 / 6.75 / 0.83 | 0.00 / 0.00 / 0.00 | 0.00 / 0.25 / 0.00, fails | fails |
| flow-five: long-dependency | 5.00 / 6.50 / 0.67 | 1.00 / 0.75 / 0.00 | 0.25 / 0.00 / 0.50 | undecided |
| faults-three: total | 30.00 / 33.25 / 4.00 | 5.25 / 6.00 / 1.50 | 0.75 / 1.00 / 0.83 | stands |
| faults-three: defensive | 5.00 / 9.00 / 0.67 | 1.25 / 2.00 / 0.50 | 0.00 / 0.25 / 0.00, fails | fails |
| faults-three: glib | 51.25 / 65.75 / 5.50 | 8.00 / 10.00 / 2.00 | 2.75 / 3.00 / 0.50 | undecided |

How little decides it. Every failure is one run in four scoring a kept line that none of the four control runs scored, where the control's spread is therefore zero:

- flow-five's forgotten-beat at 004:14, the deliberate deferral;
- flow-five's contradiction at 016:71–73;
- faults-three's defensive at 104:27, the line the author shaped.

A measure the control never raises has no spread, so the rule fails a cut at its first run there. At those three places the test cannot tell a new fault from noise.

Leave those out, and what remains is this:

- No kept score falls past the yardstick on flags or objections, except long-dependency's objections: they go from 1.00 to 0.75 (101:23, 4 of 4 runs to 3 of 4), past a spread of 0 and short of a third.
- What moves is that the cuts raise more. The rule calls such a rise undecided.
- Missing-link and total stand.

One loss the sums hide. Faults-three's total at 017:85, an objection of strength `author`, falls from 4 of 4 runs to 1 of 4, as it fell under the first rule (3 of 3 to 1 of 3), while glib takes the line (0 of 4 to 3 of 4). Total's objections still rise overall, 5.25 to 6.00, on its gains in 013.

What the test could catch, as the smallest fall it calls a failure (measured from the control's spread):

| Score | Flags a run | Objections met |
|---|---|---|
| forgotten-beat | just past 0.83, of 2.25 | just past 0.33, of 0.50: the hiccup's share falling from 2 of 4 runs to 0 |
| unanchored-reference | 5.0, of 15.0 | 0.92, of 2.75 |
| missing-link | 3.0, of 9.0 | just past 1.17, of 2.25 |
| contradiction | 1.42, of 4.25 | it meets none |
| long-dependency | 1.67, of 5.0 | 0.33, of 1.0 |
| total | 10.0, of 30.0 | 1.75, of 5.25 |
| defensive | 1.67, of 5.0 | just past 0.5, of 1.25 |
| glib | 17.1, of 51.3 | 2.67, of 8.0 |

So it could not catch a fall of less than about a third of a score's figure, nor one objection's share moving by a run in four; it can catch a rise on a kept line the control never scores, but only by failing the cut at the first such run.

What the cut columns raise under the shipped calls, four runs (measured):

- *Over the seven flow texts:*
  - repetition: 21.0 flags a run, 1.5 objections met a run, 2.5 kept lines scored a run;
  - purpose-unclear: 3.25 flags a run;
  - register-shift: 2.0 flags a run, 0.75 objections, at 001:11;
  - out-of-order: 0.5 flags a run.
- *Over the 17 faults texts:*
  - explained-to: 0.75 flags a run;
  - lowered-standing: 1.0 flags a run, 1.0 objections, at 015:10.

**Test 3: undecided** (measured). The file is `candidates/must-not-conclude-frame/must-not-conclude.md`. Texts 027, 028, 029 and 101, four runs a cell on both sides: 32 calls, with must-not-conclude's two further control runs on 101, made for test 6.

| Measure | Frame and must-not-conclude apart | Candidate | Spread | Smallest fall that fails |
|---|---|---|---|---|
| Flags a run | 16.00 | 14.50 | 0.67 | 5.33 |
| Objections met | 4.50 | 3.75 | 0.33 | 1.50 |
| Kept lines scored | 0.00 | 0.00 | 0.00 | any rise |

Both falls pass the spread and stay under a third, so the rule calls the candidate undecided. The places:

- *Must-not-conclude's three strong objections on 101* (3, 12, 24) are met in 4 of 4 runs apart and 4 of 4 in the candidate.
- *What falls is two objections of strength `owner` written for other scores.*
  - 101:9, written for level: must-not-conclude met it apart in 2 of 4 runs, the candidate in 0 of 4.
  - 101:25, written for work: frame met it apart in 4 of 4 runs, with the `taken-for` sentence as its fact, and the candidate in 3 of 4.
- *On 101 as a whole,* the two modules apart flag 10 sentences a run between them; the candidate flags 7.
- *On 027 to 029* (reported, not deciding):
  - frame's three constructed flags are met in 4 of 4 runs both ways;
  - flags a run are 6.0 apart and 7.5 in the candidate;
  - the candidate scores a constructed quiet (029:1,2,3,6) in 2 of 4 runs, where frame scores it in none.

What it could catch. A fall in objections fails the candidate only past 1.5, so the candidate could lose one of must-not-conclude's three strong objections outright, a fall of 1.0, and still not fail; it would have to lose the equivalent of one and a half. A fall of less than 5.3 flags a run cannot fail it.

**Test 6: undecided** (measured). The file is `candidates/impression/impression.md`. CVs 101, 102 and 104, four runs a cell on both sides: 12 calls of the merged module and 12 further control runs.

One control on record had slipped in form. The second level run on 102 in the single-pass lab's `runs-clean` answered with a Markdown table where the TSV belongs. It is marked complete there, though `arrange.parse` reads no row from it. It was rerun here once and the rerun takes its place, as the rule on reruns says.

| Score | Flags a run: apart / merged / spread | Objections met | Kept lines scored | Score |
|---|---|---|---|---|
| level | 16.25 / 12.00 / 4.17 | 5.75 / 4.00 / 1.17 | 1.00 / 1.25 / 0.00 | undecided |
| must-not-conclude | 10.00 / 14.50 / 0.67 | 3.50 / 3.75 / 0.33 | 0.00 / 0.00 / 0.00 | undecided |

The smallest fall that fails:

- *level:* 5.42 flags a run and 1.92 objections. Its objections fall 1.75, past the spread and just short of a third.
- *must-not-conclude:* 3.33 flags a run and 1.17 objections.

The places, as runs of four meeting each objection, apart then merged:

- *Level falls at four of its five objections of strength `owner` on 101:*
  - 16,17: 4 then 2;
  - 18,19: 4 then 2;
  - 20–22: 3 then 1;
  - 23: 3 then 2.

  It also scores the kept line 102:3 in 1 run of 4 merged, where it scored it in none apart.
- *Must-not-conclude keeps 101:12 and 101:24 in 4 of 4 runs.* It goes from 4 to 3 at 101:3 and from 2 to 0 at 101:9. It now meets the work line 101:25 in 4 of 4 runs, where apart it met it in none.
- *104:27,* the line the author shaped, is scored by level in every run both ways. That is the line under which the first rule would have failed the merged module whatever it did elsewhere.

My reading: asked beside must-not-conclude, level hears the author's objections on 101 less often, and must-not-conclude hears more lines. The rule cannot call the first a failure on four runs.

**Test 1: restate stays out** (measured). Restate alone, the job-application method's `modules/restate.md` as it stands, on 016, 001 and 015, three runs each: 9 calls.

- *016:2,3,* the objection of strength `owner` written for unanchored-reference: met in 0 of 3 runs, at a chance of 2%. The shipped flow's unanchored-reference does not meet it either.
- *001:14,15:* met in 0 of 3 runs. Unanchored-reference meets it under the shipped flow.
- *The other strong flags on the three texts:* met in 0 of 3 runs each.
- *Quiets:* it breaks none on 015 or 016, nor on 001, where unanchored-reference breaks 001:14 and 001:17.

It flags 1.7 to 2.3 sentences a run. Restate meets neither flag the test names, so it stays out, and unanchored-reference keeps its place.

**Test 2: grain stays out** (measured). Grain alone, the method's `modules/grain.md` as it stands, on 013 and 014, three runs each: 6 calls.

- *013's opening, 1–13* (`owner`, written for work, and `author`, written for explained-to): met in 0 of 3 runs, at a chance of 12%. None of 013's six totals is met either.
- *014:* grain breaks no quiet there, the opening's two quiets included.

It flags 1.3 sentences a run on each text.

**Test 4: forgotten-beat and work go** (measured). The rule is more than half of all runs on record and new, the primed cells among them.

| Place and score | Primed cells | Sealed on record | Skill's own reader | New sealed | All | Met |
|---|---|---|---|---|---|---|
| 001:19,20, forgotten-beat | 1 of 3 | 2 of 3 | — | 0 of 1 | 3 of 7 | no |
| 004:14, forgotten-beat, quiet | 0 of 3 | 0 of 3 | — | 0 of 1 | 0 of 7 | kept |
| 101:25, work | 2 of 2 | 0 of 2 | 1 of 2 | 0 of 2 | 3 of 8 | no |

Over sealed runs alone, the hiccup is met in 2 of 4 and 101:25 in 0 of 4. What hears work's flag is the reader: the primed cells hear it every time and the sealed reader never.

### What the tests now support

- *Measured.*
  - Test 4 drops forgotten-beat and work.
  - Tests 1 and 2 keep restate and grain out.
  - The analysis's other ten stand as it left them: total, glib, defensive, height, level, must-not-conclude, learning-path, missing-link, unanchored-reference and infantilization.
- *Undecided.*
  - Test 3 does not show that frame folds into must-not-conclude. By the analysis's test 3, "otherwise frame stays, and the count is one more", which would make eleven. By its derivation frame hears no objection of the author's, so on the evidence it would go, and the count would be ten. Which of the two applies is the owner's to weigh.
  - Test 6 does not show that level and must-not-conclude can share a module.
- *Measured, under both rules.* Test 5 does not show that the shipped calls can drop their other questions. By the analysis's rule for that case, the dropped questions stay in the calls, unreported: flow keeps asking nine and faults five. That changes how the modules are cut, not how many scores the skill reports.

## Tests 7 to 11: candidates for a recut

Written on 29 November 2026 by the session that took this work over, before any of their calls. The owner asked for fewer modules and fewer scores, each score placed by a stated principle, and that infantilization should not be a module of its own. Each test below tries one move toward that. They are run and judged as tests 3, 5 and 6 were: sealed calls, one module a call, four runs a cell on both sides, the three measures against the control's own spread.

| Test | The move | Candidate | Control | Texts |
|---|---|---|---|---|
| 7 | Flow asks seven scores. Out-of-order and purpose-unclear go: neither has met a recorded objection with any reader, and each is a second heading for a remark another score makes (a thing given only later is a reference with no anchor yet; a sentence that delivers no point is a link or a beat missing). Repetition stays, so flow's reply keeps its length | `candidates/flow-seven/flow.md` | flow as shipped | 001, 004, 015, 016, CVs 101, 102, 104 |
| 8 | Faults keeps five scores: lowered-standing, which height hears for the same reason, gives its place to one new score, shouted (a line louder than what it asks of the reader), which is what the infantilization module was found to hear on real instructions | `candidates/faults-swap/faults.md` | faults as shipped | the 17 texts of test 5's faults cut, and briefs 030 and 031 |
| 9 | Level's question becomes a sentence of must-not-conclude's fact, as frame's did in test 3. Test 6 put the two side by side as two scores and level fell; this asks one score | `candidates/conclusions-level/must-not-conclude.md` | level and must-not-conclude apart, a sentence scoring the larger | CVs 101, 102, 104 |
| 10 | The same with level's, frame's and learning-path's questions together | `candidates/conclusions-all/must-not-conclude.md` | level, must-not-conclude and learning-path apart, and frame on 101 | CVs 101, 102, 104 |
| 11 | Height's question as the one fact of must-not-conclude, the shipped file unchanged | `skills/prose-stethoscope/must-not-conclude.md` | height | 001, 004, 015, 016 |

Decided before running:

- **The rule** is the second rule above. One reading is fixed now, because test 5 showed the need: a failure on kept lines counts only where the candidate scores the kept line in two or more of its four runs. A single run at a line the control never scored is reported and does not decide.
- **Test 7** supports the move if no kept score fails. A rise in flags a run is expected, since a call that asks less scores higher, and is reported.
- **Test 8** supports the move if none of total, defensive, glib and explained-to fails, and shouted flags the four loud lines of brief 030 (sentences 3, 6, 11, 13) in most runs and no sentence of 031 or of the essays in most runs.
- **Tests 9 and 11** fold a score into the fact only if the candidate stands, within the control's spread on objections met. Level is the score with the most objections no other score hears, so "undecided" keeps it a module.
- **Test 10** is exploratory and decides nothing unless test 9 stands.
- **Calls.** 28, 78, 12, 18 and 20, with the control runs that bring learning-path on the CVs, height on the essays and faults on the briefs to four: 156 calls, under a cap of $20 beyond what the ledger holds.

Added on 29 November 2026 after tests 7 to 11 were judged and before the calls below:

- **Test 12: learning-path and work as one module of two scores**, `candidates/selection-lp/selection.md`, on CVs 101, 102 and 104 against each alone. Both load for a CV and for no other kind of text, and neither is the score test 6 saw fall. Learning-path is asked first and work second, since in test 6 the first of two scores fell and the second rose, and work is the weaker of this pair. The move is supported only if both scores stand. 12 calls and 4 control runs of work.
- **Test 7, more runs.** Test 7 failed on three objections whose share of runs fell: 001:19,20, 001:11 and 101:23. Four more runs of the candidate and of the control on 001 and on CV 101 will show each share over eight runs. This is an extension made after seeing a result, so it is reported beside test 7 and does not replace its verdict. 16 calls.

Infantilization as shipped is not a candidate here. A separate study of 683 calls (not in this repository) found it scored fifteen urgency labels the owner had struck from a procedure in 7 of 45 runs, where shouted asked alone did in 58 of 90 and as a sixth score of faults in 38 of 90.

### Results of tests 7 to 12

187 sealed calls on 29 November 2026 at $8.57 by the runner's ledger, every reply complete and none reported not clean. `scripts/candidates.py judge --test N` prints each.

| Test | Verdict by the second rule | What it rests on |
|---|---|---|
| 7: flow asking seven | fails | forgotten-beat, register-shift and long-dependency each lose an objection's share of runs |
| 8: faults with shouted in lowered-standing's place | undecided, no score fails | total, glib and explained-to stand; defensive's flags a run fall from 8.00 to 5.75, past the spread and under a third |
| 9: level's question as a sentence of must-not-conclude's fact | fails | flags a run 24.25 to 14.25; level's objections on 101 at 16,17, 18,19 and 20–22 go from 4, 4 and 3 runs of four to none |
| 10: level's, frame's and learning-path's questions as sentences | fails | the same objections, and 101:23, go to none |
| 11: height's question as the one fact of must-not-conclude | stands | flags a run 4.00 against 3.75, objections met 2.25 against 2.00, no kept line scored by either |
| 12: learning-path and work as one module | fails | learning-path's flags a run fall from 2.75 to 1.75 and work's from 4.00 to 2.25; the CVs carry no objection of strength for either to lose |

**Test 7, read past its verdict.** Counting a line as heard when any score of flow flags it, the seven-score flow and the nine-score flow hear the objections about alike: summed shares of runs 6.25 against 6.50, and it scores the kept lines less, 3.50 against 4.50. The two dropped scores met no objection and scored no kept line under the control. What changes is which score carries a catch, and where. Over eight runs a side on 001 and CV 101, made after the verdict:

- the hiccup, 001:19,20: 2 of 8 runs with nine scores, 0 of 8 with seven;
- 001:11: heard by some score in 8 of 8 both ways, register-shift 4 then 2 and missing-link 7 then 8;
- 101:18,19 and 101:20–22: 3 and 2 of 7 runs with nine scores, 8 and 6 of 8 with seven, each by unanchored-reference;
- 101:23: 6 of 7 and 6 of 8;
- kept lines 101:28 and 101:33,34: 2 and 2 of 7 with nine scores, 6 and 4 of 8 with seven; 001:17: 6 of 8, then 3 of 8.

So flow asking seven is a different reader and not a plainly better or worse one. The move is not supported.

**Test 8, the places.** Faults as shipped and the candidate hear the same objections in sum once lowered-standing's one is set aside: 13.25 with all five shipped scores, 12.25 with its four kept ones, 12.25 for the candidate. That one is 015:10, which lowered-standing meets in 4 of 4 runs and no other faults score in any. Height asked alone meets 015:10 and 015:11 in 4 of 4. Shouted flags sentences 3, 6, 11 and 13 of brief 030 in 4 of 4 runs each, no sentence of 031, and none in any of the seventeen essays, constructed texts and CVs. On the three excerpts of a real procedure outside this repository, where the owner struck fifteen urgency labels, the candidate scored a label 4 or more in 28 of 60 runs and in 3 of 60 once struck (24 further calls, $1.13).

**Tests 9, 10 and 12 agree with test 6.** Each way tried of putting two of the one-score modules into one question lost what one of them hears: level beside must-not-conclude as two scores (test 6), level as a sentence of the other's fact (9, 10), learning-path with work (12). Frame's question survived as a sentence (test 3) and height's as the only fact (11).

### The recut asked a turn each

`scripts/turns.py` asks a whole arrangement of one sealed reader, a turn a module in one session, which is how the skill asks by default. Each arrangement three runs a text; 73 sessions and 269 turns at $10.55. Four replies slipped in form: one flow reply that was a placeholder line, two faults replies with a score too many in every row, and one row of a height reply. A run holding a reply that mostly does not parse is left out whole, and three were run again.

The recut is the arrangement tests 3 and 8 support: faults with shouted in lowered-standing's place, frame's question carried by must-not-conclude's fact, and no infantilization module.

| Kind of text | Arrangement | Turns | Objections scored by some score, summed shares of runs | Kept lines scored | Flags a run | Cost of a run |
|---|---|---|---|---|---|---|
| CVs 101, 102, 104 | shipped | 8 | 9.33 of 10 | 4.75 of 9 | 129.0 | $0.29 |
| | recut | 7 | 9.67 of 10 | 4.67 of 9 | 108.3 | $0.27 |
| Essays 001, 004, 015, 016 | shipped | 3 | 8.33 of 14 | 4.00 of 13 | 59.0 | $0.13 |
| | recut | 3 | 9.00 of 14 | 3.67 of 13 | 56.7 | $0.14 |
| Briefs 030, 031 | shipped, with infantilization | 3 | none set | none set | 40.0 | $0.10 |
| | recut | 2 | none set | none set | 33.3 | $0.08 |

- *On CV 101* level meets 16 to 23 in 3 of 3 runs both ways. The line written for work, 101:25, is met by frame and by work in 3 of 3 runs shipped, and by work and by must-not-conclude in 2 of 3 each recut.
- *On brief 030* each of its seven planted lines is flagged by a score other than flow's in 3 of 3 runs in both arrangements. Shipped, infantilization flags all seven and faults five. Recut, shouted flags 3, 6, 11 and 13, total flags 7, and explained-to flags 4 and 15. Of the nine plain lines the shipped arrangement flags one in every run (14, under lowered-standing) and two others in some; the recut flags one, in one run.
- *On the essays* 015:10 and 015:11 are met by height in 3 of 3 runs both ways.

Three runs a cell, one author's texts, and two briefs written for the lab.

### Test 13: one module for a text read to size up its author

Written on 29 November 2026 before its calls. The owner's answer to the recut above was that must-not-conclude is a score dressed as a module, made as #277 says the others were, one module for each need; and that a new need should change the shape of an existing module and not add one. Tests 6, 9, 10 and 12 do not answer him. Each stapled two finished questions together, their criteria pasted word for word, and none was a module written as one question.

`candidates/author/author.md` is that module: one statement of what the caller says about the author and the reader, then five scores, each asking what the sentence does to the picture the reader forms of the author. They are the present must-not-conclude, frame, learning-path, work and level, in that order. Level is last because in flow the later scores kept more of their flags than the earlier ones, and in test 6 it was first and fell. The columns keep their present names so the record's objections can be counted. Height stays outside it, since an essay loads height and none of these.

- **Texts and runs.** CVs 101, 102 and 104, four runs, against the five modules alone: 12 calls, and 8 for frame alone on 102 and 104, which had no sealed runs.
- **The rule** is the second rule, with the reading fixed for tests 7 to 12. The module is supported if no score fails. A score that fails is reworded inside the module, at most twice, on 101 and 102, with 104 held out for the last wording.

### Tests 14 and 15: a principle for the cut, and two predictions it makes

Written on 29 November 2026 before their calls, after test 13 was judged. Test 13 fails: asked as five scores of one question, level meets none of its objections at 101:16 to 23 in any run, frame's flags a run fall from 18.0 to 7.5, and must-not-conclude's rise. It was also made the wrong way, five scores in one module because five existed. The owner then changed the task: find the cut that counters that habit, and prove of any decision shaped like it that it is not one, or reshape it.

**The principle tried.** A module is one act of attention: one standard the reader holds against each sentence. Its scores are the kinds of finding that one act yields. Flow is one act, reading for sense, and its nine scores are kinds of stumble; faults is one act, listening to the speaker, and its scores are kinds of lost trust. Two scores that need different standards held are two acts, and the tests so far agree: level holds whom the author is to be taken for, must-not-conclude holds a list of conclusions, work holds what the reader came for, and each pairing of them lost something (tests 6, 9, 10, 12, 13).

**What it predicts, which no test has tried.**

- *Test 14.* Level and frame hold the same standard, whom the author is to be taken for, and find two things against it: lower than that, or other than that. So they can share a module, `candidates/standing/standing.md`, without level falling. CVs 101, 102 and 104 against each alone: 12 calls.
- *Test 15.* Height, lowered-standing and learning-path are one act, hearing where the teller stands toward what they know. The record already shows them hearing the same objections in their own terms. So they can share a module, `candidates/footing/footing.md`. Essays 001, 004, 015 and 016 and the three CVs, against height alone, faults' lowered-standing and learning-path alone: 28 calls and 6 control runs of height on the CVs. On an essay learning-path is no fault by the owner's ruling, so there its column would be asked and not shown; what it raises on the essays is reported.

- *Test 16, added before its calls.* Level and work both judge what the author chose to tell: against the standing claimed, and against what the reader came for. If that is one act they can share `candidates/chosen/chosen.md`. If level's standard is the standing alone, it shares with frame (test 14) and not with work. CVs 101, 102 and 104: 12 calls.
- *Test 17, added before its calls.* Height's and learning-path's recorded objections lie mostly outside the texts of test 15: in the owner's two spoken examples of a CV line told wrongly (CV 103) and in the whole chapter at three commits, which also holds the stories he kept. The footing question is run there against height alone and learning-path alone, neither of which has a sealed run on these texts: 16 calls and 32 control runs. On the chapter learning-path alone is expected to score the kept stories, as the first lab found; what matters is whether height, asked beside it, still leaves them alone and still meets its own objections.

**Decided before running.** The second rule. The principle is refuted for a pair if a score of it fails: if level fails beside frame, level stands alone on the evidence of five attempts, and the principle does not explain why. It is supported for a pair if no score fails.

### Tests 16 to 20 read by the owner's three axes

Written on 29 November 2026 while the calls of tests 16 and 17 were being made and before either was judged, and before any call of tests 18 to 20.

Tests 14 and 15 are judged. Level and frame as one question: level stands (objections met 5.75 alone, 5.50 together) and no score fails. Height, lowered-standing and learning-path as one question: height fails (flags a run 4.00 to 1.50 on the essays, 015:11 from 4 runs of four to 2), while lowered-standing and learning-path are unchanged. So "one standard held" predicted one grouping and not the other.

The owner's own account of 21 November gives three axes above the sentence: where the teller stands, narration, and what is selected. The session that built the modules sorted them under those axes (height and level under the first, learning-path under the second, work and must-not-conclude under the third) and then built one module for each need; #277 records that no module per axis was drawn or run. Frame, built later, is a matter of who the teller is, the first axis. The owner also warned then against a check that mixes where the teller stands with storytelling.

Read by those axes, every sharing tried so far that stayed inside one axis held, and every one that crossed axes lost something:

| Test | Scores in one question | Axes | Result |
|---|---|---|---|
| 14 | level, frame | stance | no score fails |
| 6 | level, must-not-conclude | stance and selection | level falls |
| 12 | learning-path, work | narration and selection | both raise fewer flags |
| 15 | height, lowered-standing, learning-path | stance and narration | height fails |
| 13 | must-not-conclude, frame, learning-path, work, level | all three | level, frame and work fail |

That is five tests read after the fact. What the axes predict for the rest, fixed now:

- *Test 16,* level with work, crosses stance and selection: a score fails.
- *Test 17,* the footing question of test 15 on further texts, crosses stance and narration: height fails again.
- *Test 18,* height, level and frame as one question, `candidates/stance/stance.md`, on CVs 101, 102 and 104: inside stance, so no score fails. 12 calls.
- *Test 19,* work and must-not-conclude as one question, `candidates/selection/selection.md`, on the same CVs: inside selection, so no score fails. 12 calls.
- *Test 20,* height and lowered-standing as one question with no fact from the caller, `candidates/stance-plain/stance-plain.md`, which is what the stance question would be on an essay: inside stance, so no score fails. Essays 001, 004, 015 and 016, CV 103 and the chapter at three commits: 32 calls.

If these five come out as predicted, a module above the sentence is an axis: stance, narration, selection, each one question holding its scores. If a same-axis grouping fails, or a cross-axis one holds, the axes do not decide what can share a question, and that is reported as it falls.

### Test 21: two of flow's scores folded into their kin

Written on 29 November 2026 before its calls. Flow's nine scores were each added as one more kind of stumble, which is the same habit one level down. Test 7 took two of them out and found a reader about a tenth louder. Taking a score out is not the only way to have fewer: a need can be met by changing the shape of a score that exists. What a reader does when a sentence is hard to follow comes to fewer kinds than nine: a word whose referent cannot be found, a join that does not hold, a clash with what was said, a sentence that cannot be held in mind, a change of voice. Out-of-order is the first of these seen from the other side, a thing relied on that only comes later. Purpose-unclear is the second, a sentence that delivers no point where the join promised one.

`candidates/flow-merged/flow.md` asks seven scores, with those two written into unanchored-reference and missing-link as a second clause each, and nothing else changed. Essays 001, 004, 015 and 016 and CVs 101, 102 and 104 against flow as shipped: 28 calls. Decided now: the fold is supported if no kept score fails by the second rule, counting the reading fixed for tests 7 to 12; the hiccup's share of runs is reported beside the 4 of 14 on record.

### Results of tests 13 to 21

251 further sealed calls on 29 November 2026, every reply complete and none reported not clean; with tests 7 to 12 that is 438 calls at $20.20 by the runner's ledger. Each sharing is judged by the second rule against the scores asked alone, four runs a side.

| Test | Scores in one question | Verdict | What moved |
|---|---|---|---|
| 13 | must-not-conclude, frame, learning-path, work, level | fails | level's objections met 5.75 to 1.50; frame's flags a run 18.0 to 7.5; work's 4.0 to 2.5; must-not-conclude's rise, 10.0 to 13.0 |
| 14 | level, frame | no score fails | level's objections met 5.75 to 5.50 |
| 15 | height, lowered-standing, learning-path | height fails | height's flags a run 4.00 to 1.50 on the essays, objections 2.25 to 1.50; the other two unchanged |
| 16 | level, work | both fail | level's objections 5.75 to 3.75; work's flags a run 4.00 to 2.50 |
| 17 | test 15's question on CV 103 and the chapter | undecided | height's flags a run 9.25 to 6.25, a fall of 32%, its objections unchanged; learning-path's 38.25 to 29.75 |
| 18 | height, level, frame | height and level fail | level's flags a run 16.25 to 9.00, objections 5.75 to 4.25 |
| 19 | work, must-not-conclude | work fails | work's flags a run 4.00 to 0.50; must-not-conclude's objections 3.50 to 2.75 |
| 20 | height, lowered-standing | height fails | height's flags a run 4.00 to 2.00 on the essays and 9.25 to 3.50 on CV 103 and the chapter; lowered-standing unchanged |
| 21 | flow with out-of-order and purpose-unclear folded into their kin | fails by the rule | the same three objections' shares as in test 7 |

**The two principles tried did not predict the results.** "One standard held against each sentence" expected tests 14 and 15 to hold and test 15 failed. The owner's three axes expected tests 16 and 17 to fail and tests 18, 19 and 20 to hold: 16 failed, 17 did not, and all three of the others failed. No principle for which scores can share a question is claimed.

**Test 14 over eight runs a side.** Level alone is the steadiest thing measured here: its objections are scored in 47 of 55 run-lines, 23 of 28 in its first four runs and 24 of 27 in its later ones. Asked with frame it scores them in 40 of 56, and raises 11.9 flags a run over the three CVs where alone it raises 16.4. Frame's flags a run are 18.6 alone and 20.4 with level. So the one sharing that passed costs level about a sixth of what it hears.

**So every sharing of scores above the sentence lost something.** Eleven designs were tried in tests 6, 9, 10 and 12 to 20: pairs, triples, all five, and one score's question as a sentence of another's fact. Each lowered a score against the same score asked alone, by a sixth (level with frame) to all of it (level as a sentence). The scores that lose are level, height and work; must-not-conclude, learning-path and lowered-standing hold or rise in company. These are the questions as they are worded, each tuned alone. Flow's nine scores and faults' five were written together and are heard together, so a question written and tuned as a whole for several of these scores is not ruled out. None was tried, and level's objections lie on two versions of one CV, so none holding them can be held out.

**Flow against itself.** The second rule's yardstick is the spread inside four control runs, and for an objection met in a few runs it is too small. Flow as shipped has eight sealed runs on 001 and seven on CV 101. Its first four against its later ones show the same movements as either seven-score flow against it:

- the hiccup, 001:19,20, by forgotten-beat: 2 of 4, then 0 of 4;
- 001:11 by register-shift: 3 of 4, then 1 of 4;
- 101:23 by long-dependency: 4 of 4, then 2 of 3.

Counting an objection as heard when any of the seven kept scores flags it, the sums over the two texts are 6.25 and 5.00 for the control's two halves, 6.50 for flow asking seven and 4.50 for the fold. So tests 7 and 21 do not show a seven-score flow hearing fewer objections than the nine-score one. One difference does stand out. The deliberate deferral, 004:14, a line the author kept, is scored by forgotten-beat in 4 of 11 runs of the two seven-score flows (1 of 4, 1 of 4, and 2 of 3 asked in turns) and in 0 of 10 sealed runs of flow as shipped. The first lab found the same of every change to flow it tried. Folding or dropping the two scores therefore needs forgotten-beat worded and tuned again against that line, and is not proposed.

The hiccup itself is scored by forgotten-beat in 2 of 14 sealed runs of flow as shipped, separate and in turns, and in 0 of 15 of the seven-score flows.

**In turns.** Three more arrangements were asked a turn each on the three CVs, three runs a text, with the essays and the two briefs for the fold; with those above, 506 turns at $20.14. Three replies of 497 slipped in form.

| Arrangement on the CVs | Turns | Objections scored, summed shares of runs | Kept lines scored |
|---|---|---|---|
| shipped | 8 | 9.33 of 10 | 4.75 of 9 |
| faults with shouted, frame's question in must-not-conclude's fact | 7 | 9.67 | 4.67 |
| the same with the folded flow | 7 | 10.00 | 4.33 |
| faults with shouted, level and frame as one turn | 7 | 9.00 | 3.33 |

In every arrangement level meets 101:16 to 23 in 3 of 3 runs. On the essays the folded flow scores 5.00 of 13 kept lines where the shipped one scores 4.00, the deferral among them.

### Test 22: one question written as a whole

Written on 29 November 2026 before its calls. Tests 6 and 9 to 20 joined questions that had each been written and tuned alone, and every one lost something. That is what one-need-one-module would predict of its own products, so those tests cannot prove that each score needs a question of its own. The test that can is a question written as a whole for a space and tuned as one, which is how flow and faults were made.

What the stored runs say about the losses, asked first. At a cut-off of 3 the shared questions meet as many of the objections written for a score as the score alone meets at 4, or more, but raise more flags: level beside must-not-conclude meets 6.75 of 7 at 3 where alone it meets 5.75 at 4, with 32.8 flags a run against 16.2 and 2.25 kept lines scored against 1.00; level beside work at 3 meets 5.50 with 15.0 flags and 1.50 kept lines, close to level alone. At 4 a shared question's objections and flags fall together, so the share of its flags that are objections does not fall. So sharing moves the level of a score by between half a point and a point and a half, more with more company, and does not make the reader a worse judge. A whole number cut-off cannot take back half a point; wording can.

Work's fall in tests 12, 16 and 19 is a fall in flags a run only. Work alone meets its one objection of strength, 101:25, in none of its four runs here, and beside level in 2 of 4.

**The question.** Impression, for a text read to size up its author: level and unwanted as two scores of one question, the brief stated once, frame's question a clause of unwanted. Two wordings to start, `candidates/whole-1/impression.md` and `candidates/whole-2/impression.md`. Both tell the reader to give each score what it would have if it were the only thing asked; the second also asks for the text to be gone through once for each. A third wording may follow, and no more, the first lab's limit.

**Tuning and judging.** Tuned on CVs 101 and 102, four runs a wording a text. A wording passes tuning if level's seven objections there are scored in at least 80% of run-lines (alone: 85% over eight runs, 82% and 89% in its two halves), must-not-conclude's four in at least 75% (alone: 3.00 of 4), and no kept line of either is scored more than alone. The wording that passes, or the best of three, is then frozen and run on CV 104, which was not tuned on and holds lines the author kept or shaped, and four more times on 101 and 102, since a wording picked on four runs is flattered by them.

**Tuning, first two wordings** (16 calls). Neither passes. Level's seven objections on 101 and 102 are scored in 15 of 28 run-lines by the first wording and 11 of 28 by the second, against 47 of 55 alone and 16 of 28 for the stapled pair of test 6. Its raw scores show where: at the objections it scores 4 and 5 alone it scores 3 in company, and the two it scores 5 to 7 alone are untouched. Must-not-conclude's objections are scored in 10 and 12 of 16 run-lines, against 12 of 16 alone, and the second wording scores a kept line of 102 in 3 runs of 4.

**The third wording,** written before its calls: `candidates/whole-3/impression.md`, the first wording with two changes aimed at that middle range. Level's criterion tells the reader to count every reader who would notice the fault, however sound the line is otherwise; and the reason is given for each offence that scores 4 or more, since one reason a row may be what makes a reader settle on one offence. It is the last wording allowed.

**Test 23, written before its calls: selection as a whole question.** `candidates/whole-selection/selection.md` asks learning-path and work in the manner of the third wording above, one wording only, eight runs on each of the three CVs, against each alone over eight runs. Then the arrangement in which every module is one question, `cv-whole` in `scripts/turns.py`: flow, faults with shouted, height, impression in the third wording, selection, five turns, three runs a CV, against the shipped eight turns.

Beside it, four more runs each of height alone on its eight texts, and of work alone, learning-path alone and test 12's pair on the three CVs, so each loss can be set beside the same question's own split.

### Results of tests 22 and 23

128 sealed calls; with every test from 7 on, 566 calls at $25.45 by the runner's ledger.

**Each loss beside the same question's own split.** Four more runs alone of height and work, and level's eight.

| Score, on its recorded objections | Alone, first four runs | Alone, later runs | In company |
|---|---|---|---|
| level, 7 objections on CVs 101 and 102 | 23 of 28 run-lines | 24 of 27 | with frame 40 of 56; with must-not-conclude 16 of 28; with work 15 of 28; with height and frame 17 of 28; one of five 6 of 28 |
| height, 3 objections on the essays | 8 of 12 | 8 of 12 | with lowered-standing 6 of 12; with that and learning-path 6 of 12; flags a run 4.0 and 4.5 alone, 2.0 and 1.5 in company |
| work, 1 objection on CV 101 | 0 of 4, 4.0 flags a run | 1 of 4, 2.5 flags a run | with learning-path 0 of 4 and 2.2; with level 2 of 4 and 2.5; with must-not-conclude 0 of 4 and 0.5; one of five 2 of 4 and 2.5 |

Level's and height's losses are beyond what the scores show against themselves. Work's are not, but for the one beside must-not-conclude: its verdicts in tests 12, 13 and 16 rested on flags a run, which work alone moves as far between its own two sets of runs.

**Test 22: impression written as a whole.** Three wordings, the limit, tuned on CVs 101 and 102.

| Question | Level's 7 objections, run-lines scored | Must-not-conclude's 4 | Kept lines of either scored |
|---|---|---|---|
| each alone | 47 of 55, 85% | 12 of 16 | none |
| the stapled pair of test 6 | 16 of 28, 57% | 11 of 16 | 1 of 64 |
| first wording, four runs | 15 of 28, 54% | 10 of 16 | 1 of 64 |
| second wording, four runs | 11 of 28, 39% | 12 of 16 | 4 of 64 |
| third wording, four tuning runs | 18 of 28, 64% | 12 of 16 | none |
| third wording, frozen, all eight runs | 40 of 56, 71% | 24 of 32 | none |

No wording reaches the 80% set for tuning. The third, frozen, scores level's objections in 22 of 28 run-lines in its four later runs. Counting an objection met when more than half its runs score it, level alone meets six of the seven and the third wording five; the one it loses, 101:16,17, is scored in exactly 4 of 8. On CV 104, held out, level flags the same sentences in most runs as alone, the line the author shaped among them (3 of 4 runs, against 8 of 8), and unwanted adds two sentences to must-not-conclude's two, frame's clause at work.

So on level a question written as a whole closes about half the distance between test 6's pair and level alone; it costs must-not-conclude nothing and scores no line the author kept. Asking each score above the sentence alone is therefore not proven necessary. What a whole question costs level is about a sixth of its objections' run-lines, below what level alone shows against itself (82% and 89%), and measured on the CVs the wording was tuned on. Read at a cut-off of 3, the third wording scores 54 of the 56 run-lines, with kept lines scored in 9 of 68 against level alone's 8 of 68 at 4, and 29.8 flags a run against 16.4.

**Test 23: selection written as a whole.** One wording, eight runs a CV. Work's recorded flags are scored exactly as work alone scores them (101:40 and 101:51,52 in 8 of 8, 101:25 in 1 of 8), with 3.12 flags a run against 3.25 and the same one kept line in one run of 64. Learning-path's are scored in 8 of 8 at 104:21–23, as alone, and in 3 of 8 at 102:24,25, against 5 of 8; its other five in none. The stapled pair of test 12 had work's two at 6 of 8.

**A module as a question, asked in turns.** `cv-whole` in `scripts/turns.py` asks five questions of one sealed reader on a CV: flow, faults with shouted, height, impression in its third wording, selection as a whole. Three runs on each of CVs 101, 102 and 104, against the shipped eight turns; with every arrangement above, 551 turns at $22.52.

| Arrangement | Turns | Objections scored by some score, summed shares of runs | Kept lines scored | Flags a run | Cost of a run |
|---|---|---|---|---|---|
| shipped | 8 | 9.33 of 10 | 4.75 of 9 | 129.0 | $0.29 |
| five modules, each one question | 5 | 9.67 of 10 | 4.33 of 9 | 105.7 | $0.26 |

On CV 101 level meets 16,17 and 18,19 in 2 of 3 runs against 3 of 3 shipped, 101:9 in 2 of 3 against 1 of 3, and the rest in 3 of 3 both ways. Unwanted meets 3, 12 and 24 in 3 of 3, as shipped, and work 25, 40 and 51,52, where shipped 51,52 is 2 of 3.

**What tests 6 to 23 come to.** Pasting questions each tuned alone costs level a sixth (beside frame) to three quarters (one of five) of its objections' run-lines, and height a quarter. Writing the question as a whole costs level about a sixth, learning-path one flag's share (5 of 8 runs to 3), and must-not-conclude and work nothing. Three scores and five in one question cost more than two; none of those was written as a whole. So a module above the sentence can be one question holding two scores. Each score added to a question moves the others' level, by half a point to a point and a half when wordings are pasted and a third of a point in the third whole wording, so a module's recorded objections are to be run again whenever its question changes.

### After the release: level inside impression

Written on 30 November 2026 before its calls. The acceptance run of the released files (`cv-released`, two runs a CV) met 8.00 of 10 objections a run against 9.67 for the same prompts recorded earlier, the whole loss on level's objections on CV 101. Level inside impression had already scored its objections in 71% of run-lines against 85% asked alone, below level's own spread (82% and 89%).

`cv-fix` asks impression's two scores as two questions: level in the wording it had before the release, and unwanted as must-not-conclude carrying frame's question, the form test 3 judged. Everything else is the released files. Same day, four runs a CV of `cv-fix` and of `cv-released`, and runs of `cv-shipped` brought to six, on CVs 101, 102 and 104. Decided now: if `cv-fix` meets level's objections on CV 101 in more runs than `cv-released`, by more than one run in four, and scores no more kept lines, the skill asks impression as two questions, under the module name and facts it has now.

**Result.** Same day, a turn each of one sealed reader. Level's six objections on CV 101, run-lines scored 4 or more:

| Arrangement | Runs on 101 | Level's objections | All scores, three CVs: objections of 10 | Kept lines of 9 |
|---|---|---|---|---|
| `cv-shipped`, the eight modules before the release | 6 | 32 of 36, 89% | 9.33 | 5.33 |
| `cv-released`, five modules as released | 3 of 4 asked | 10 of 18, 56% | 8.33 | 4.08 |
| `cv-fix`, impression asked as two questions | 4 | 19 of 24, 79% | 9.00 | 4.25 |
| `cv-fix-shipped`, the same from the files as they now ship | 3 | 16 of 18, 89% | 9.67 | 4.67 |

`cv-fix` meets level's objections in more runs than `cv-released` by more than one run in four. It scores kept lines at 4.25 against 4.08, which misses the rule's second condition as written by 0.17; `cv-released` itself ranges from 4.00 to 4.33 over its runs. The skill therefore asks impression as two questions, under the same module name, facts and cell: `skills/prose-stethoscope/impression.md` names `questions/level.md` and `questions/unwanted.md`. `cv-fix-shipped` asks those files; its unwanted question carries the label the module's score has, where `cv-fix` carried test 3's.

### Tests 24 and 25: an ask before its story, and a sentence that cannot be restated

Two faults the author objected to drew no flag from flow, and both are faults a reader meets at a sentence. The first is in an email to a professional the author had not written to for three years: its second paragraph gave the news and asked for a view on it, and the story that gives both their sense came after. The second is a sentence in a CV draft, patched until its author could not say what it meant, which the job-application method's restate module was written for and which the skill's page listed as unheard. The email and the CV draft are private, so results on them are counts.

Every run here used the skill's own reader, the `stethoscope-reader` agent on Opus, three runs an arm, launched by a helper session from the prompt files the skill's script writes. The runs are in `private/flow-loop-2026-11-30/`.

**Test 24: out of order, widened.** The criterion asked how likely the reader is "to be confused at this sentence because it relies on something the text only gives later". A reader who can follow every word is not confused, so the email's ask scored 4 or more in 3 of 9 runs (4, 4, 3; no row, 2, 0; 4, 3, 3). The criterion now asks how likely the reader is "to meet this sentence before they are ready for it, because it relies on something the text only gives later: a term, a fact, or the background that gives a piece of news, a conclusion or a request its sense".

| Text | Released wording | Widened wording |
|---|---|---|
| The email, at the ask | 4 or more in 3 of 9 runs | 4 or more in 12 of 12 runs, each reason naming an ask that comes before its grounds |
| The email as its author repaired it, at the ask, now last | no row in 3 runs | no row in 9 runs |
| 004, the deliberate deferral, forgotten-beat | 3, 3, 4 | 3, 3, 3 |
| 003, the repaired join, forgotten-beat | 0, no row, 2 | 2, 0, no row |
| Out-of-order flags elsewhere: the CV draft, 004, 001 | 3, 0 and 0 in three runs | 3, 1 and 1 |

Six of the twelve widened runs are of the wording shipped; the other six carried a second change, to long-dependency, that test 25 dropped. Flags a run on 003, 004, 006 and 010 lie within a flag of the released wording's; on 013 they are 9.3 against 6.3, none of the difference in out-of-order.

**Test 25: restate.** The patched sentence drew no row from the nine scores in three runs. As a clause of long-dependency, in two wordings, it scored 2, 2 and no row, then no row, 2 and 2: the readers named the fault and judged that most readers would get past it. The method's restate question, asked alone, had scored it 4, 4 and 4. Asked as a second question after the nine, in the session the nine opened, it scored 4, 4 and 5, and again 4, 4 and 5 in whole sessions with faults and footing asked after it. So flow asks restate as a further question, as impression asks level and unwanted, and its wording is the method's.

- Restate raises 1.0 to 2.3 flags a run on 001 and 4.7 to 7.0 on the CV draft. On 001 they fall on its two tangled sentences. The author has not judged the rest.
- A further question ahead of them leaves faults and footing as they were: faults raises 0.0, 1.7 and 5.0 flags a run on the email, 001 and the CV draft in sessions of the released skill, and 0.0, 1.7 and 5.3 with restate asked second; footing 0.0 and 0.0 on 001 and the CV draft, against 0.3 and 0.0.

**Not caught, and limits.**

- The forgotten beat of 001 is where it was: forgotten-beat scores the excuse 2, 3 and no row as released and 0, no row and 3 now, and missing-link scores the pillar sentence 2 or 3 in most runs. No wording of forgotten-beat was tried, since each one tried in the first lab traded this catch against the deferral of 004.
- Three faults of order in the author's essay chapters draw no flag, before or after: a chapter that opens on a scene (013), a sentence that leads with the outcome (006), and an example begun without being marked as one (010).
- One email and one CV draft, three runs an arm. One prompt run in two batches of three gave 14.0 and 8.7 flags a run on the CV draft, so a difference of that size between arms is not a finding.
- Restate was tried as the second turn and not later. Flow's other recorded expectations, on CVs 101 to 104 and the lab's texts 005 to 031, were not run again.
- A judge asked whether a person wrote the email (`this-guy-aint human`, three runs) believed it each time and named no fault of order.

### Test 26: glib widened to a capping phrase with no verb

Written on 11 December 2026 before any run. The owner's CV draft holds a sentence that states a thing and then caps it with a verbless phrase joined by "and", which he counts as sage-speak. Glib scored it 0 in every run: its wording asks for two full clauses. `candidates/faults-glib-capped/faults.md` adds one clause to glib: a statement capped by a phrase joined with "and" or "so" that has no verb of its own. Nothing else in faults changes.

- **Reader.** The skill's own `stethoscope-reader` subagent on Opus, faults asked in its own turn, three runs an arm a text.
- **Texts.** The CV draft (`private/flow-loop-2026-11-30/texts/cv0922.md`, target: glib flags the sentence); the texts carrying glib's rulings (015, 016, 017, 019, 021 to 026); and those carrying total's (013, 017).
- **Arms.** Faults as shipped, and the candidate.
- **Decided before running.** The candidate replaces faults as shipped if glib flags the target in 2 of 3 runs or more, glib keeps each of the owner's sage-speak rulings it meets now, it flags no line he kept that it leaves alone now, and total meets as many of his recorded totals as now, counted over the runs by the lab's judge.

### Faults met in the runner and the records

- **`arrange.py` judges a reply complete by "END" alone** (`one()`, `ok = "END" in res["result"]`). A reply in another form that ends with END is kept as a complete run, and `parse` reads no row from it.
  - The single-pass lab's `private/runs-clean/own102__separate__level__clean__r2.json` is such a reply: a Markdown table. The runner's log shows it as `rows=0`.
  - Every table built from that folder counts it as a level run on 102 with no flag. Here it was set aside, and a rerun took its place.
  - A check that a reply holding row-like lines yields rows would catch it.
- **`arrange.parse` drops a row whose count of scores is wrong,** and the run stays complete: one fourth flow control on 004 gave ten scores for nine. The only trace is `misfit=` in the runner's line. Here the call was rerun; its slipped reply is kept beside it as `*.json.slip`.
- **The runner notes' list of slips** (a comma for a TAB, END left out) misses the two above.
- **The second rule's yardstick is zero wherever the control never raises a measure,** so a single run of the candidate there fails it. Test 5's two failures under the second rule rest only on that.

## What was wrong in the records

- `overlap.py` counts as a CV check every unit that holds the ten modules twice, 657, whether or not each call completed; the request for this lab called them complete. 14 of the 657 hold a failed call (8) or were read wholly by Sonnet (6). The flag index above is unchanged at two decimals once they are dropped.
- Texts 021 to 023 are two different sets: the public lab's constructed glib texts, and the private root's whole chapter at three commits. Anything that pools runs by text number alone mixes them.
- Text 030's flags carry `[owner]` inside their labels, but the lines were written for the lab to fit the author's rules, knowing the expectation. As a strength that overstates them, so here they count as constructed.
- The public lab's flags carry no strength but text 030's, so `tally.py` reports them as unmarked, though most give the author's own objection.
- Text 102 holds a flag for `supposition`, a module the reader-stumble-scores lab named and did not build, and several quiets name `supposition` and `unpaid`, which no module asks. Those parts can be judged only by the scores that did run.
- The flag that founded the lab, the hiccup, is met in exactly half the runs under the shipped flow format and the current readers, so by the lab's own rule it is not met. SKILL.md ("What it does not hear") says a forgotten beat sits on the cut-off of 4 in a single run; the record shows the hiccup falls just short of being met.

## Limits

- **One author's CVs.** Every CV check in the corpus is of his CVs, read under the HIRE method's facts. The matrix, the families and the share of flags are about how readers hear his CVs.
- **What essays and briefs can claim.** For essays the evidence is 19 lab texts (1,389 sentences; flow on 273, height on 1,084). It is enough to show the CV families come apart, and too little to draw an essay matrix of its own. For briefs it is two constructed texts and one real brief. So the conclusion cannot say what the readers tell apart in an essay or a brief, only that it differs from a CV.
- **The record is small and unevenly run.** 45 strong flags, many of them on four texts (001, 013, 015, 101). Restate and grain were never run on it, frame only on texts made for it, and infantilization on one real brief whose expectations are not in a text file.
- **Reasons were read by one session**, the one that wrote this page; its reading is in `private/reason-reading.md`. The split between a score that hears an objection and one that fires at the same line for another fault is that reading.
- **Readers changed.** The cells were made over two weeks with readers that received a start-up text. The sealed and skill-reader runs were made on one day without it. On the flags at half the readers disagree (`--only clean`, `--only agent`, `--primed-only`):
  - The hiccup is met by the sealed reader (2 of 3 runs) and not by the primed cells (1 of 3).
  - CV 101's sentence 25 is met for work by the primed cells (4 and 4) and by neither of the others.
  - On CV 101 the skill's own reader meets all four of level's `owner` flags, and the sealed reader two.

  The skill's own reader ran only on CV 101 among these texts, which is why every test above names it.
- **Facts.** Must-not-conclude, level, frame and work hear what their facts say, and the corpus's facts are the job-application method's.

## Running

```
python3 -I scripts/dimensions.py [--boot N] [--perm N] [--centred | --kinds | --flags]
python3 -I scripts/scores.py --root cv=<CV root> --root essay=<essay root> --sealed <sealed> [--keep <score>,...]
python3 -I scripts/expectations.py --root cv=<CV root> --root essay=<essay root> --sealed <sealed> [--near] [--primed-only | --only clean|agent] [--labels]
python3 -I scripts/essays.py --root cv=<CV root> --root essay=<essay root> --sealed <sealed>
python3 -I scripts/candidates.py build|judge --root cv=<CV root> --root essay=<essay root> [--test N]
```

`<sealed>` is `../2026-11-single-pass-versus-multipass/private`.

`candidates.py build` writes the material files of the tests with new reader calls into `private/calls/materials`, for `arrange.py --mode clean --out private/calls/runs`; `judge` prints their results.

`dimensions.py` reads the corpus archive in place and prints part 1. `scores.py` prints part 3, the briefs and the rates by kind of text, and with `--keep` the share of flags a set raises. The twelve above are `forgotten-beat,unanchored-reference,missing-link,total,defensive,glib,height,level,must-not-conclude,learning-path,work,infantilization`. `expectations.py` prints part 2: coverage, every expectation with the scores that fire there and their chance, each score's record, and the smallest covers. `--labels` adds the expectations' labels, which quote private texts; use it only into `private/`. `essays.py` prints the essay and brief pairs. `common.py` reads the archive and keeps scores only. A CV root and an essay root are the private folders the reader-stumble-scores lab reads through `--root`; their location is not part of this record. Without them, `expectations.py` and `scores.py` run on the public texts alone.
