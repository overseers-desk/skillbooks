# Do the CVs written for the candidate overload their reader, or tell them what they did not come for?

## The question

prose-stethoscope's first heavy user is a private job-application method, whose files this repository does not hold. It has an AI model write a CV for each post one candidate applies to. The reader of such a CV is a hiring manager who gives it a minute or two.

Two faults would cost that reader: a sentence that holds more than can be taken in at reading speed, and a sentence that tells the reader what they did not come for. The candidate reads his own CVs with full attention and has seldom objected to a sentence on either ground. The skill's scores were tested against his objections, and for these two faults there are few to test against.

So this experiment measures the method's CVs against other people's CVs, and measures the ways of measuring against one another: which count or which reader's question shows a difference a hiring manager would feel, and whether two of them together show more than one.

## What is compared

Both sets are read from the candidate's career repository, at the places the docstring of `scripts/cvtext.py` gives.

- The CVs the method wrote. They are all one person's, so much of their text is shared between them.
- Comparable CVs: other senior people's published CVs. The repository's index gives each a form and a year, and the summaries split on both. A comparable is not known to be a person's own writing. One dated before chat models were in general use was not drafted by one, which is what the split by year is for.

## The instruments

**Counts.** `scripts/measure.py` cuts each CV into the stethoscope's units and sentences, so that a row of its output and a row of the skill's table name one sentence, and counts each sentence. The columns it writes are the counts; they are defined in that script and nowhere else. `scripts/summarise.py` turns them into one figure a CV and prints each set's median and spread.

**Readers.** Each file in `candidates/` is a module in the stethoscope's form, asked in a turn of its own. `scripts/prepare.py` draws a sample of both sets with a fixed seed and writes each reader's prompts. The line about the reader is the same sentence for both sets: a hiring manager filling a named post. A reader is this plugin's `stethoscope-reader` agent, one for each CV, given the first prompt's path and then each later one in turn, with no sign of which set the CV came from.

**The two together.** `scripts/readings.py` joins the readers' replies to the counts, sentence by sentence. It prints each CV and each set, and how closely each count follows a reader's score, both as it stands and with sentence length taken out.

## Running it

```
uv run scripts/measure.py <career repository> private/sentences.tsv
scripts/summarise.py private/sentences.tsv
scripts/prepare.py <career repository> private/readers
scripts/readings.py private/sentences.tsv private/readers private/readings.tsv
```

`private/` holds the CVs' text and the readers' replies and is not committed. The figures are what these commands print. This page describes the experiment, and stays as it is when a count or a question changes.

## Reading the output

- The two sets are not on equal ground for any question about what the reader came for. One of the method's CVs was written for the post named to its reader, and a comparable for any post; `prepare.py` names a comparable's own highest post.
- A count that follows a reader's score may only be following sentence length, which is why `readings.py` prints each correlation a second time with length taken out.
- The comparables' text was captured from PDFs and web pages, where a heading can run into the sentence after it. A reader then numbers sentences otherwise than the script does; the last column of `readings.py` counts the reader's rows that matched no sentence.
- A figure says where the two sets differ. Whether the difference costs a hiring manager is settled by reading the sentences in `private/readings.tsv`, each with the reader's reason beside it.
