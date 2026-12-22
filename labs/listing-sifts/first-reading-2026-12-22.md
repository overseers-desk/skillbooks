# A first reading by a cheaper model: 12 to 22 December 2026

- **On 8,201 listings it broke even:** it cost $27.16 and saved about $30.90 of the reader's work, 2% of what the reader alone would have cost, with a doubt as large as the gain.
- **On 967 listings it lost money:** it cost $6.41 and saved about $2.65.

It was taken out of the pipeline on 22 December (aesop 53e15e11) and out of the job campaign's configuration (weiwu ac5f1a073).

## The question

Every opened listing was read by Sonnet, and most were then removed. Does it cost less if Haiku reads each listing first and removes those that plainly fail a condition, so that Sonnet reads only the rest?

The first reading pays where the share of listings it removes is larger than its cost as a share of the reader's.

## The four measurements

| Date | Listings | Kind | Removed by Haiku | Haiku's cost as a share of Sonnet's | Result |
|---|---|---|---|---|---|
| 12 December, first test | 297 | the same listings read by both | not counted under the rule used later | 29% | Haiku removed 1 listing that both Sonnet readings kept, and kept 35 that both removed |
| 12 December, second test | 500 | the same listings read by both | 51% | 11% | a saving of 40% forecast; 3 of 123 scorable listings lost |
| 13 December | 967 | a full run, LinkedIn alone | 11% | 28% | $3.76 lost |
| 20 December | 8,201 | a full run, all sources | 19% | 18% | $3.70 saved, plus or minus about $4 |

The runs left to Sonnet every condition that turned on an amount Haiku would have had to estimate, and the second test's row is counted the same way. Haiku's estimates of pay agreed with Sonnet's on 66% of the first test's listings, where Sonnet agreed with itself on 85%.

The step went into the pipeline on 12 December on the second test's forecast.

### By source, 20 December

| Source | Listings | Removed | Gain or loss as a share of the reader alone |
|---|---|---|---|
| lever | 1,555 | 50% | +32% |
| infojobs | 186 | 34% | +18% |
| greenhouse | 510 | 27% | +12% |
| jobfluent | 234 | 30% | +2% |
| ashby | 594 | 11% | −6% |
| himalayas | 4,359 | 9% | −7% |
| builtin | 236 | 17% | −10% |
| web3.career | 300 | 1% | −24% |

## Why the runs fell short of the test

- **Haiku had less to remove.** It removed 51% in the test and 11% and 19% in the runs. The test drew on a sweep whose opened listings had passed no check of their words. The word check came into the pipeline the same day and takes out part of what Haiku would have. The sources differed as well. Which of the two did more was not measured.
- **Haiku cost more than in the test.** The test's batches held 25 listings at most. The runs gave it batches as large as the reader's, up to 50 listings, and a request of more than 100,000 tokens is priced five times higher for Haiku. On 20 December 1,289 of its 3,889 requests were that large.

At the test's 11%, the run of 20 December would have saved about 8%. That is worked out from the figures above and was not run.

## What the step cost besides money

A listing the first reading passed looked the same in the registry as one nobody had read. Which listings had passed was known only from a result file that had to be named to the next command. A listing it removed had a listing file but none of the reader's values, so when its condition changed it went on to scoring with those values empty (skillbooks issue 316).

## Limits

- The saving on 20 December is estimated from what the reader cost on other listings, by the size of the page. The removed listings were not read by Sonnet.
- Whether the runs' removals were right was not checked.
- The share of 20 December counts 237 of 239 batches. The other two had run on Sonnet by mistake.
- The first reading might pay on a source most of whose listings fall, as lever's did. A later test of that would set it for one source, with batches of 25.

## What it ran under

| Measurement | Pipeline (aesop) | Campaign's configuration (weiwu) | Data, on the machine that ran it |
|---|---|---|---|
| 12 December, first test | 99a05d74 | b85836334 | `/var/local/aesop/haiku-reader-test-2026-12-12/` |
| 12 December, second test | 99a05d74 | b85836334 | `/var/local/aesop/haiku-reader-test-2-2026-12-12/` |
| 13 December | 13368cf5 | a656e55d7 | `/var/local/aesop/sift-sweep-2026-12-12/linkedin-read/`, `report.md` |
| 20 December | 49da9e4b | 449dc652c | the campaign's `data/batches/`; the pricing in `/var/local/aesop/publisher-cache-2026-12-22/haiku-cost/` |

Each commit is the last one before the measurement ran. The prices are API list prices: Haiku 5.5 at $0.10 for a million tokens in and $0.50 out, five times that for a request over 100,000 tokens, and Sonnet 5.5 at $2 and $10.
