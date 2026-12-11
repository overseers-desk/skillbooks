# Do overload and a reworded long-winding catch sick sentences in CVs and leave fine ones alone?

## What this tests

A sick sentence, in the owner's test, is one that could be written a lot better with nothing to lose. prose-stethoscope's construction module asks `long-winding`, which hears two shapes of sentence, and a CV the job-application method wrote can hold sick sentences of neither shape. Two candidates are tried beside it:

- `overload`, which scores how much a sentence gives the reader at one go;
- `long-winding` reworded to score a sentence longer than it needs to be, which shorter sentences or fewer words would make easier to take in with nothing lost.

The question is whether either, or both, catch sick sentences in general and leave fine sentences alone. A fine sentence is one that a rewrite made to clear a flag would make worse or would make lose something. A flag on a fine sentence is a cost: an author who follows it makes the sentence sick in another way.

A sentence counts as caught when any released vector the reader is asked flags it, flow's included. Candidates of other labs do not count.

## What is compared

Each round's arms are the rows of `rounds/<round>.tsv`. An arm names the folder of `candidates/` whose module files replace the shipped ones, the texts it reads and the runs. The shipped arm is the skill at the commit `scripts/run.py` names. Each run is one reader, this plugin's `stethoscope-reader` agent, asked flow in its first turn and construction in its second, the order the skill asks them in.

The texts are CVs the method wrote and a CV written before chat models were in general use, listed in `private/texts.tsv` with their reader lines.

## Labels

Before a text's first run, a fresh agent reads it with the brief in `scripts/label.md`, which states the owner's test and nothing of the vectors, and labels each sentence sick, fine or unsure, writing the better version of each sick one. `scripts/sentences.py` numbers the sentences as the stethoscope does. A ruling of the owner's on a sentence stands over the label. The labels are in `private/labels/`, private because the CVs are.

## Running it

```
scripts/sentences.py private/labels-in
scripts/run.py prompts <round> > private/<round>-prompts.tsv
scripts/run.py table <round> > private/<round>/table.tsv
scripts/run.py compare <round>
scripts/merge.py <round>... > private/all.tsv
scripts/score.py private/all.tsv [--sentences | --added shipped]
```

`prompts` prints a line for each reader: the arm, the text, the run, then the prompt paths in the order that reader is sent them. `table` and `compare` read the replies once all are in. `merge.py` joins rounds so that runs of one candidate wording add up, and `score.py` reads the flags against the labels. `private/ledger.tsv` keeps the calls each round made, and `private/rounds/<round>.md` what was read in it.

## Reading the output

- Every flag is read in its paragraph against the sentence's label and its better version. A flag on a sick sentence is a catch; a flag on a fine sentence is a cost.
- Every sick sentence no arm flags is read for what it shares with the others, since that is what the next round's wording has to reach.
- A candidate's worth is what it catches that the shipped arm does not, against the fine sentences it flags. Between rounds the wording changes on what was read; the decision rests on the sentences, not on counts.
