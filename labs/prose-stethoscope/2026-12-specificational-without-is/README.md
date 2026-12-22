# Which definition flags a sentence that sets two descriptions equal, whatever verb joins them?

## What this tests

A person says "I'm hungry. I want this biscuit." A machine says "The degree to which the person experiences hunger is the amount addressable by the biscuit." Somebody did, wanted or decided something, and the sentence has turned it into two described things and a verb that tells how they stand to each other.

flow's vector `unprompted-specificational` asks for this build, and every example in its definition uses "is". The build also comes with other verbs. The owner met "An agent given a job works from an input written for that job" in an AI's reply and called it inhuman. "Made autonomy a variable of the system" stands in CVs an AI drafted, for "let an agent act alone only when it was sure".

The lab looks for a definition that flags the build under any verb, and for the module it works in.

## How it runs

A round is one set of candidate definitions, in `candidates/<round>/`, asked on the same texts. Each round tries three new ones. Some rounds ask an earlier one again beside them, for comparison. The three start from different ideas of the fault: what the sentence is made of, what the reader has to do with it, or what kind of text it sounds like. No definition lists verbs to look for or kinds of sentence to let pass, because readers given a list hunt for what is on it.

Every reader is a new `stethoscope-reader` agent. The candidate's file name says how it was asked:

- A plain name, such as `equation.md`: the vector alone, as the reader's only question. `shipped.md` is flow's vector asked the same way.
- `in-flow-…`: flow with its eleventh vector, `unprompted-specificational`, replaced by the candidate. A vector that works alone can go quiet when it is asked together with flow's others.
- `construction-…`: construction with the candidate added after its own vectors. The reader answers flow first, then this, as in a real run of the skill.

The texts are in `private/`, which is not in git, because they come from CVs and session transcripts. `mixed-1` and `works-3` are made of paragraphs from many sources, chosen to hold the sentences under test beside lines people wrote. Among those lines are sentences the owner dictated, such as "The problem is it becomes a bag field". They set two things equal, and people say them. The other texts were not chosen for any sentence in them.

`private/texts.tsv` lists each text and its reader line, and `private/watch.tsv` the sentences to look up. For candidates asked alone:

```
../2026-12-sick-sentences/scripts/prepare.py private/texts.tsv candidates/<round> private/<round> --runs 2
../2026-12-sick-sentences/scripts/table.py private/<round> private/watch.tsv
```

`scripts/table.py` reads a round of `in-flow-…` candidates, and `scripts/session-table.py` a round of `construction-…` ones.

## Reading the output

A sentence is flagged when a reader scores it 4 or more out of 9. The `expect` column of `watch.tsv` says what each looked-up sentence is:

- `owner`: the owner found it bad, or rewrote it. A good definition flags it in both runs.
- `session`: an AI session picked it from CVs and replies as a likely case. It is something to look at, and not a target.
- `rewrite`, `person`: the better version of a bad sentence, or a line a person wrote. Neither should be flagged.

Every other flag is judged by reading the sentence in its paragraph, as `../README.md` says under "How a flag is judged".
