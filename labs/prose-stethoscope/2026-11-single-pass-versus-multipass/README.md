# single-pass-versus-multipass

Which modules of the prose-stethoscope skill can share one reader call without changing what the reader hears.

## Problem

The skill's script runs each module as a `claude -p` call of its own, so a draft is read once for every module. A CV checked under ten modules with two runs each is twenty calls. The number of calls was taken from the number of modules; nothing on record compares modules sharing a call with the same modules asked apart. The reader-stumble-scores lab asked each criterion above the sentence alone because a criterion added to the flow reader moved its one tuned catch, which is an observation about a score on the cut-off and not a comparison of arrangements.

## What was known before the first call here

From the corpus beside this folder, which holds every module call the skill and the lab made from 16 to 28 November 2026, 16,517 calls recovered from the session store:

- **Cost.** A CV listen of ten modules run twice wrote a median 338,000 tokens of input and 36,700 of output. On the lab's workstation an installed plugin's start-up hook adds about 15,600 tokens to every call, whatever flags the script passes: nine tenths of all input. About 86% of output is the reader's thinking, the rest its table.
- **Noise.** Over 744 CV listens, where one run of a module scores a sentence 4 or more, the other run of the same module does so in 60% (work) to 77% (must-not-conclude) of cases. An arrangement is judged against that, not against full agreement.
- **Overlap.** Of 18,157 sentences some module flagged, 41% were flagged by two or more modules.

From a study of 29 November 2026 kept outside this repository, 575 calls on twelve procedures written for agents, as its author reports it and not measured again here:

- A reader that receives the hook's text scores the faults module's total 47% higher, defensive 35% higher and explained-to 50% higher than a reader in a sealed room, which receives none of it. Every call in the corpus is of the first kind.
- One call holding flow's nine scores, faults' five and one more lowered faults' four main scores by 32% to 56% and left flow's within 14%, repetition and register-shift apart.
- Criteria placed ahead of the text lowered the same four by 25% to 43%. The text read as two halves in two calls raised them by 17% to 23%.
- It tested no module that scores what kind of author a text shows, which are eight of the ten calls in a CV listen.

## Arrangements

- **separate**: each module in a call of its own, its prompt sent as the skill's script sends it.
- **authors**: flow and faults as in separate, and every other module in one call.
- **one**: every module in one call.

A shared call gives the reader line and the text once, then each module's criteria word for word under the heading `Group <module>:`, numbered as in the module. It asks for one row per sentence where any score is 2 or more, holding one field of comma-separated scores for each group and a reason led by each group's name. A rule a module's own prompt adds to its reason is kept and named for its group. `scripts/arrange.py --show <material>:<arrangement>` prints the prompts and calls nothing.

## Texts

- **cv1 to cv6**: six CVs from the corpus, one author's, each heard under a different reader line. Of the 43 reader lines with a complete listen on 28 November, six were taken in the order of a hash of the line, and for each the latest version heard. Two of the six are for one post, read by two different readers. Each keeps the wording and facts its listen used: flow, faults, height, level, frame, learning-path, work, must-not-conclude, and two modules of the calling method's own, restate and grain.
- **own101, own102, own104**: the three versions of that author's CV which carry his recorded objections and the lines he kept, held in a private root. Seven modules; these texts carry no fact for frame.
- **essay001, essay004, essay015, essay016**: the reader-stumble-scores lab's texts of those numbers, with flow, faults and height.

The CVs and every run on them are private and sit in `private/`, which git ignores. Results on them are given as counts.

## Decided before running

- Two runs of every call.
- Readers are launched as the skill launches them today, so that the separate calls already recorded, in the corpus and in the lab's cells, are the control. Only the shared calls are new: 44 calls. Whether to repeat all three arrangements with sealed readers is the owner's decision.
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
```

`--mode primed` launches a reader as the skill does. `--mode clean` launches it in a sealed room made as the undercover skill makes one, a new room for every call.
