# A Genre Definition of the CV, given to the writer as knowledge

A special round, run on 18 December 2026 and filed by date. It becomes a numbered round on the owner's word, if the judges can later be made to see the faults it measures. No judge ranked anything in it. Paths starting `genre-definition-2026-12-18/` are in the outside folder, `/var/local/aesop/career-hire`; `variants/` is beside this log.

## The problem

CVs written under HIRE depart from the form other people's CVs share. Against 50 comparison CVs that use bullets, with a median bullet of 17.5 words, the method's first drafts have bullets of 33 to 85 words, most of them more than one sentence, and name the candidate in the first or the third person where the comparison CVs leave the subject unstated. An example CV given to the writer did not move the form, and naming one fault removed that fault only.

The owner's direction: describe the CV as a genre and give the description to the writer as knowledge, before any instruction or reader module is written. The faults without such a description are known. What the round asks is which of them a first draft loses, and whether a new kind appears. A fault that remains is read one of two ways: the description as prompt does not prevent it, or the description's wording is off from what was meant.

## The version

The version was two files: `genre-definition-cv.md`, and `hire-methodology.md` with one sentence added at the head of R saying where that file is. Both are in this repository's history at commit `fda20c75`, and the Definition as tested stands in `methods/g2` of the outside folder. The Definition states how a CV is read, its parts, the bullet, voice, how a CV argues, and length and layout, each with how common the feature is and what it does for a reader. Its figures for senior CVs were counted on the candidate's 92 comparison CVs.

Each version was read alone by a fresh agent on the writer's model, asked whether the document is more likely knowledge sharing or writing instruction. Both versions drew the answer knowledge sharing. Version 2 differs from version 1 by a cold reader's corrections and by one figure, below.

## What counted

Fixed before any CV was written (`genre-definition-2026-12-18/LINES.md`): the form counts of the earlier study of first drafts, each set beside the comparison CVs' 10th to 90th percentile. No CV was written without the Definition, since the faults had appeared in every earlier test; the existing CVs are the baseline. Each run was four first drafts by a single writer with the judges skipped.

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
| No method, no Definition (earlier probes) | leadership, technical | 22, 13 | 38 *, 44 * | 55% *, 69% * | 1.12 *, 1.79 * |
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
