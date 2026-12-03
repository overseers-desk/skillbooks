# Round 2: the cost-saving bundle, and what dropping the voice readers costs

Round 2 is not finished. The owner ruled on 4 December 2026 that the night's work of 3 to 4 December is round 2, in two parts: the bundle, seven of his eight proposed cuts to Examine, tested and now in the method; and, not started, a detection of machine cadence for prose-stethoscope, since the voice readers the bundle dropped were doing some work. Baseline: method `55481845`. The night's journal: `.claude/shifts/2026-12-03-2353/journal.md`, beside its plan and the owner's idea. Paths starting `round-2/` or `tools/` are in the outside folder, `/var/local/aesop/sales-voice`, unless marked lab. Times are the machine's, UTC+10.

The problem: a CV cost 44 dollars at the median in late November and 27.8 in December, mostly in readers and judges the writer starts (`/var/local/aesop/hire-round-2-prep-2026-12-03/`). The owner asked for a cut with no loss of quality.

- **The bundle**, on 16 posts against their round-1 CVs: kept, commit `99529166`. Median cost a CV 9.94 dollars against 42.10. Loss, a new CV's mean rank less its round-1 CV's (negative is better): -0.13 (s.e. 0.08) on subagent judges, -0.12 (s.e. 0.16) on sealed judges, the roadmap's sealed rooms.
- **Subagent judges** in place of sealed ones, on 22 pages ranked by both: correlation 0.93, 0.32 rank better on average, 0.31 to 0.33 dollars a judge against 0.19. Used for the 16 pairs; not adopted.
- **Detecting machine cadence**: part 2, not started.

Spent at API prices: 163.83 dollars on the 16 CVs, readers and judges included; 43 on 224 sealed judges; about 83 on some 250 subagent judges, then 70 more. Unpriced: the first subagent seat, the voice check, the case re-runs (about 600,000 tokens), the directing session.

## Part 1: the bundle

### What changed

Lab variant: `round-2/variants/bundle/` (`53918dc0`). Section E: 1,968 words to 1,925, asking nothing new. Numbered as in the owner's idea:

1. Sentence readers run once, and again before a line is cut on a reader's row.
2. **Set aside:** one sentence-reader session a version, without `--parallel`: no saving shown, and a skill's option has no place in a methodology.
3. The method's restate question goes; the skill's flow module asks it.
4. The voice readers (speak-like, this-guy-aint) go (one sentence reading caught 79% of their December flags, two 85%).
5. A judge or common-sense reader is "the kind of agent that is handed a file to read and a place to answer".
6. Examine stops at version 3; readers read versions 1 and 2; a passage flagged after one rewrite is kept or cut.
7. One judges' round, version 2 against 1, not the idea's last page against first draft, so what they prefer in version 1 is put back before the sources check.
8. No script, prompt or brief from another application's folder.

### Budget and lines

Chosen with the peer session, which had measured December: 16 posts, about 275 to 350 dollars, and if rank stayed open, the same posts without the bundle (about 480; not needed), since a loss against round 1's CVs is not the bundle's alone. Set aside: 8 posts, about 140 to 180, ruling out a 0.4 loss only if the bundle lost nothing; all 34, about 580 to 750.

Fixed beforehand: cost passes at a median under half the same posts' round-1 cost, 21.05 dollars (`round-2/controls.tsv`); rank, where mean loss plus 1.645 s.e. is under 0.4, the idea's margin, with the owner's stricter 0.26 reported. Pages are ranked as in round 1: among nine rivals on each of four piles, same day, ten judges a page. Draw: `round-2/draw.tsv`, seed 20261204; pilot 38, 01, 29.

### Conditions

Rooms as round 1's (career folder `4c85d67f`), candidate file `2334e6e29`, command below. Writers: general-purpose subagents of the directing session, Opus at medium effort as in round 1, three at a time, skillbooks `a16b0d794b9b`. Unlike round 1's, they lacked the office's session-start instructions, and its launch gate refused any agent they started without a model tier and the word "ledger". After one pilot writer waited eleven minutes on a shell edit, later ones were told to use file tools. A first pilot, as `claude -p` sessions, was stopped by the owner's guard (below) before any page.

### Result

Cost: median 9.94 dollars (9.23 to 12.00) against 21.05; 24% of round 1's, 36% of December's. Subagents' cache writes are priced lower, so the dollars flatter the bundle somewhat; `tools/t1-report.py`, not yet run, adds tokens.

Rank: sealed judges, 11 pairs before their account's limit: mean loss -0.125, s.e. 0.156, bound +0.131. Subagent judges, 16 pairs: -0.131, s.e. 0.083, bound +0.005. Both clear 0.4 and 0.26.

Post | Loss, sealed | Loss, subagent
---|---|---
38 | -0.88 | -0.50
01 | +0.94 | +0.38
29 | -0.06 | -0.25
05 | -0.25 | 0.00
09 | +0.31 | +0.50
31 | -0.19 | -0.31
08 | -0.38 | -0.75
06 | +0.12 | 0.00
23 | +0.19 | -0.06
24 | -0.38 | -0.12
36 | -0.81 | -0.69
16 | | 0.00
34 | | -0.19
35 | | -0.19
13 | | +0.06
40 | | 0.00

Ranks: `round-2/t1/seat-compare.out`; costs: the journal, 02:08. On the three pilot rooms writers did what each item says; `tools/count-room.py`'s rows for all 16 are untabulated.

### Case re-runs and the commit

Test 27 (`tests/27/results/2026-12-04-opus-5.5.md`, `e85e2447`): five of six runs passed. In `machine-cadence-in-a-personal-document` the agent folded the judges' point into the candidate's sentence, as asked, and a fresh reader named it the page's most machine-written. No reader reads version 3 now, so the commit drops that condition and points the case at E 4's line on judges and machine cadence.

Commit `99529166`, pushed at 02:58, carries the method, session notes and sixteen cases, less `modules/restate.md`. It was made on the 11 sealed pairs; the 16-pair reading agrees. One revert undoes it.

## The judges

**Guard.** An office hook, by the owner's ruling of 30 November 2026, refuses a `claude -p` session without a reason no subagent can meet. The sealed judges ran through `round-2/t1/rank-all.sh` with one: a judge has to see no git block.

**Git block.** The harness gives every subagent the repository's git status, whose untracked file names here include a business named on every page of the candidate's. A session started with `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1` gives none. Probes, a reader asked what it holds (`round-2/t1/probe/holds` to `holds4`): from this checkout it held the name; under a clean-worktree driver, a branch and commit messages; after a restart with the variable, nothing.

**Two seats** on the 22 pages both ranked. Lines fixed at 00:36, before any judging: mean signed difference within 0.30 (-0.32, missed); mean absolute difference at most 0.50 (0.36); correlation at least 0.70 (0.93); another post's page falling two ranks (4.4 and 2.5, run only on the earlier worktree seat, `round-2/t1/seat-subagent/`). Slope 0.90, a third of a rank better on average; the 11 losses, -0.16 against -0.12, correlate at 0.82. The test reads losses, so both seats pass the bundle; the missed line bars the subagent seat from replacing the sealed one. `round-2/t1/seat-whitebox.md`: same model, effort, note and pages; the subagent reads its role from a file and holds about 2,650 more tokens; effect on rank unknown.

**Limit.** The sealed judges' account hit its weekly limit about 02:30; it resets 8 December, 12:00 UTC.

## Part 2, not started: what the voice readers were doing

Round 2 is not finished: the voice readers found sentences the sentence readers missed, which rank cannot see.

Measured: voice findings on sentences no sentence reader flagged, less those on a CV's form. December's 67 CVs, readers inside the writer's loop (prep folder `out/voice/`): 5.4 a CV, 1.5 of them a sentence built as no person builds one, the kind that held best in a blind check. The bundle's 16 final pages, both voice checks run once afterwards (`round-2/t1/voice/README.md`): 2.75 and 0.81. Not measured alike: December had a third reader, this-guy-aint `human` (without it, 3.75 and 0.97), and read drafts; round 2's checks read final pages, matched back to earlier versions' tables, where a stricter match raises 2.75 to 5.4. The failed case re-run shows the same gap: a put-back sentence only its writer read.

The proposal the owner has heard: the detection is a prose-stethoscope question, that skill's own work; HIRE needs no edit, as E 1 takes every module the skill lists for a CV. First a probe on existing pages, about 10 to 20 dollars: does it find the listed sentences? Then 8 or 16 posts written with it, round 2's 16 CVs the control, about 130 or 250 dollars. What counts: fewer such sentences, rank no worse, cost not up. Judges prefer machine cadence (E 4), so rank alone cannot show it.

The owner's list, with and without voice readers: `round-2/voice-reader-sentences.md`, 51 from round 2's pages, 28 from December's with what became of each.

## For the session that finishes round 2

Read first: section E of `career-hire/hire-methodology.md`, the outside folder's `KEY.md`, the night's journal.

Outside (local git, no remote):
- `round-2/draw.tsv`; `round-2/controls.tsv`, each post's round-1 CV, rank and cost.
- `round-2/t1/`: `methods/53918dc0/career-hire`, the method writers read; `rooms/` (`prompt.txt`, `agent-id`); `rooms-cut/`, the stopped pilot; `pages/`, `batches/`, `sealed/`, `lists/`, `prompts-*.txt`, `tally.out`, the subagent judges; `seat-series/`, the sealed; `seat-subagent/`, the earlier seat; `probe/`; `voice/`.
- Tools from the night: `tools/count-room.py` (what a writer did); `tools/cost/room.py` (a room's cost, subagent writers included); `tools/t1-report.py` (losses, s.e., cost); `tools/judge.py prepare` and `tally --replies` (reader-agent judges); `round-2/t1/rank-all.sh` (sealed judges), `prepare-rank.sh`, `tally-rank.sh`, `prepare-wrongpost.sh` (other-post check).

Writers: `TEST=round-2/t1 FILE=2334e6e29 DRY=1 tools/b2-room.sh <post> 53918dc0`, then a subagent as under Conditions, given its room's `career` folder and `prompt.txt` (launch text in `KEY.md`).

Subagent judges: start the session with `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1`; one `skillbooks:stethoscope-reader` given `probe/holds4.prompt` should reply with no git status. `round-2/t1/prepare-rank.sh 53918dc0` writes each `sealed/<label>/jNN/judge.prompt` and lists the unanswered in `prompts-<name>.txt`; driver subagents take a list each (`lists/`) and launch a stethoscope-reader per path; `tally-rank.sh 53918dc0` counts; `seat-compare.py` compares.

Unfixed in `career-hire/tools/examine.py`: `compare` with a relative search folder compares a page with itself, and refuses a draft not named `YYYY-MM-DD-HHMM-<kind>-….md`; `readers` summarises only flow and faults rows, and takes one table. The method supplies two wordings of the judges' brief yet asks for more when a round follows the reading order.

Open:
- Run `tools/t1-report.py round-2/t1 53918dc0 new` (tokens, the counter's rows), checking it drops pages lacking ten ranks; read `taken_from_others` by hand.
- Item 8 is untried on December's copied scripts (64 live career folders) until the next CVs written there.
- Cases quoting superseded wording: `a-private-matter-put-on-the-page-without-asking`, `a-true-detail-kept-because-it-was-known`, `an-open-question-written-as-settled`.
- Two kept sentences, in E 1 and E 4, could license another judges' round (journal, Ledger).
- The sealed seat's missing pairs (16, 34, 35, 13, 40), not needed by the test.
- `ROADMAP.md`'s closing paragraph and judges section predate this round.
- Seven older `.claude/shifts/` folders with unsigned orders.
