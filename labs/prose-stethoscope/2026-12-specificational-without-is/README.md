# Which wording hears a sentence built as "x = y", whatever verb joins the two?

## What this tests

A person says "I'm hungry. I want this biscuit." A machine says "The degree to which the person experiences hunger is the amount addressable by the biscuit." Somebody did, wanted or decided something, and the sentence has turned it into two described things and a verb that tells how they stand to each other. flow's `unprompted-specificational` hears this build where the verb is "is", and its examples are all built on "is". The build also comes without it, as in "An agent given a job works from an input written for that job", which the owner met in a session's reply and found inhuman, or in a CV's "Made autonomy a variable of the system".

These rounds look for a wording of that vector that hears the build under any verb.

## How it runs

Each round asks three wordings, in `candidates/<round>/`, each resting on a different idea of the fault: what the sentence is made of, what the reader has to do with it, what kind of text it sounds like. A wording gives the reader no list of verbs and none of sentences to let pass. `shipped.md` holds the vector as the skill has it and is the baseline. Each wording is asked alone, by a fresh `stethoscope-reader`. In a round whose candidates are named `in-flow-…`, each is flow with its vector 11 reworded, because a vector heard alone can fall silent beside flow's others; `scripts/table.py` reads those. In a round whose candidates are named `construction-…`, each is construction with vectors added at its end, and one reader answers flow and then the candidate; `scripts/session-table.py` reads those.

A page is made of paragraphs from different texts, or is one whole CV. Some hold a sentence the owner has ruled on. Some hold one a session collected from CVs and replies. The rest were written by people. Among those are the owner's own dictated sentences of the form "the problem is …", which are identities too and which people say.

`private/` holds the pages and the watched sentences, because CVs and session transcripts are among the sources. Its `texts.tsv` and `watch.tsv` have the columns `../2026-12-sick-sentences/scripts/` reads:

```
../2026-12-sick-sentences/scripts/prepare.py private/texts.tsv candidates/<round> private/<round> --runs 2
../2026-12-sick-sentences/scripts/table.py private/<round> private/watch.tsv
```

## Reading the output

- `owner` in the `expect` column marks a sentence the owner found bad. A wording that misses one in most runs has not done the job.
- `session` marks one a session collected. It is a specimen to look at, and no target.
- `rewrite` and `person` mark sentences to be left alone: the owner's accepted version of a bad one, or a line a person wrote.
- Every other flag is read in its paragraph, by the rule in `../README.md` under "How a flag is judged".
