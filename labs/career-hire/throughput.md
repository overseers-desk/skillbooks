# How many CVs an hour

What `pipelines/career-hire/bin/batch.py` has made on a given machine at a given number of runs at once. Each row is a stretch in which the batch was at its full number, without its start and its end. Whoever runs a batch adds a row.

| Start | End | Machine | At once, set | At once, mean | CVs | CVs an hour | Minutes a CV | Load, mean | CPU idle | Dollars a CV | HIRE | Beside it |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-23 03:45 | 2026-12-23 09:45 | A | 8 at first, then changed | 12.5 | 200 | 33.3 | 21 | 15.0 | 27% | 6.89 | 0.5.4 | not recorded |
| 2026-12-23 15:03 | 2026-12-23 16:33 | A | 16 | 15.6 | 49 | 32.7 | 25 | 41.4 | 5% | 6.79 | 0.5.4 | other heavy work, not identified |
| 2026-12-23 16:33 | 2026-12-23 18:03 | A | 16 | 15.5 | 65 | 43.3 | 22 | 23.4 | 19% | 6.79 | 0.5.4 | less of it |
| 2026-12-24 01:30 | 2026-12-24 11:00 | A | 8 | 7.4 | 210 | 22.1 | 20 | 6.2 | 55% | 7.11 | 0.5.5 | listing searches and page fetches |
| 2026-12-24 12:30 | 2026-12-24 14:00 | A | 16 | 14.2 | 58 | 38.7 | 23 | 25.5 | 13% | 6.72 | 0.5.5 | LinkedIn page fetches of a job sweep; from 12:48 a debug build of a terminal, a file synchroniser and Chrome |
| 2026-12-24 23:50 | 2026-12-25 01:05 | A | 16 | 14.7 | 53 | 42.4 | 23 | 23.4 | 14% | 7.12 | 0.5.5 | LinkedIn page fetches of a job sweep |
| 2026-12-25 01:30 | 2026-12-25 03:50 | A | 8 | 7.5 | 51 | 21.9 | 20 | 8.5 | 43% | 6.96 | 0.5.5 | LinkedIn page fetches and reading of a job sweep |

Times are Central European. "At once, mean" is the runs' own time divided by the stretch: a run's place stands empty for up to a minute between two runs, and under 0.5.5 while its post's page is opened. Dollars are at API prices.

**Machine A**: Intel Core Ultra 7 258V, 8 cores with one thread each, 30 GB of memory, on mains power, Linux 7.0. Memory was at most about 40% used, so the processor is what fills first. A writer's model runs elsewhere; the machine runs the agents' processes and tools.

## What the rows show

- On machine A a run at once gives 2.7 to 3.0 CVs an hour while the processor has room, at 7, 12, 14 and 15 at once alike.
- Under 0.5.5, 16 set gave 14.2 at once: the other places waited on their posts' pages, above all LinkedIn's, which open about one a minute for the whole machine.
- With the processor nearly full (5% idle), 16 at once gave no more than 12 or 13 had.
- Eight at once left 43 to 55% of the processor idle.
- Two batches on one account made 268 CVs, for 1,870 dollars at API prices, before the account's weekly limit stopped the second: 144 on 24 December, 11:46 to 15:36, and 124 from 23:02 to 03:57 that night. The limit's message came at 03:57 on 25 December and gave 31 December, 10:00, as the reset. Other sessions used the account too, and how much of the week was spent before the first batch was not recorded, so this is no measure of what a full week holds.
- The limit cut off six runs. Five start again from step 1, their work lost. The sixth was in its last step, and `examine.py next` took the limit's message for the writer's account and ended the run as done.

## Adding a row

The runs' times are in the batch's folder: `runs/<post>/<n>/started` begins with the start in epoch seconds, and `end.txt`, which begins with `done` for a CV made, is as old as the run's end. The cost is `total_cost_usd` in `process.json`. On a Linux machine with sysstat the load and the idle share are `sar -q` and `sar -u` with `-s` and `-e`, and `-f` with that day's `sa` file for a day gone by.
