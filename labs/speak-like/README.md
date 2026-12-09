# speak-like lab

Tests of the speak-like skill (`skills/speak-like/`), one dated folder for each question, as in `../prose-stethoscope/`. Each folder's README states the question, the texts, how the result is measured and what was found.

## Experiments

- `2026-12-stethoscope-detection/`: whether speak-like rewrites better when prose-stethoscope finds the lines to rewrite in place of its own label pass. It holds the baseline of the label-pass skill, the two attempts with prose-stethoscope, and the owner's ruling of 6 December 2026 to ship the second.

## Earlier records

These were made before this lab existed. They are listed here so that later work finds them.

- **Label pass on CVs.** The job-application method that calls prose-stethoscope ran speak-like's label pass (`label-prompt.md`, identity `human`, Sonnet) on its CVs in December 2026. The edit pass was not run, so these records show what the pass detects and not what the skill writes. On sixteen CVs it coded 149 lines, 90 of them over the edit threshold. The CVs and the `.sc` files are private and kept outside this repository. `../prose-stethoscope/2026-12-construction-module-against-inhuman-builds/README.md` sets 51 lines the pass coded on those CVs beside the candidate scores `inhuman` and `officialese`.
- **The economist profile.** Commit 02a8d7d9 (24 November 2026) records that on two reports, graded three times each, the profile's edits failed 18.7 and 18.7 of its thirteen rules, against 21.0 and 19.0 for a single-agent subeditor, and changed as many facts. The reports and grades are not in the repository.
- **Reader-state codes.** Commit 5a4d0033 (30 June 2026, under the skill's earlier name tell-tale) records that on one grant draft the skill before W08 to W11 left every headline offender alone and the skill after rewrote them. The draft is not in the repository.
- **Texts with a known answer.** `../this-guy-aint/2026-07-tga-register-leaks/` (an AI-drafted email, the email its sender sent, and nine keyed leaks; issue #170) and `../this-guy-aint/2026-07-restate-tells/` (a note with seven planted leaks and the note without them) were built to test this-guy-aint. `../prose-stethoscope/2026-11-reader-stumble-scores/texts/` records lines the owner objected to and lines he kept. Issue #232 links 355 questions shown to the owner, each with a plain rewrite. Before this lab, none of these texts had been run through speak-like.
