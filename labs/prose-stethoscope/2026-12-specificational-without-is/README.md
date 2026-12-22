# Which wording of `unprompted-specificational` works under any verb?

## What this tests

A person says "I'm hungry. I want this biscuit." A machine says "The degree to which the person experiences hunger is the amount addressable by the biscuit." Somebody did, wanted or asked for something, and the sentence tells how one described thing stands to another.

flow's vector `unprompted-specificational` is there to flag this. Its definition names three patterns, all built on "is", so it passes the same build under another verb: "Made autonomy a variable of the system", for "let an agent act alone only when its confidence was high". The rounds here reword that definition and change nothing else in flow.

## How it runs

A round tries three wordings, in `candidates/<round>/`, that differ in what they ask the reader to notice. Each file is flow as the skill has it, with the eleventh vector reworded. Every reader is a new `stethoscope-reader` agent and answers the whole of flow, because a definition that works as a reader's only question can go quiet beside flow's twelve others.

The definition in the skill is the comparison, named `today`.

The texts are in `private/`, which is not in git, because they come from CVs and session transcripts:

- `mixed-1` and `works-3` are paragraphs from many sources, chosen to hold sentences under test beside lines people wrote.
- `cv-4`, `reply-5`, `rules-6` and `fresh-2` are ordinary text: a CV, an AI's reply, this repository's `INVARIANTS.md`, and paragraphs from replies and CVs, all but one of them drawn at random.
- `people-7` was written or dictated by people.
- `nouns-9` was written for the test: nominalisations, plain sentences, and sentences about food, the subject of one wording's example.
- `moved-8` is `works-3` with two sentences of `INVARIANTS.md` set among its paragraphs, to see what a sentence scores away from a page of rules.

```
../2026-12-sick-sentences/scripts/prepare.py private/texts.tsv candidates/<round> private/runs --runs 2
scripts/table.py private/runs private/watch.tsv [wording ...]
```

`prepare.py` prints a prompt path for each reader. `table.py` reads the replies.

## Reading the output

A score of 4 or more out of 9 is a flag. In `watch.tsv`, `owner` marks a sentence the owner found bad or that was revised, `session` one an AI session picked as a likely case, and `rewrite` and `person` lines to be left alone.

Every other flag is judged as `../README.md` says under "How a flag is judged". Here that means putting the sentence as a person would say it and comparing the two where the sentence stood. Where the human version is no better, the flag is wrong.
