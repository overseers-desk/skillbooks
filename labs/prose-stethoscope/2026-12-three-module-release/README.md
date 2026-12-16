# Can flow, faults and impression be changed together and still catch what the owner marked?

## The question

These modules of prose-stethoscope are changed in one release, each still asked in one turn:

- flow gains unprompted-specificational and unneeded-prop-word;
- faults gains ambiguous, and total no longer lists "the one" among the words that allow no exception;
- impression gains unforced-concession and stray-inference, which a later round asks in stance's turn instead.

No definition copies the wording another definition uses for its stumble, cause, cue words, examples or exceptions. The release is worth shipping if it still catches almost every sentence the owner has marked unacceptable, by one vector or another. A flag on a sentence he finds acceptable is read on its page: it may show a better way to write it.

## What is read

`texts.tsv` lists texts that hold sentences the owner marked, by a ruling, by an issue or by rewriting them, and sentences he kept, each with its reader line. `private/texts.tsv` lists CVs read to size up their author; they are also asked impression, with the facts it takes in further columns. `private/marked.tsv` names the sentences each text is read for, what the owner wants of each, and why. A text whose name ends in `-listed` is the text of the same name with one conclusion added to the end of its `unwanted` fact.

## The arms

`shipped` is `skills/prose-stethoscope` at the commit `scripts/run.py` names. `candidate` is the same tree with the files of `candidates/` in place of its own. A run is one `stethoscope-reader` agent on Opus, sent each module's prompt in turn once it has answered the last. The arms are run in the same sitting, interleaved. A later round is a file of `rounds/`, a row for each arm: its name, the folder of `candidates/` whose files it puts in place, the texts it reads and the modules named beside the default ones.

## Running it

```
scripts/run.py prompts > private/lines.tsv
scripts/run.py table
scripts/run.py compare
```

Each takes a round's name after the command; without one it runs `candidates/` against the shipped skill.

`compare` lists, for each sentence and vector, how many runs of each arm flag it, where the arms differ.

## Reading the output

- A sentence counts as caught when some vector flags it in most runs.
- A difference of one run in three is noise.
- A shift in a later module's columns may come from what the reader said in an earlier turn of the same session.
