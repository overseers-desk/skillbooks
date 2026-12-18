# Round 2: cutting what a CV costs

Round 2 cut the cost of a CV written under HIRE without the pages standing worse. It ran from 3 to 6 December 2026 and is closed. Baseline: method `55481845`. Paths starting `round-2/` or `tools/` are in the outside folder, `/var/local/aesop/sales-voice`.

The problem: a CV cost 44 dollars at the median in late November and 27.8 in December, mostly in readers and judges the writer starts, multiplied by the versions a draft goes through (`/var/local/aesop/hire-round-2-prep-2026-12-03/`).

## What the round kept

| Dimension | Kept | Result |
|---|---|---|
| The cost bundle: fewer readings, versions and judges' rounds in Examine, and the voice readers (speak-like's labelling pass and this-guy-aint's judge) dropped | yes, `99529166` | 9.94 dollars a CV at the median against 42.10 for the same posts in round 1; ranked no worse |
| What the voice readers heard, carried by a question for prose-stethoscope's sentence readers: the construction module, which hears a sentence that demotes its doer or winds on longer than a person would write | yes, `de83b70f` | ranked no worse than the CVs written without it |

Skills: every writer ran prose-stethoscope, speak-like and this-guy-aint at skillbooks `a16b0d794b9b`. The added question is `career-hire/modules/construction.md`, the same question as the construction module skillbooks ships at `7a8b568a`, with `long-winding` flagged from 5.

Spent at API prices: 163.83 dollars on the bundle's 16 CVs; 43 on 224 sealed judges and about 153 on subagent judges; 36.95 on probing the candidate questions; 71.78 on the eight CVs with the officialese question and about 4 on the judge's readings of their pages; about 55 on ranking the construction module's eight CVs against them.

## The bundle

Lab variant `round-2/variants/bundle/` at the tag `hire-lab-variants` (`53918dc0`). Section E went from 1,968 words to 1,925 and asks for nothing new:

1. Sentence readers run once, and again before a line is cut on a reader's row.
2. The method's restate question goes; the skill's flow module asks it.
3. The voice readers go.
4. A judge or common-sense reader is "the kind of agent that is handed a file to read and a place to answer".
5. Examine stops at version 3; readers read versions 1 and 2; a passage flagged after one rewrite is kept or cut.
6. One judges' round, version 2 against version 1, so what they prefer in version 1 is put back before the sources check.
7. No script, prompt or brief from another application's folder.

**Fixed beforehand:** cost passes at a median under half the same posts' round-1 cost, 21.05 dollars (`round-2/controls.tsv`); rank passes where the mean loss plus 1.645 standard errors is under 0.4 of a rank. Pages were ranked as in round 1: among nine rivals on each of four piles, same day, ten judges a page. Draw: `round-2/draw.tsv`, seed 20261204.

**Conditions:** rooms as round 1's (career folder `4c85d67f`), candidate file `2334e6e29`. Writers were general-purpose subagents of the directing session, Opus at medium effort, three at a time, without the office's session-start instructions.

**Result:**

- Cost: median 9.94 dollars (9.23 to 12.00); 24% of round 1's, 36% of December's.
- Rank, as a new page's mean rank less its round-1 page's (negative is better): -0.13, standard error 0.08, on subagent judges over 16 pairs; -0.12, standard error 0.16, on sealed judges over 11 pairs. Both clear 0.4 and 0.26. `round-2/t1/seat-compare.out` has each post.

The judges ranked the CVs written without the voice readers no lower. The method says judges "prefer… the cadence of machine-written prose", so they would not mark down the sentences the voice readers were there to catch, and rank cannot show whether dropping them cost anything. The added question answers that.

Test 27 (`e85e2447`) re-ran the cases the bundle touched: five of six runs passed. The sixth, `machine-cadence-in-a-personal-document`, asked for a fresh reader of the third version, which the method no longer has, and the case was brought to the method's text.

## The question that carries what the voice readers heard

**What the voice readers found that the sentence readers did not:** on December's 67 CVs, 15% of their findings sat on sentences no sentence reader had flagged. Of those, the kind that held up best in a blind check was a sentence built as no person builds one, 1.5 a CV. `round-2/voice-reader-sentences.md` lists such sentences from round 2's pages and December's.

**The candidates**, each asked alone on existing pages (`round-2/t2/`, what counted fixed beforehand in `LINES.md`):

- `inhuman`, a new criterion naming passives and nominalisations, flagged two sentences of an email the owner wrote himself and flagged CVs by other people as often for their length as the method's. Dropped.
- `officialese`, this-guy-aint's own entry asked as a score, was quiet on the owner's email, on plain rewrites of AI-written questions and on CVs by other people (1.34 flags a CV). On December's blind-checked findings it does what the judge it copies did: of twenty, a second reading by that judge found three again, and the score finds four. Kept for the test with writers.

The owner marked nineteen sentences drawn blind from round 2's pages: of the eleven he called machine-written, the question had flagged eight (`round-2/t2/review/`).

**The test with writers** (`round-2/t3/`, lines fixed in `LINES.md`): eight posts, one CV each under the bundle's text with the question added (lab variant `round-2/variants/officialese/` at the tag `hire-lab-variants`, `fde69abb`), against the same posts' CVs of the bundle test. No page was ranked, by the owner's choice.

| What counts | Result |
|---|---|
| Writers act on the question's flags | 17 sentences flagged; 12 rewritten or cut on the final page |
| Machine-built sentences left on the final pages, by this-guy-aint's judge, four readings a page, both sets of pages read the same way | 0.97 a reading against 1.34; four posts lower and four higher, so the fall is not shown beyond chance |
| Cost a CV | median 8.91 dollars against 10.43 |

Every line held, and the officialese question went into the method. It has since been replaced by the construction module, below.

**For a person to look at:** `round-2/t3/rewrites.md` sets each sentence the question flagged beside what the final page made of it. No person has judged those rewrites.

**The construction module.** A refactor of the question in prose-stethoscope, made to hear the sentences the owner reads as inhuman, which judges pass because they are used to reading AI text. It marks more sentences than the officialese question. The judges were not asked whether a page reads as AI-written, since asking would change their seat, so the test had one line (`round-2/t4/LINES.md`): the module is taken in unless its CVs rank worse by more than 0.4 of a rank, mean loss plus 1.645 standard errors.

Eight posts, one CV each under method `659e60bd` (lab variant `round-2/variants/construction/` at the tag `hire-lab-variants`), against the same posts' officialese CVs of `round-2/t3`, both arms' 16 pages ranked the same day by subagent judges, ten a page, none void:

| Post | 38 | 01 | 29 | 05 | 09 | 31 | 08 | 06 |
|---|---|---|---|---|---|---|---|---|
| Loss | -0.25 | +0.06 | -0.32 | 0.00 | -0.44 | -0.31 | +0.19 | 0.00 |

Mean loss -0.13, standard error 0.08, bound -0.003: the construction CVs rank no worse, slightly better. The module is in the method at `de83b70f`. What it hears was not measured in this test.

## Running readers and judges

A reader or judge is the skill's own `skillbooks:stethoscope-reader` agent, launched from the directing session with the path of a prompt file as its whole prompt. The prompt's last line names the reply file to write. Two things cost this round time and money:

- A general-purpose agent carries a standing instruction to return findings in its final message rather than write a file, so it hands the answer back and writes nothing.
- A prompt that says "print" or "return" overrides the reader agent's own instruction to write the reply file. On Sonnet the reader then printed in most runs even when the last line named the file; on Opus it wrote the file every time.

An agent that copies another agent's returned answer into a file was cut off by the API's safeguard, and an answer that exists only in a message is not kept. Readers here run on Opus, write their own files, and a missing file is met by launching the reader again.

A judge holds no git block when the directing session starts with `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1`; `round-2/t1/probe/holds4.prompt` asks a reader what it holds. The sealed judges' account was at its weekly limit from 4 December to 8 December.

## Records

Outside folder, local git:

- `round-2/draw.tsv`, `round-2/controls.tsv`: the posts and their round-1 CVs.
- `round-2/t1/`: the bundle test: the method writers read, the rooms, both kinds of judge, the probes, the voice count.
- `round-2/t2/`: the candidate questions asked alone: texts, prompts, replies, tallies, `RESULTS.md`, and the owner's marks.
- `round-2/t3/`: the test with writers: rooms, the judge's readings (`judge/`), `acted.py`, `judge.py`, `rewrites.md`, `RESULTS.md`.
- `round-2/t4/`: the construction module's test: `LINES.md`, the rooms, the judges (`sealed/`, `batches/`, `lists/`), `tally.out`, `RESULTS.md`.
- Tools: `tools/b2-room.sh` builds a room (`DRY=1` for a subagent writer); `tools/cost/room.py` gives a room's cost; `tools/count-room.py` what a writer did; `tools/judge.py prepare` and `tally --replies` for subagent ranking judges.

Left for a later round: `career-hire/tools/examine.py compare` compares a page with itself when given a relative folder; three cases quote wording the method has moved past (`a-private-matter-put-on-the-page-without-asking`, `a-true-detail-kept-because-it-was-known`, `an-open-question-written-as-settled`).
