# The lab for SIFTS

Measurements of the SIFTS pipeline in `pipelines/listing-sifts/`, kept so that a change to it can be judged against what it replaced. Nothing in this folder is part of the pipeline.

## What is measured here

How Sweep decides which listings to open. Before a listing is opened, a condition may remove it on what the source's results state; every listing left standing is read. Two errors follow from that choice: reading listings that turn out to be out of scope, and leaving closed listings that would have been in scope. A change to how listings are chosen for opening is worth making when it lowers one without raising the other, measured on the same population as the baseline it is compared with.

What a step of the pipeline costs against what it saves. `first-reading-2026-12-22.md` records why opened listings are read once and not first by a cheaper model.

Each measurement is one dated file, `baseline-YYYY-MM-DD.md` for a starting point and a file named for the change it tests after that. Each names the commits of the pipeline and of the campaign's configuration it ran under.

## What stays outside this repository

What a measurement learns about the pipeline is kept here, with listings named by role. What it works on is kept outside: the campaign's registry, the listings' texts, the samples drawn and each judge's verdicts. Those sit in a folder outside the repository that each measurement names, so that the samples can be judged again under a later version of the pipeline.
