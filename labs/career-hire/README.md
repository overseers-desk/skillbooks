# The lab for HIRE

Versions of HIRE, `pipelines/career-hire/`, that are being compared with each other, and what the comparisons found. A consumer runs the methodology in `pipelines/career-hire/methodology/`. Nothing in this folder is the method.

## When a change comes here, and when it goes straight into the method

A change goes straight into `career-hire/` when it is believed to help and can be rolled back if a later run shows a regression. The history of that folder is then the record.

Since 28 November 2026 the series works this first way, by the owner's choice between the two: a change is made in `career-hire/`, and every test names the commit of the method and the commit of the candidate's file it ran on, so that a regression is met by going back to a commit. A writer under test is given a copy of the method's folder taken from the commit named.

A change came here, in round 1, when it has to stand beside other versions at the same time. That was the case for a test laid out as a matrix, versions by posts by repeat runs. `round-1/variants/` at the tag `hire-lab-variants` and its `make-variants.py` are that round's record, and no version is added to them.

## Layout

`WORKBOOK.md` describes how the rounds have come to be run and recorded, as conventions, and recounts the cases in which a session went on blindly and the owner had to steer it. `HYPOTHESES.md` says how a result is read and how large a test has to be, and lists what could be tested next, each with its evidence, cost and what it waits on. `first-consumer-report-and-fact-selection-0.1-to-0.3.html` reports what rounds 1 to 3 measured on the first consumer's CVs: cost, rank, how the sentences are built, and which entries of the candidate file 0.1's writers kept, recast or left out.
Each round is one folder, `round-N/`. Its worklog calls it sales-improvement-N. A test that changed nothing in the method is no round and has one file beside the rounds, named by its date and subject. `throughput.md` records how many CVs an hour batches have made, by machine and runs at once; whoever runs a batch adds a row.

- A version of the method under test is a commit, a branch or a tag of the repository, or a git worktree where two versions run side by side; no copy of the method's text is kept in the lab.
- `make-variants.py` defines each version as the baseline text with a named set of replacements, and writes the files in `variants/`.
- The worklog, a dated `…-WORKLOG-sales-improvement-N.md`, says what the round ran and what it found; round 2's is `round-2/2026-12-04-WORKLOG-round-2.md`.
- `modules/`, where a round has any, holds questions put to a reader about the document, one file each.
- Data files hold the round's comparisons, with posts named by role.

A round starts from a baseline commit of the method, named at the top of its worklog and of its `make-variants.py`. When a version has held across more than one post, its replacements go into `pipelines/career-hire/` as an ordinary commit, and the next round starts from there.

## A reader's question is a module

A question put to a reader about the document is tested here as a module file, and copied into `pipelines/career-hire/confinement/sentence-readers/` by an ordinary commit when it has held. The method's text names which modules to run and what to do with their answers. It does not carry the question itself, so a question never has two homes.

## What stays outside this repository

What a round learns about the method is kept here: `HYPOTHESES.md`, the worklog, the versions, and results with posts named by role. What a round works on is kept outside: the posts a real candidate applied to, the CVs written for them, the writers' folders, the judges' notes and answers, and any script that names a post. These name people and employers, and this repository is public.

The outside material sits in one folder per series, with a key file that maps each role name used here to the real post and lists the tools. This series' folder is `/var/local/aesop/career-hire`; worklogs written before 10 December 2026 call it `/var/local/aesop/sales-voice`, its earlier name. Its scripts find it from their own place, so it can move without them changing. The folder is not under this repository's version control, so keeping a second copy of it is for whoever runs the round to arrange.
