# The lab for SIFTS

Measurements of the SIFTS methodology in `listing-sifts/`, kept so that a change to it can be judged against what it replaced. A consumer follows the method in `listing-sifts/`. Nothing in this folder is the method.

## What is measured here

How Sweep decides which listings to open. Before a listing is opened, a gate may remove it on what the source's results state; every listing left standing is read. Two errors follow from that choice: reading listings that turn out to be out of scope, and leaving closed listings that would have been in scope. A change to how listings are chosen for opening is worth making when it lowers one without raising the other, measured on the same population as the baseline it is compared with.

Each measurement is one dated file, `baseline-YYYY-MM-DD.md` for a starting point and a file named for the change it tests after that. Each names the commits of the method and of the campaign's configuration it ran under.

## What stays outside this repository

What a measurement learns about the method is kept here, with listings named by role. What it works on is kept outside: the campaign's registry, the listings' texts, the samples drawn and each judge's verdicts. Those sit in a folder outside the repository that each measurement names, so that the samples can be judged again under a later method.
