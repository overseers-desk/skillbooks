# Which vector catches a sentence that says almost nothing of its own?

## What this tests

Some sentences hold their news in words that point elsewhere or hold a place: "More will say it did something nobody wanted, with great skill." (text 015, 19.6), which closes a chapter; the same line as rewritten in 016 (24.4); and "The other part is what is known only inside one house." (016, 17.1). The owner ruled each of them bad. prose-stethoscope's vectors that hear one word at a time find each referent and stay quiet, and glib hears only the shape of a punchline. These rounds look for a vector that catches such sentences and leaves plain ones alone.

Capture is what is measured. Rewriting sentences is not part of the rounds.

## How it runs

Each round asks the candidate modules in `candidates/<round>/`, each by a fresh reader of its own (this plugin's `stethoscope-reader` agent), on the texts in `private/texts.tsv`. Between rounds, the round's flags are read sentence by sentence and discussed with another session, and the next round's candidates follow from what was learned.

`private/watch.tsv` lists the sentences to watch: targets, borderline lines and lines that should stay quiet, each with its source, the owner's ruling where there is one and the session's reading otherwise. Both files are private because a CV is among the texts. In 016 only the owner's rulings count: its other lines are AI revisions, not text he accepted.

## Running it

```
scripts/prepare.py private/texts.tsv candidates/<round> private/<round> [--runs N]
scripts/table.py private/<round> private/watch.tsv
```

`prepare.py` prints one prompt path for each text, candidate and run; each goes to a reader of its own. `table.py` reads the replies.

## Reading the output

- A target is caught in a run where its score is 4 or more.
- Every other sentence a candidate flags is read in its paragraph and put in one of three kinds: the same fault as the targets and worth rewriting; a sentence that reads well; or one the owner has to judge.
- A candidate is worth keeping when it catches the targets in most runs and most of its other flags are of the first kind.
