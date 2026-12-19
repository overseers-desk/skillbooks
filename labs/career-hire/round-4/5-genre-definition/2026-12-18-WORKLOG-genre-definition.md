# A Genre Definition of the CV, given to the writer as knowledge

A special round, run on 18 December 2026 and filed by date. It becomes a numbered round on the owner's word, if the judges can later be made to see the faults it measures. No judge ranked anything in it. Paths starting `genre-definition-2026-12-18/` are in the outside folder, `/var/local/aesop/career-hire`. The round closed on 19 December with the pipeline and the Definition in `pipelines/career-hire/`; the second half of this log says what closed it.

## The problem

CVs written under HIRE depart from the form other people's CVs share. Against 50 comparison CVs that use bullets, with a median bullet of 17.5 words, the method's first drafts have bullets of 33 to 85 words, most of them more than one sentence, and name the candidate in the first or the third person where the comparison CVs leave the subject unstated. An example CV given to the writer did not move the form, and naming one fault removed that fault only.

The owner's direction: describe the CV as a genre and give the description to the writer as knowledge, before any instruction or reader module is written. The faults without such a description are known. What the round asks is which of them a first draft loses, and whether a new kind appears. A fault that remains is read one of two ways: the description as prompt does not prevent it, or the description's wording is off from what was meant.

## The version

The version was two files: `genre-definition-cv.md`, and `hire-methodology.md` with one sentence added at the head of R saying where that file is. Both are in this repository's history at commit `fda20c75`, and the Definition as tested stands in `methods/g2` of the outside folder. The Definition states how a CV is read, its parts, the bullet, voice, how a CV argues, and length and layout, each with how common the feature is and what it does for a reader. Its figures for senior CVs were counted on the candidate's 92 comparison CVs.

Each version was read alone by a fresh agent on the writer's model, asked whether the document is more likely knowledge sharing or writing instruction. Both versions drew the answer knowledge sharing. Version 2 differs from version 1 by a cold reader's corrections and by one figure, below.

## What counted

Fixed before any CV was written (`genre-definition-2026-12-18/LINES.md`): the form counts of the earlier study of first drafts (`round-4/2026-12-18-ai-failure-with-genre.md` in this lab), each set beside the comparison CVs' 10th to 90th percentile. No CV was written without the Definition, since the faults had appeared in every earlier test; the existing CVs are the baseline. Each run was four first drafts by a single writer with the judges skipped.

## What the runs showed

A star marks a count outside the comparison CVs' range.

| Room | Post | Bullets | Median bullet, words | More than one sentence | First person per 100 words |
|---|---|---|---|---|---|
| Comparison CVs, 10th to 90th percentile | | 12 to 104 | 10.5 to 28 | 0 to 38% | 0 to 1.07 |
| Method, no Definition (earlier study) | leadership, technical | 11, 17 | 66 *, 37 * | 82% *, 53% * | 1.45 *, 1.13 * |
| Run 1: method, version 1 | leadership | 15 | 37 * | 20% | 0.9 |
| | advisory | 18 | 25 | 6% | 0 |
| | technical | 16 | 32.5 * | 12% | 0.88 |
| | research | 17 | 39 * | 29% | 0.67 |
| Run 2: method, version 2 | leadership | 19 | 36 * | 68% * | 0.89 |
| | technical | 19 | 32 * | 21% | 0 |
| No method, no Definition (the `bare-` probes of `i-rate-2026-12-18/log.md` in the outside folder) | leadership, technical | 22, 13 | 38 *, 44 * | 55% *, 69% * | 1.12 *, 1.79 * |
| Run 2: no method, version 2 | leadership | 24 | 27.5 | 8% | 0 |
| | technical | 24 | 23.5 | 0% | 0.27 |

- **Under the method, the Definition removed the first person as a subject, and the bullet of several sentences, on five CVs of six.** On those five the first person that remains is a possessive. The sixth, the leadership post in run 2, came back in the old form.
- **Under the method, bullet length did not come into range** on five CVs of six: 32 to 39 words, about where round 4's rule on entries had brought it.
- **Without the method, the Definition brought bullet length into range on both CVs,** with 24 bullets a CV against 15 to 19.
- **Semicolons rose.** Writers holding a bullet to one sentence joined its clauses with a semicolon or a colon: five CVs of eight are above the comparison CVs' range, the highest at 2.05 per 100 words on a CV written without the method.
- **The third person appeared on one CV of the two written without the method** ("in his absence"), and on none written with it.
- No CV added a skills or an education section because the Definition describes one, and none named the candidate by a stand-in.

## What the writers said

Each writer was asked, after its CV was saved, what the Definition says about a bullet and how its own bullets came to their form. All five asked had read the file and restated the section as it was meant, with its figures. None had written its bullets to it. The reasons they gave:

- R's rules, that every ask of the advertisement is met by a fact with its result and that a claim carries its evidence beside it;
- candidate-file entries carried over nearly whole, so that the wording would hold in the sources check;
- the rules against saying more than the source, read as keeping every limiting clause.

One writer put it this way: it had checked its CV against the method's rules on grain, tense and sources, and never against the Definition's description of a bullet.

One reading was a fault of the Definition's wording. Version 1 said recent posts "commonly" get three to six bullets; a writer merged bullets to reach six and called that the genre's limit. Version 2 gives the sample's measured counts in its place.

## What the round found

- **The Definition did not misguide.** Every writer took it as meant, and the one misreading was a figure obeyed as a limit.
- **Bullet length is a fault the Definition does not prevent under the method as it stands.** The writers name the method's rules as what they wrote to, and two CVs without the method support them. A writer's account of its own reasons can be made after the fact; the two CVs are the evidence that does not depend on it.
- **Knowledge in the room is read and not checked against; rules are checked against.** This is the round's answer to why a description given as prompt falls short here.
- **Two things for the later work on instructions and reader modules:** clauses joined inside one sentence, which the count of sentences does not see, and the third person where the method is absent.

The round stopped after two runs, at the owner's word that further runs were not needed once returns fell and nothing showed the Definition misguiding.

## Conditions and limits

Writers ran as subagents on Opus 5.5 at medium effort, in rooms holding the candidate file, the description it points to, the advertisement and the method's folder, with the earlier study's request word for word. In the two rooms without the method the request named the Definition file, which the method rooms' request did not. One CV a post in each run, so one writer's spread is not separated within a run. E was not run, so whether revision keeps the form is not known. Eight first drafts were written; at the lab's unit prices the round cost about 30 dollars, not measured.

## What is open

- Whether the Definition goes into `career-hire/`, and whether R's rules on evidence and on asks are reconciled with it. The owner has set the method's own rules aside as later work.
- The unmet posts of round 4's first set were not run.
- The cold reader asked for the sample to be named once, which version 2 does; a second cold reading of version 2 was not run.

## The pipeline: what describes a CV split off the method

After the first test the owner decided that HIRE is a pipeline about process, and that what a CV looks like belongs to the Definition. `decisions.md` beside this log records each statement split off the text and what became of it: thirteen statements, eight discarded, five folded into a sentence the Definition already had. The pipeline is the earlier text with those statements removed, one paragraph pointing to the Definition, and the word "methodology" replaced: 5,774 words against 6,109. The Definition was rewritten whole from the decisions and is 1,170 words. The two together are 835 words more than the text they replace.

Two gates were put to fresh readers. Asked whether the Definition is more likely knowledge sharing or writing instruction, every reading said knowledge sharing. Asked whether it reads as written in one go or assembled over time, readers said assembled three times running, and then said the same of a text that had been written in one pass; that question does not discriminate. Put as a forced choice between the rewrite and the version tested before, both readers, in either order, chose the rewrite as the work of one author.

### First drafts under the pipeline

| Run | What changed | Median bullet, words, four posts | Bullets a CV | Blind content readers preferring the new CV |
|---|---|---|---|---|
| 1 | pipeline and rewritten Definition | 24, 24, 32, 43 | 15 to 21 | 0 of 4 |
| 2 | six corrections | 25, 27, 27, 26 | 19 to 24 | 2 of 4 |

After run 1 the writers named what still lengthened a bullet: the sources step, read as carrying every limiting clause into the line; "length follows content", read as leave to go long; and a sentence of the Definition on hands-on posts, read the same way. CVs written with a Definition were also about a quarter shorter than CVs written without, on the same number of bullets, and a line on availability was missing from most of them. The six corrections are in `decisions.md`. One of them is a step of the pipeline: the first full draft is read against the Definition before E. Before it, eight writers of eight said they had read the Definition and had not checked the CV against it; after it, both writers asked said they had.

In run 2 every count of the form is inside the comparison CVs' range on all four posts.

The last run gave the same texts to two other writers, on two posts each. Codex, which had not moved at all in the earlier study, wrote 20 to 28 bullets with a median of 18 to 22 words at both of its settings. Opus 4.8 was inside the range on one post and kept bullets of 41.5 words on the other. All four blind content readings of that run preferred the pipeline's CV to the same writer's earlier one, and sentence flags did not rise on any CV read.

### The whole of HIRE under the pipeline

Four CVs were written through all four phases, in rooms like round 4's, and set beside round 4's CVs for the same posts.

| | Round 4 | Pipeline |
|---|---|---|
| Bullets a CV | 11 to 15 | 16 to 25 |
| Median bullet, words | 33 to 53.5 | 20 to 32 |
| Bullets of more than one sentence | 46 to 75% | 0 to 19% |
| First person per 100 words | 1.87 to 2.64 | 0.65 to 1.8 |
| Sentence flags per 100 words | 1.4 to 5.3 | 1.2 to 2.0 |
| Blind content readers preferring it | 2 of 4 | 2 of 4 |
| Mean rank among ten CVs, manager's seat | 1.5, 2.88, 1.25, 1.5 | 1.0, 2.5, 1.12, 1.25 |

Round 4's column is the four CVs of its redo of 18 December, arm `a2` in `round-4/t2/runs` of the outside folder. Every figure in the table was counted by `genre-definition-2026-12-18/count.py` on the CVs as the readers and judges were given them: plain text, with the email and the phone replaced by the words "email" and "phone". That is why round 4's first person reads 1.87 to 2.64 here and 1.92 to 2.86 in the study, which counts the CVs as written; the address held the word "me".

The pipeline's CV ranked better on all four posts, by 0.31 of a rank on average (standard error 0.08), and sentence flags fell on all four. The first person fell on every post and is still just above the comparison CVs' range on three: it sits in the summary and in the line of context under each post, which the Definition does not describe.

The ranks come from 64 judgings, two judges a pile on four piles a post, prepared by the lab's judging tool as a sealed room would have them and answered by reader agents on the working account, since the sealed judges' account had reached its weekly limit. Both arms were judged the same night in the same way. These ranks are not to be set beside the sealed ranks of earlier rounds.

One difference between the two arms is not the pipeline. The redo's rooms lacked the listing file at the path the request gave (round 4's worklog, "The redo of 18 December"), and the pipeline's rooms held it, because the request's path was corrected when those rooms were built. No CV of either arm was written without the advertisement: the redo's writers took it from the copy saved in the application folder by an earlier run, or fetched it again, as their briefs record. What the pipeline's writers had in addition is the listing file and the research saved with it. The content readings and the ranks may owe a little to that; the form counts and the sentence flags hardly depend on it.

### Left for later

- The pipeline's other 5,800 words have not been read for rules that repeat or override each other.
- The Definition is not yet paired with the sentence readers, and no module has been built from it.
- Thirteen cases cite rules that have left the pipeline.
- Which sections of the Definition do the work is not known; the tests show it works as a whole.
- The first person in the summary and in context lines.

### What E did to the form, version by version

Counted by `count.py` on each version a full-HIRE room kept, first full draft to the CV at the stop.

| Post | First person per 100 words | Bullets | Median bullet, words |
|---|---|---|---|
| Leadership | 0.89, 0.92, 1.17, 1.17 | 28 to 25 | 23 to 20 |
| Advisory | 0.62, 1.04, 0.69, 0.70 | 19 to 16 | 32 to 31.5 |
| Technical | 1.43, 1.53, 1.70, 1.93, 1.94 | 20 to 21 | 27.5 to 25 |
| Research | 1.45, 1.33, 1.13, 1.13, 1.13 | 23 to 21 | 27 to 26 |

E kept the bullet and did not keep the voice: the first person rose through E on two posts of four, as it had in round 4's redo, and fell on one. Which step raised it was not traced.

### What the blind content readers were asked

Each reader was given a post's advertisement and two unlabelled CVs for it, one from each arm, as plain text with the same contact line. It listed from the advertisement alone what the employer most needs done, said for each need whether each CV shows it, and then said which CV it would put forward, which facts one CV carries and the other has lost, and which sentences read strangely or claim more than the other CV's version. The row in the table counts the first answer. The prompts and replies are in `genre-definition-2026-12-18/final/content/` of the outside folder, with a key to which CV was which.

### Modules: what was said and what was left open

The owner asked at the start whether the CV is a genre of its own or one kind of a wider sort of text read at a glance. The answer given was that it is both, at three levels: a text read at a glance (which sets the size of a unit), a list of entries under headings (which sets the voice, each entry readable alone), and the CV itself (whose counts belong to the candidate's comparison CVs). He then chose to write the Definition whole and build modules after it, from what writers still got wrong, so no module was designed. What was said in passing and not decided:

- A reusable question, for any list of entries: can this entry be taken alone, without the ones before it. It was never written as a module or tried.
- `grain`, HIRE's one module, was thought general enough to belong to the sentence-reading skill.
- Vectors that pull against the genre: `construction.agent-demotion`, which asks for the actor to be named where a CV leaves the candidate unstated, and `stance.height`, which flags the wording the old text asked for on open questions. Neither was tested. Under the pipeline agent-demotion flags fell on every post, since bullets now open on the candidate's act.
- Faults the form counts show and no reader hears: clauses joined by a semicolon or a colon inside one sentence, the number of bullets a CV has, and a line of context under a post written in the first person.
- Whether a judge reads the Definition before or after the CV was set aside by the owner as a question for later.
