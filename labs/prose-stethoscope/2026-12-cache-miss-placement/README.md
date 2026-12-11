# Does a cache-miss vector hear less as flow's last vector than as a module of its own?

## What this tests

A sentence can cost a reader more than it says: it can count on something the reader does not have before them at that point. Either the sentence speaks of a person or thing as already known when nothing earlier introduced it, or it asks the reader to keep track of more things at once than one sentence should, even where each could be traced alone. prose-stethoscope's flow module hears a single word whose referent the reader must search for; nothing in the skill hears the sentence taken whole. The vector `cache-miss`, worded in `candidates/`, is meant to.

The fault belongs to flow: it concerns what a sentence meets of what the reader carries from the sentences before, and it can occur in any text. Flow already asks many vectors in one turn, and a vector asked last in a long turn may get less of the reader's attention than the same vector asked in a turn of its own. Adding a vector to a turn can also move the scores of the vectors beside it.

## What is compared

- **Placement A**: `candidates/flow-with-cache-miss.md`, flow as it ships with `cache-miss` added after its last vector, all asked in one turn.
- **Placement B**: flow as it ships in the reader's first turn, then `candidates/cache-miss.md`, the same wording as a one-vector module, in the same reader's next turn.

The wording of `cache-miss` is the same in both. Each placement is run three times on each text, with the same reader line, and each run is a fresh reader, this plugin's `stethoscope-reader` agent.

The texts are two, one version of each, chosen because they hold sentences the vector is meant for and sentences it should leave alone: an essay chapter from this lab's corpus, and one CV the job-application method wrote. `private/texts.tsv` lists them with their reader lines, and `private/watch.tsv` lists the sentences to watch and what each should draw. Both are private because the CV is.

## Running it

```
scripts/prepare.py private/texts.tsv private/run
scripts/table.py private/run
```

`prepare.py` prints, for each text, placement and run, the prompt paths in the order a reader is sent them: one path for placement A, two for placement B, the second sent to the same reader once it answers the first. `table.py` reads the replies once all are in.

## Reading the output

- A placement hears less if, on the sentences in `watch.tsv`, its scores sit lower than the other placement's by more than one run of the same placement differs from another. Read the readers' reasons on each sentence where the two placements differ before deciding.
- Flow's own vectors moved if their flags a run differ between the placements by more than their spread across runs. `unanchored-reference` is the one most likely to move, since its fault sits next to this one.
- Whether `cache-miss` hears the right sentences at all is a separate verdict, made by reading its rows against `watch.tsv` in both placements.
