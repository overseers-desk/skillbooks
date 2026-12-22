# Do two of flow's vectors still work in construction?

## What this tests

Two of flow's vectors are about how one sentence is built, which is construction's subject: `turned-into-statement` (the wording #315 proposes for `unprompted-specificational`) and `unneeded-prop-word`. The question is whether what was flagged with them in flow is still flagged with them in construction.

## How it runs

- `candidates/before`: flow with all its vectors, `turned-into-statement` in eleventh place, and construction as the skill has it.
- `candidates/after`: flow without the two, so that `burden` is eleventh, and construction with the two after its own.

One `stethoscope-reader` answers flow and then construction. Three readers take each arrangement on each text. The texts are in `private/`, which is not in git: the page `mixed-1`, the reply and the random paragraphs of `../2026-12-specificational-without-is/`, and a CV on which `unneeded-prop-word` had been seen to work.

```
scripts/compare.py private/runs candidates
```

A second run asks whether construction can be a default module. `today` is flow as in `before`, then faults. `new` is flow as in `after`, then faults, then construction as in `after`. Three texts are ordinary: the reply, the random paragraphs and a page people wrote. There `today` has six readers, so that two sets of three measure chance, and `new` has three. The CV adds stance and selection, with three readers on each side.

```
scripts/default.py private/default candidates
```

## Reading the output

A score of 4 or more is a flag. A sentence counts for a vector when most of its readers flag it. A change of one reader in three is noise. The vectors that stayed where they were show how much changes from one set of readers to the next.

A module is judged whole. A fault that one vector flagged and its neighbour now flags is not lost. What is asked of each new flag is whether the sentence is better as a person would say it.
