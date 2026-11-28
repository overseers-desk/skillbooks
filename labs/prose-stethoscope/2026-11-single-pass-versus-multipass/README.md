# single-pass-versus-multipass

Which questions the prose-stethoscope skill puts to a reader can share one call without changing what the reader hears.

## Problem

A module of the skill is one question put to a fresh reader: a prompt file such as `flow.md`, scoring every sentence on one to nine offences. The skill's script, `stethoscope.py`, runs each module as a `claude -p` call of its own, so a draft is read once for every module. A caller may add modules of its own, and the method that has used the skill most checks each CV under ten, eight of the skill's and two it wrote, with two runs each: twenty calls a draft.

The number of calls was taken from the number of modules. Nothing on record compares modules sharing a call with the same modules asked apart. The reader-stumble-scores lab asked each later question alone because a criterion added to the flow module's call moved, by one point, a score that sat on the line between flagged and not. That is an observation about one borderline score, not a comparison of arrangements.

Throughout, a score of 4 or more is a flag, as in the skill.

## What was known before the first call here

From the corpus beside this folder, which holds every module call the skill and the lab made from 16 to 28 November 2026, 16,517 calls recovered from the session store:

- **Cost.** A listen to a CV, ten modules run twice in twenty calls, wrote a median 338,000 tokens of input and 36,700 of output. On the workstation those calls ran on, an installed plugin adds its start-up text, about 15,600 tokens, to every call, whatever flags the script passes. Over twenty calls that text is nine tenths of the input. About 86% of output is the reader's thinking, the rest its table.
- **Noise.** Over 744 CV listens, where one run of a module flags a sentence, the other run of the same module flags it in 60% (work) to 77% (must-not-conclude) of cases. An arrangement is judged against that, not against full agreement.
- **Overlap.** Of 18,157 sentences some module flagged, 41% were flagged by two or more modules.

From a study of the skill's readers on twelve procedures written for agents, 575 calls made on 29 November 2026 by another session for the skill's owner. Its record is kept outside every repository, because most of its texts are private. The figures are as its author reports them and were not measured again here:

- A reader that receives the plugin's start-up text scores the faults module's total 47% higher, defensive 35% higher and explained-to 50% higher than a reader in a sealed room, which receives none of it. Every call in the corpus is of the first kind.
- One call holding fifteen scores (flow's nine, faults' five, and a candidate score for a line louder than its matter) lowered faults' total, defensive, glib and explained-to by 32% to 56%. Flow's scores stayed within 14%, except repetition, which rose 28%, and register-shift, which fell 68%.
- With the criteria placed ahead of the text, the same four faults scores fell 25% to 43%. With the text read as two halves in two calls, they rose 17% to 23%.
- It tested no module that scores what kind of author a text shows. Those are eight of the ten calls in a CV listen.

## Arrangements

- **separate**: each module in a call of its own, its prompt sent as the skill's script sends it.
- **authors**: flow and faults as in separate, and every other module in one call.
- **one**: every module in one call.

A shared call opens with the reader line, the sentence telling the reader who reads the text, and gives the text once. Then come each module's criteria word for word under the heading `Group <module>:`, numbered as in the module. It asks for one row per sentence where any score is 2 or more, holding one field of comma-separated scores for each group and a reason led by each group's name. A rule a module's own prompt adds to its reason is kept and named for its group. `scripts/arrange.py --show <material>:<arrangement>` prints the prompts and calls nothing.

## Texts

- **cv1 to cv6**: six CVs from the corpus, one author's, each heard under a different reader line. Of the 43 reader lines with a complete listen on 28 November, six were taken in ascending order of the SHA-1 of the line's first 80 characters, and for each the latest version heard. Two of the six are for one post, read by two different readers. Each keeps the wording and facts its listen used, for ten modules: flow, faults, height, level, frame, learning-path, work and must-not-conclude from the skill, and restate and grain, which the method that called the skill supplied as module files of its own and which this repository does not hold.
- **own101, own102, own104**: the three versions of that author's CV which carry his recorded objections and the lines he kept. They are texts 101, 102 and 104 of the private root the reader-stumble-scores lab reads through `--root`, whose location that lab leaves out of its record. Seven modules: the skill's eight less frame, for which these texts carry no fact.
- **essay001, essay004, essay015, essay016**: the reader-stumble-scores lab's texts of those numbers, with flow, faults and height. With three modules, authors would hold height alone, so these run separate and one.

The CVs and every run on them are private and sit in `private/`, which git ignores. Results on them are given as counts.

## Decided before running

- Two runs of every call.
- Readers are launched as the skill launches them today (`--mode primed`), so that the separate calls already on record, in the corpus and in the lab's cells, are the control. Only the shared calls are new: 44 calls, being authors and one on the nine CVs and one on the four essays, twice each. Whether to repeat all three arrangements with sealed readers (`--mode clean`) is the owner's decision.
- Measures:
  1. On the texts with expectations, flags met and quiets broken under each arrangement, by the rule of the lab's `tally.py`.
  2. For each module, how often a sentence flagged in a run of a shared call is flagged in a run of separate calls, beside the same figure between two separate runs; and the sum of its scores over a text under each arrangement.
  3. Tokens and reported cost of one run of each arrangement.
  4. Rows of a shared reply whose fields do not hold the number of scores asked for.
- Against sharing a call would count: a flag of strength `owner` or `accepted` that separate calls meet and the shared call loses; a module's sum falling or rising in at least five of the six CVs by more than its two separate runs differ; agreement with separate runs clearly below their agreement with each other.
- One wording of the shared prompt, fixed in `scripts/arrange.py` before any call. A second wording is a new arrangement, not a repair of this one.

## Running

```
scripts/material.py corpus <archive> <unit> <out.json>
scripts/material.py lab <lab-dir> <texts-root> <text-id> <out.json> <module>=<prompt>+<format> ...
scripts/arrange.py [--cap USD] [--mode clean|primed] [--runs N] <material.json>:<arrangement> ...
scripts/compare.py <runs-dir> <materials-dir> [--separate <archive>] [--cells <root> ...] [--mode clean|primed]
```

A material file holds one text as its modules' prompts. `<prompt>+<format>` is a pair of the reader-stumble-scores lab's three-digit ids, as in `003+015`. `--mode primed` launches a reader as the skill does. `--mode clean` launches it in a sealed room made as the undercover skill makes one, a new room for every call.
