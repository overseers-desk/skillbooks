# The order pages are opened in: newest first against learned, 25 December 2026

**The first tenth of the pages opened held 38% of the listings the campaign wanted in the learned order, and 16% newest first.**

| Share of the pages opened | Wanted listings among them, learned | Newest first |
|---|---|---|
| 10% | 38% | 16% |
| 20% | 54% | 26% |
| 30% | 67% | 33% |
| 50% | 83% | 50% |

Measured with `lib/order.py` of the pipeline as released in version 0.1.3, on a copy of the job campaign's registry taken on 25 December, under its configuration at weiwu 553e8a095e with `open_order: learned` added.

## The question

A source paced slowly leaves thousands of listings waiting to be opened, and they close while they wait. Does the order learned from the listings judged so far bring the wanted ones sooner than opening the most recently posted first?

## Population

The 3,155 listings in the United States that the campaign had found at one source, LinkedIn, since 7 December, and that were opened before the afternoon of 23 December, when the campaign first opened pages in an order of this kind. Those opened later are left out, since the order had chosen them. 286 were wanted: on the shortlist on 25 December, or with a submission held, tried or sent.

## How it was measured

The listings were shuffled and cut into five parts. Each part was scored by what `order.learned` learned from the other four, so that no listing had a say in its own score, and the 3,155 were then put in one order by their scores, rounded, with the most recently posted first among equals, as the pipeline orders them. The figures are the mean of five shuffles. Newest first needs no learning and was measured once, on the same listings.

## What it does not show

- **It does not look forward in time.** The listings learned from and those scored come from the same days. In use, the order meets listings posted after everything it has learned from, and may do worse.
- **It is one source and one country.** No other source of the campaign had pages waiting when the copy was taken.
- **It cannot tell what the order misses as it runs.** One page in twenty is drawn at random for that, and `bin/transition.py … report --fetching` sets the wanted among those beside the wanted among the rest.

The copy of the registry, the ids of the 3,155 and the script are in `/var/local/aesop/transition-work/runs-test/` on the machine that ran them: `live/`, `judged-before-ranking.ids` and `scripts/order_check.py`.
