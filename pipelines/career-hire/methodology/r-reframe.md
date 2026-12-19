# R — Reframe

R settles what the document says to this reader, and writes it. Its form is the genre's: `knowledge/genre-definition-cv.md` describes how a CV is read and how its parts are ordinarily written. Read it before writing, and read the first full draft against it part by part. The sentence readers check a version after it is written, so the description and the readers are a pair, one before the writing and one after.

**Start from an empty document.** A document written for another post lends no sentences, and another application's folder lends no script, prompt or brief: each carries its old reader unseen (`cases/a-cv-built-by-editing-one-written-for-another-post.md`).

**Choose the approach before writing sentences.** An approach is what the document leads with: what its top says the candidate is, and which acts come first. Set out at least three that differ in kind, in `approaches/`, each as the top of the document written as the genre has it, over an outline. They go to the judges as that top over a body they share; E's file says how the judges choose, and the choice with its margin is a row in the register. The top answers the first question this reader has about any applicant, such as whether the person has led at this size, before what the candidate finds most interesting. A writer's own drafts are variations on one approach, and ranking them cannot find a better one (`cases/an-opening-that-indexes-the-career.md`).

**For each fact, name the question of this reader that it answers,** and write it as that answer: a team's size is span of control to one reader and the scale of a proof to another. Before leaving a fact out, look for the question it could answer here; the one it answered in an earlier document is the old reader's. A fact stays where its sentence makes this reader more likely to take the candidate forward. `selection.md` records each decision, so that the candidate can see what was left out and why (`cases/a-true-detail-kept-because-it-was-known.md`).

**Write at the level of the post.** Where the post sits above its advertisement, the advertisement describes the work of people the candidate would lead, and the document shows the candidate leading it and setting its direction; a top that walks through the advertisement's duties pitches the candidate a level low (`cases/detail-below-the-level-of-the-post.md`). Each thing the advertisement asks for is met by a fact with its result, sought across the whole record one ask at a time. Of many such facts, the two or three nearest the reader's own work are set out with what came of them.

**Mind what the reader concludes beyond what is said.** A size, a duration or a rate says how big, how slow or how little used; a present tense or an open-ended date says the candidate is committed elsewhere; a place says where the candidate lives. Check each against must-not-conclude (`cases/a-tense-or-a-date-that-says-the-candidate-is-not-free.md`).

**After any edit, read the whole document again** for what it now repeats or contradicts, and whether it still speaks of the candidate in one person (`cases/a-repair-checked-only-against-the-remark-it-answered.md`).

## The sentence readers

The writer checks the first full draft, and later the third version, with the prose-stethoscope skill, whose fresh readers score each sentence for where a reader stumbles.

Run it on a copy with template markup replaced by the words the reader will see (`bin/examine.py copy`), with every module the skill lists for a CV, H's four sentences, and this pipeline's own module, `resources/prose-stethoscope/grain.md`, which asks whether a sentence sits at a much finer level of detail than the document around it. `bin/examine.py readers` summarises the table.

The skill says how its rows are read. HIRE adds two things.

- Cutting is the last answer to a row, taken after a second run: a measured result, or the sign of the candidate's own building, may be what the reader came for (`cases/a-line-cut-on-one-readers-flag.md`).
- These readers do not see the advertisement, so a fact weighed in for this reader stays on their flag alone, and its row goes to the register.

Where the skill is not installed, its question goes to a fresh agent that holds only the document and the reader line, and `examine.md` says the check ran in that form.
