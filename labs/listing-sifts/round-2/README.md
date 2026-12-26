# Round 2: the assay and a cut-off at 0

Version 0.2.0 of SIFTS names the number that orders the pages to open the assay, records it when a listing enters the registry, and opens only listings whose assay is above a cut-off the campaign sets, 0 where it sets none. This round measures what a cut-off at 0 saves and loses.

## Hypothesis

A cut-off at 0 loses under 10% of the listings the campaign wanted and saves over half of the page openings.

## Boundary

The first step of Sweep, from a new find to a listing that is opened or one that is never opened. Nothing after the page is opened changes.

## Baseline

Version 0.1.6: every listing that passed the title check is opened, the most recently posted first, or in the order of the number learned from the listings already read.

## Outcome

Measured on 26 December 2026 on the job campaign's registry (tables in `assay-bands-2026-12-26.md`). A listing is wanted where `order.wanted` says so: on the shortlist, or its submission held, tried or sent, and no repeat of another row. For the listings with an assay of 0 and below:

| Split | Listings | Wanted | Openings saved | Wanted lost |
|---|---|---|---|---|
| Half and half | 18,170 of 30,251 | 66 (0.36%) | 60.1% | 8.5% |
| 70 to 30 | 10,231 of 18,151 | 43 (0.42%) | 56.4% | 6.8% |

On each split the hypothesis held: under 10% of the wanted lost and over half of the openings saved. Above 0, the share of listings wanted is 5.87% and 7.39%, against 0.36% and 0.42% at 0 and below.

Both splits fall inside one day's finds, a day on which a great many listings were found, so the figures depend on how that day is ordered. The listings are ordered by (date found, `id`). With the day left in the registry's order, the 70 to 30 split gives 7,801 of 18,151 at 0 and below, 41 wanted (0.53% of those listings, and 4.9% of the 841 wanted), 43.0% of openings saved and 4.9% of the wanted lost: the loss is still under 10% and the saving is under half, so the hypothesis does not hold under that ordering.

What the measurement cannot show:

- The number was learned only from listings that passed the title check and were read. What it says of a listing the check removed is not tested.
- The listings read were themselves opened in an order, newest first or by the learned number, so they are not a random draw of the listings that passed the check.
- Exactly 0 is rare (49 and 12 listings in the later parts) and means that no word of the title or place had been seen often enough to count.

## Where the number is kept

Version 0.2.0 writes the assay into the registry, in the column `assay`, when a listing passes the title check. It is not worked out again when someone looks. There are two reasons. A listing's state is a predicate that SQL works out from the campaign's data files, and "its assay is above the cut-off" is such a predicate only where the number is in a file. And working the number out in SQL on every run was a concern: every title would be split into words each time, and `sqlite3` folds only the letters of ASCII where the program that works the number out folds accents too. That concern was not measured.

A recorded assay is the one of the day the listing was entered. It does not follow what is learned from the listings read after it.

## How to run

    python3 -I assay-bands.py CAMPAIGN_FOLDER PIPELINE_LIB_FOLDER

`CAMPAIGN_FOLDER` is the campaign's folder, `PIPELINE_LIB_FOLDER` the pipeline's `lib/`. The program needs `features`, `learned` and `wanted` of `order.py` and `picture` of `states.py` as version 0.1.6 has them (the repository at commit 01ed91a9), and writes nothing. Version 0.2.0 keeps the three in `assay.py`.
