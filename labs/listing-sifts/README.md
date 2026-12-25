# The lab for SIFTS

Measurements of the SIFTS pipeline in `pipelines/listing-sifts/`, kept so that a change to it can be judged against what it replaced. Nothing in this folder is part of the pipeline.

## Rounds

The lab is kept by rounds. A round tests a set of changes to the pipeline together. Its record states the round's question, its boundary, its baseline and its outcome. Each round is one folder, `round-N/`, holding the dated record and the round's material that names no applicant, publisher or listing: the scripts that measured, the prompts tried and the tables the record cites. A round closes at a commit of the pipeline, and an accepted round is released as version 0.N, N being the round's number.

Round 1, in `round-1/`, tested how listings are scored and fitted, on 23 December 2026: stars and fit judged in two turns, by two agents, fit given as two figures, and the shortlist ranked by stars multiplied by fit. Its `try-fit-prompt.py` tries wordings of the fit judge's prompt on a few listings and sets them beside the applicant's answers, before one is used on every listing.

## Measurements outside the rounds

A measurement that belongs to no round is one dated file in this folder: `baseline-YYYY-MM-DD.md` for a starting point, and a file named for the change it tests after that. Each names the commits of the pipeline and of the campaign's configuration it ran under.

- `baseline-2026-12-09.md` measures how Sweep decides which listings to open. Before a listing is opened, a condition may remove it on what the source's results state; every listing left standing is read. Two errors follow from that choice: reading listings that turn out to be out of scope, and leaving closed listings that would have been in scope. A change to how listings are chosen for opening is worth making when it lowers one without raising the other, measured on the same population as the baseline it is compared with.
- `first-reading-2026-12-22.md` weighs what a step costs against what it saves: it records why opened listings are read once and not first by a cheaper model.
- `opening-order-2026-12-25.md` sets the order pages are opened in, as learned from the listings judged so far, against newest first.

## What stays outside this repository

What a round or a measurement learns about the pipeline is kept here, with listings named by role. What it works on is kept outside: the campaign's registry, the listings' texts, the samples drawn, the applicant's answers and each judge's verdicts. Those sit in folders outside the repository that each record names, so that the samples can be judged again under a later version of the pipeline.
