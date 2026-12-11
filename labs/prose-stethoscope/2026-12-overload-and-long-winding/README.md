# Do overload and a reworded long-winding flag sick sentences in CVs, and are the sentences they flag worth rewriting?

## What this tests

A sick sentence, in the owner's test, is one that could be written a lot better with nothing to lose. prose-stethoscope's construction module asks `long-winding`, which hears two shapes of sentence, and a CV the job-application method wrote can hold sick sentences of neither shape. Two candidates are tried beside it:

- `overload`, which scores how much of a sentence the reader misses at one reading;
- `long-winding` reworded to score a sentence longer than it needs to be, which shorter sentences or fewer words would make easier to take in with nothing lost.

The question is whether the sentences each candidate flags are sick; the flagged sentences that are not sick show where its line should sit.

## How a flag is judged

The method is the one `../README.md` sets out; here it takes this form. For each sentence a vector flags, a better version is written. A fresh agent sees the original and that version in their paragraph, without being told which is which, and says which reads better and whether either loses anything the other says. The flag is right where the new version reads better with nothing lost. It is wrong where every version tried loses something or reads worse; those sentences mark where the vector's line should be.

## What is compared

Each round's arms are the rows of `rounds/<round>.tsv`. An arm names three things: the folder of `candidates/` whose module files replace the shipped ones, the texts it reads, and the runs. The shipped arm is the skill at the commit `scripts/run.py` names. Each run is one reader, this plugin's `stethoscope-reader` agent, asked flow in its first turn and construction in its second, the order the skill asks them in. A flag in any vector the reader is asked counts, flow's included.

The texts are CVs the method wrote and a CV written before chat models were in general use, listed in `private/texts.tsv` with their reader lines.

## Running it

```
scripts/run.py prompts <round> > private/<round>-prompts.tsv
scripts/run.py table <round> > private/<round>/table.tsv
scripts/run.py compare <round>
scripts/merge.py <round>... > private/all.tsv
```

`run.py prompts` prints a line for each reader: the arm, the text, the run, then the prompt paths in the order that reader is sent them. `table` and `compare` read the replies once all are in, and `merge.py` joins rounds so that the runs of one candidate wording add up. `private/ledger.tsv` keeps the calls each round made, and `private/rounds/<round>.md` what was read in it.

## Reading the output

- A candidate's worth is the sick sentences it flags that the shipped arm does not, weighed against the flagged sentences whose rewrite would lose something or read worse.
- The flags judged wrong are read together for what they share, since that is what the next wording has to leave out. The flags judged right are read the same way, for kinds of sick sentence nobody had foreseen.
- The decision rests on the sentences, not on counts.
