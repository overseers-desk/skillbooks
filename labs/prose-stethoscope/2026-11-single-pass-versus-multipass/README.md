# single-pass-versus-multipass

Which questions the prose-stethoscope skill puts to a reader can share one call without changing what the reader hears.

## Problem

A module of the skill is one question put to a fresh reader: a prompt file such as `flow.md`, scoring every sentence from 0 to 9 on one to nine offences. A score of 4 or more is a flag. The skill's script, `stethoscope.py`, runs each module as a `claude -p` call of its own, so a draft is read once for every module. A caller may add modules of its own. The caller that has used the skill most, a private method for writing job applications, checks each CV under ten modules, eight of the skill's and two it wrote, with two runs each: twenty calls a draft, which this page calls a listen.

The number of calls was taken from the number of modules. Nothing on record compares modules sharing a call with the same modules asked apart. The reader-stumble-scores lab asked each later question alone because a criterion added to the flow module's call moved, by one point, a score that sat on the line between flagged and not. That is an observation about one borderline score, not a comparison of arrangements.

## What was known before the first call here

From the corpus beside this folder, which holds every module call the skill and the lab made from 16 to 28 November 2026, 16,517 calls recovered from the session store:

- **Cost.** A listen to a CV, ten modules run twice in twenty calls, wrote a median 338,000 tokens of input and 36,700 of output. On the workstation those calls ran on, an installed plugin adds its start-up text, about 15,600 tokens, to every call, whatever flags the script passes. Over twenty calls that text is nine tenths of the input. About 86% of output is the reader's thinking, the rest its table.
- **Noise.** Over 744 CV listens, where one run of a module flags a sentence, the other run of the same module flags it in 60% (work) to 77% (must-not-conclude) of cases. An arrangement is judged against that, not against full agreement.
- **Overlap.** Of 18,157 sentences some module flagged, 41% were flagged by two or more modules.

From a study of the skill's readers on twelve procedures written for agents, 575 calls made on 29 November 2026 by another session for the skill's owner. Its record is kept outside every repository, because most of its texts are private. The figures are as its author reports them and were not measured again here:

- A reader that receives the plugin's start-up text scores the faults module's total 47% higher, defensive 35% higher and explained-to 50% higher than a reader in a sealed room, which receives none of it. Every call in the corpus is of the first kind.
- One call holding fifteen scores (flow's nine, faults' five, and one that study was trying out, for a line louder than its matter) lowered faults' total, defensive, glib and explained-to by 32% to 56%. Flow's scores stayed within 14%, except repetition, which rose 28%, and register-shift, which fell 68%.
- With the criteria placed ahead of the text, the same four faults scores fell 25% to 43%. With the text read as two halves in two calls, they rose 17% to 23%.
- It tested no module that scores what kind of author a text shows. Those are eight of the ten calls in a CV listen.

## Arrangements

- **separate**: each module in a call of its own, its prompt sent as the skill's script sends it.
- **authors**: flow and faults as in separate, and every other module in one call.
- **one**: every module in one call.
- **rounds**: one reader in one session. It gets the first module's prompt as the skill sends it, then each later module's question alone, a round each, with the text and its own earlier replies still before it. A round returns that module's rows and no other. Setting the modules' columns side by side, and joining their reasons, stays with the caller, as it does for separate calls.

A shared call opens with the reader line, the sentence telling the reader who reads the text, and gives the text once. Then come each module's criteria word for word under the heading `Group <module>:`, numbered as in the module. It asks for one row per sentence where any score is 2 or more, holding one field of comma-separated scores for each group and a reason led by each group's name. A rule a module's own prompt adds to its reason is kept and named for its group. `scripts/arrange.py --show <material>:<arrangement>` prints the prompts and calls nothing.

## Texts

- **cv1 to cv6**: six CVs from the corpus, one author's, each heard under a different reader line. Of the 43 reader lines with a complete listen on 28 November, six were taken in ascending order of the SHA-1 of the line's first 80 characters, so that nobody chose them, and for each the latest version heard. Two of the six are for one post, read by two different readers. Each keeps the wording and facts its listen used, for ten modules: flow, faults, height, level, frame, learning-path, work and must-not-conclude from the skill, and restate and grain, which the method that called the skill supplied as module files of its own and which this repository does not hold.
- **own101, own102, own104**: the three versions of that author's CV which carry his recorded objections and the lines he kept. They are texts 101, 102 and 104 of the private root the reader-stumble-scores lab reads through `--root`, whose location that lab leaves out of its record. Seven modules: the skill's eight less frame, for which these texts carry no fact.
- **essay001, essay004, essay015, essay016**: the reader-stumble-scores lab's texts of those numbers, with flow, faults and height. With three modules, authors would hold height alone, so these run separate and one.

The lab's texts carry expectations taken from the author's record. A flag expectation is a place a module should score. A quiet is a line he kept on purpose, which it should not score, and a quiet is broken when it does. Each flag expectation carries the strength of its source: `owner`, he objected in words; `accepted`, someone working with him objected and he accepted it; `audit`, an AI cut the line and he did not restore it; `reading`, a supervising session's reading alone.

The CVs and every run on them are private and sit in `private/`, which git ignores. Results on them are given as counts.

## Decided before running

- Two runs of every call.
- Readers are launched as the skill launches them today (`--mode primed`), so that the separate calls already on record, in the corpus and in the lab's cells, are the control. Only the shared calls are new: 44 calls, being authors and one on the nine CVs and one on the four essays, twice each. Whether to repeat all three arrangements with sealed readers (`--mode clean`) is the owner's decision.
- Measures:
  1. On the texts with expectations, flags met and quiets broken under each arrangement, by the rule of the lab's `tally.py`.
  2. For each module, how often a sentence flagged in a run of a shared call is flagged in a run of separate calls, beside the same figure between two separate runs; and the sum of its scores over a text under each arrangement.
  3. Tokens and reported cost of one run of each arrangement.
  4. Rows of a shared reply whose fields do not hold the number of scores asked for.
- Against sharing a call would count: a flag of strength `owner` or `accepted` that separate calls meet and the shared call loses; a module's sum of scores over a CV falling or rising, in at least five of the six CVs, by more than the difference between its two separate runs' sums; agreement with separate runs clearly below their agreement with each other.
- One wording of the shared prompt, fixed in `scripts/arrange.py` before any call. A second wording is a new arrangement, not a repair of this one.
- Rounds were added after the three arrangements above had been run, and fixed before any call of their own. They run on the nine CVs and the four essays, twice each, the modules in the order the Texts section gives, with readers launched as the skill launches them, under the same measures and marks. A sealed room is clean for its first session only, so rounds are not run with sealed readers. Each module sits at one place in the order, so what its place does to it is not separated from the module.

## With and without the plugin's start-up text

Whether the start-up text makes the reader more useful, where useful means meeting the author's recorded objections without scoring the lines he kept. A higher score says nothing on that by itself.

- **Texts and modules.** The reader-stumble-scores lab's texts that carry expectations for faults (013 to 017, 019, 021 to 026, 030 and 031), with faults; essay001, essay004, essay015 and essay016 with flow, faults and height; own101, own102 and own104 with their seven modules.
- **The two readers.** The reader that receives the start-up text is the runs on record in the lab's cells. The reader that does not is a sealed room, each module in a call of its own: three runs on the public texts, two on the private ones.
- **Decided before running.** For each module, over the same number of runs of each reader: flags met by strength and quiets broken, flags a run, and how many flags two runs of one reader have in common. The start-up text makes the reader more useful if with it the reader meets more `owner` or `accepted` flags and breaks no more quiets. It makes the reader less useful if with it the reader breaks more quiets and meets no more of those flags. Anything else is reported as a trade, in counts.

## Results with readers launched as the skill launches them

The 44 shared calls were made on 29 November 2026. All returned a complete reply, at $11.55 as the CLI reports cost. The separate arrangement is the runs already on record: for the six corpus CVs their listens of 28 November, and for the lab texts the cells on record, compared on the modules those cells hold. `scripts/compare.py` and `scripts/shift.py` print every figure below.

### A shared call reports less

Flags a run, over the six corpus CVs, a sentence flagged on two offences counting twice:

| Module | separate | authors | one |
|---|---|---|---|
| flow | 14.2 | as separate | 9.1 |
| faults | 3.0 | as separate | 1.4 |
| height | 0.9 | 0.0 | 0.2 |
| level | 1.1 | 0.3 | 0.4 |
| frame | 4.3 | 1.7 | 1.8 |
| learning-path | 0.2 | 0.1 | 0.2 |
| work | 1.5 | 0.3 | 0.3 |
| must-not-conclude | 3.0 | 2.0 | 2.5 |
| restate | 4.2 | 1.0 | 2.0 |
| grain | 1.8 | 1.8 | 1.3 |

The mark set beforehand was a module's sum of scores falling, in at least five of the six CVs, by more than the difference between its two separate runs' sums. Height, level, frame, learning-path and restate reach it under authors; those five and flow reach it under one. No module rose by as much in more than one CV.

### Part of it is a lower score and part a sentence no longer heard

Where both separate runs flagged a score, what the shared runs gave it, counted over the six CVs and both shared runs:

| Module | authors: 4 or more / 3 / 2 / nothing | one: 4 or more / 3 / 2 / nothing |
|---|---|---|
| flow | | 80 / 22 / 4 / 16 of 122 |
| faults | | 8 / 13 / 2 / 1 of 24 |
| height | 0 / 4 / 1 / 5 of 10 | 0 / 3 / 4 / 3 of 10 |
| level | 3 / 5 / 1 / 3 of 12 | 5 / 4 / 1 / 2 of 12 |
| frame | 11 / 11 / 3 / 11 of 36 | 11 / 10 / 1 / 14 of 36 |
| learning-path | 1 / 0 / 0 / 1 of 2 | 0 / 1 / 0 / 1 of 2 |
| work | 3 / 2 / 3 / 2 of 10 | 0 / 3 / 3 / 4 of 10 |
| must-not-conclude | 18 / 1 / 3 / 8 of 30 | 22 / 2 / 0 / 6 of 30 |
| restate | 8 / 15 / 6 / 7 of 36 | 18 / 14 / 2 / 2 of 36 |
| grain | 7 / 4 / 0 / 1 of 12 | 5 / 4 / 0 / 3 of 12 |

Counting a shared call's 3 as a flag does not restore the separate reader. So counted, it has 18% to 67% of its flags in common with a separate run, where two separate runs have 56% to 100% in common. A module's scores over every sentence of a CV correlate 0.56 to 0.89 between two separate runs and 0.46 to 0.80 between a shared run and a separate one. Must-not-conclude and learning-path lose least; frame, work and restate lose most.

### Against the author's record

- **own101**, the first version. Separate calls met 4 of 8 `owner` flags, 3 of 7 `audit`, 2 of 6 `reading` and the 1 `accepted`. Authors met 2, 0, 2 and 1; one met 2, 0, 1 and 1. No quiet of four was broken under any arrangement.
- **own102.** For one module the record holds a single run made with the prompt as the lab's files now assemble it, so one separate run is compared: it met the 1 `accepted` flag and 2 of 5 `reading`. Each shared arrangement, over two runs, met 0 and 1.
- **own104**, the final version. All three arrangements met 2 of 3 `reading` flags. Separate calls broke 3 of 3 quiets, lines the author kept; each shared arrangement broke 1.
- **The essays**, one call of flow, faults and height, against the recorded runs of flow on all four texts and of faults on two. The same flags were met as by separate calls (2 of 6, none set, 3 of 4, 1 of 1) and no quiet was broken. Faults' sum of scores was a third lower on the two texts with recorded faults runs, essay015 and essay016: 170 to 114 and 178 to 116. Flow's moved both ways.

### Cost of one run on a corpus CV

| Arrangement | Calls | Tokens in | Tokens out | Cost |
|---|---|---|---|---|
| separate | 10 | 175,500 | 20,100 | $1.72 |
| authors | 3 | 54,800 | 12,300 | $0.65 |
| one | 1 | 20,300 | 8,700 | $0.32 |

Cost is tokens at the rates fitted to these calls' bills, $7.59 a million in and $19.28 a million out. Of the separate arrangement's input, about 156,000 tokens are the plugin's start-up text, received once by each of ten calls.

### The reply's form

Every row held the number of scores asked for. In 4 of the 44 replies, every row gave the one-score groups as a single comma-separated list, where a field each was asked for. Those rows are read in order and counted apart.

### What this shows and what it leaves open

- No module of a CV came through a shared call unchanged. Grain flagged as often under authors as apart, and must-not-conclude kept about two thirds of the flags both separate runs agreed on. Height, level, frame, work and restate lost half or more.
- For a CV checked under seven to ten modules, one call and three calls are a quieter reader than ten calls, by the marks set before running. On the first CV version they met 2 of 8 `owner` flags where separate calls met 4, and no `audit` flag where separate calls met 3.
- The quieter reader also broke fewer of the lines the author kept, 1 of 3 against 3 of 3 on the final version. Three quiets are too few to say which reader is nearer his judgment there.
- For an essay under three modules, one call met every recorded objection separate calls met.
- Every reader here received the plugin's start-up text. Sealed readers, a second wording of the shared prompt, and a second author's CVs are untried.

## Running

```
scripts/material.py corpus <archive> <unit> <out.json>
scripts/material.py lab <lab-dir> <texts-root> <text-id> <out.json> <module>=<prompt>+<format> ...
scripts/arrange.py [--cap USD] [--mode clean|primed] [--runs N] [--jobs N] <material.json>:<arrangement> ...
scripts/compare.py <runs-dir> <materials-dir> [--separate <archive>] [--cells <root> ...] [--mode clean|primed]
```

A material file holds one text as its modules' prompts. `arrange.py` launches readers as the skill does unless `--mode clean` is given. `<prompt>+<format>` is a pair of the reader-stumble-scores lab's three-digit ids, as in `003+015`. `--mode primed` launches a reader as the skill does. `--mode clean` launches it in a sealed room made as the undercover skill makes one, a new room for every call.
