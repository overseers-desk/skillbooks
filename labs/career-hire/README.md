# The lab for HIRE

Versions of HIRE, `pipelines/career-hire/`, that are being compared with each other, and what the comparisons found. A consumer runs the methodology in `pipelines/career-hire/methodology/`. Nothing in this folder is the method.

[Round 6](round-6/README.md) compares Astra and Claude as CV writers and tests how reliably readers can judge their work.

## Where to test a change

Experimental changes belong in the lab or on a separate branch. The released pipeline stays unchanged until the owner closes the round and decides which improvements to adopt.

## Layout

`WORKBOOK.md` describes how the rounds have come to be run and recorded, as conventions, and recounts the cases in which a session went on blindly and the owner had to steer it. `HYPOTHESES.md` says how a result is read and how large a test has to be, and lists what could be tested next, each with its evidence, cost and what it waits on. `first-consumer-report-and-fact-selection-0.1-to-0.3.html` reports what rounds 1 to 3 measured on the first consumer's CVs: cost, rank, how the sentences are built, and which entries of the candidate file 0.1's writers kept, recast or left out.
Each numbered round has a folder, `round-N/`, with its baseline, tests and findings. Standalone tests have dated files beside the round folders. `throughput.md` records how many CVs an hour batches have made, by machine and runs at once. Whoever runs a batch adds a row.

- A version of the method under test is a commit, a branch or a tag of the repository, or a git worktree where two versions run side by side; no copy of the method's text is kept in the lab.
- `make-variants.py` defines each version as the baseline text with a named set of replacements, and writes the files in `variants/`.
- The worklog, a dated `…-WORKLOG-sales-improvement-N.md`, says what the round ran and what it found; round 2's is `round-2/2026-12-04-WORKLOG-round-2.md`.
- `modules/`, where a round has any, holds questions put to a reader about the document, one file each.
- Data files hold the round's comparisons, with posts named by role.

## A reader's question is a module

Test a reader’s question here as a module. If the owner adopts it for HIRE, move it to `pipelines/career-hire/confinement/sentence-readers/`. The methodology names the module and says how to use the answers. The question itself lives in the module.

## What stays outside this repository

What a round learns about the method is kept here: `HYPOTHESES.md`, the worklog, the versions, and results with posts named by role. What a round works on is kept outside: the posts a real candidate applied to, the CVs written for them, the writers' folders, the judges' notes and answers, and any script that names a post. These name people and employers, and this repository is public.

The outside material sits in one folder per series, with a key file that maps each role name used here to the real post and lists the tools. This series' folder is `/var/local/aesop/career-hire`; worklogs written before 10 December 2026 call it `/var/local/aesop/sales-voice`, its earlier name. Its scripts find it from their own place, so it can move without them changing. The folder is not under this repository's version control, so keeping a second copy of it is for whoever runs the round to arrange.
