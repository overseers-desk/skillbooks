# Do overload and a reworded long-winding flag sick sentences in CVs, and are the sentences they flag worth rewriting?

## What this tests

A sick sentence, in the owner's test, is one that could be written a lot better with nothing to lose. prose-stethoscope's construction module asks `long-winding`, which hears two shapes of sentence, and a CV the job-application method wrote can hold sick sentences of neither shape. Two candidates are tried beside it:

- `overload`, which scores how much of a sentence the reader misses at one reading;
- `long-winding` reworded to score a sentence longer than it needs to be, which shorter sentences or fewer words would make easier to take in with nothing lost.

The question is whether the sentences each candidate flags are sick; the flagged sentences that are not sick show where its line should sit.

## How a flag is judged

The method is the one `../README.md` sets out; here it takes this form. Every sentence a vector flags goes to a fresh agent, together with a few sentences of the same texts that no arm flags, all listed alike. Told nothing of flags, it writes versions that the text's reader would take in more easily with nothing lost, or says it finds none. A second fresh agent sees each sentence's paragraph once with the original and once with each version, lettered in an order drawn at random. It says which copy it would rather the reader met, what that copy leaves out, and whether it shifts an emphasis the author chose. The flag is right where a version that leaves nothing out is chosen. It is wrong where the original is kept or every version chosen leaves something out; those sentences mark where the vector's line should be. The unflagged sentences show how often the method finds a better version where no vector looked.

## What is compared

Each round's arms are the rows of `rounds/<round>.tsv`. An arm names three things: the folder of `candidates/` whose module files replace the shipped ones, the texts it reads, and the runs. The shipped arm is the skill at the commit `scripts/run.py` names. Each run is one reader, this plugin's `stethoscope-reader` agent, asked flow in its first turn and construction in its second, the order the skill asks them in. A flag in any vector the reader is asked counts, flow's included.

The texts are CVs the method wrote and a CV written before chat models were in general use, listed in `private/texts.tsv` with their reader lines.

## Running it

```
scripts/run.py prompts <round> > private/<round>-prompts.tsv
scripts/run.py table <round> > private/<round>/table.tsv
scripts/run.py compare <round>
scripts/merge.py <round>... > private/all.tsv
scripts/judge.py items
scripts/judge.py rewrite <judging>
scripts/judge.py compare <judging>
scripts/judge.py verdicts <judging>
```

`run.py prompts` prints a line for each reader: the arm, the text, the run, then the prompt paths in the order that reader is sent them. `table` and `compare` read the replies once all are in, and `merge.py` joins rounds so that the runs of one candidate wording add up. `judge.py` judges every sentence `private/all.tsv` holds a flag for; a judging's name sets how its agents are asked, as the script's docstring gives. `private/ledger.tsv` keeps the calls each round made, and `private/rounds/<round>.md` what was read in it.

## Reading the output

- A candidate's worth is the sick sentences it flags that the shipped arm does not, weighed against the flagged sentences whose rewrite would lose something or read worse.
- The flags judged wrong are read together for what they share, since that is what the next wording has to leave out. The flags judged right are read the same way, for kinds of sick sentence nobody had foreseen.
- The decision rests on the sentences, not on counts.
