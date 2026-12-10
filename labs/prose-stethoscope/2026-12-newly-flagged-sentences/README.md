# Which sentences do new scores in flow and faults newly flag?

## The question

Four changes to prose-stethoscope's two default modules are tested in one run, because each run of readers costs money:

- flow gains two scores at its end: unprompted-specificational, a sentence built as an equation ("X is the Y that …") that fills in what the reader was not wondering about, and unneeded-prop-word, "one" standing for a noun and carrying a rule for picking the thing out. The owner judged a sentence built both ways inhuman.
- faults' total no longer lists "the one" among the words that allow no exception (#292). It flagged an everyday definite phrase, "the one available from outside a lab", in every run, and the owner judges that phrase fine as daily speech.
- faults gains a sixth score at its end, ambiguous: a sentence that can be read two ways (#293, whose readers named two readings as the cause at the sentence restatable was written for).

The changes are tested as one set. Taking "the one" out of total's list is known to let some sentences through that total flagged rightly. The change to total is intended to be compensated by ambiguous and unneeded-prop-word catching those sentences, each for what the phrase really does: a reading that forks, or a "one" that carries a rule for picking a thing out. So where total stops flagging a sentence, the report says whether either of the two flags it.

A score's flags on a known case say whether it hears that case. Whether it is worth adding is judged on the sentences it newly flags across many texts, read one by one: is the reader of the draft better served by having that sentence flagged?

## What is read

`texts.tsv` lists the texts, each with its reader line: the texts of `../2026-11-reader-stumble-scores/` but 002 and 003, which repair 001; the two drafts of issue #170's email from `../2026-12-construction-module-against-inhuman-builds/`; three of that lab's private CVs; a private CV draft and a private email from `../2026-11-how-many-scores/`; and `texts/owner-sentence.md`, three sentences of an AI's chat reply, the second of which the owner judged inhuman.

## The arms

`shipped` is `skills/prose-stethoscope` at the commit `scripts/run.py` names. `candidate` is the same tree with `candidates/flow.md` and `candidates/faults.md` in place of its own. Each run of a text is one `stethoscope-reader` agent on Opus, sent flow's prompt and, once it answers, faults' prompt, as the skill asks them. Both arms are run in the same sitting.

## Running it

```
scripts/run.py prompts > private/lines.tsv
scripts/run.py table
scripts/run.py compare
```

`prompts` prints a line for each reader: arm, text, then the paths sent to that reader in turn. `compare` lists, for each sentence and score where the arms differ, how many runs of each arm flag it, with the sentence.

## Reading the output

- A difference of one run in three is noise.
- Where total flags a sentence in fewer runs under the candidate, the report says whether ambiguous or unneeded-prop-word flags it.
- A flag in a column the candidate adds is that score's hearing. A shift in a faults column on a sentence a new flow score flagged may come from what the reader said in flow's turn, since faults is asked in the same session.
- Flags lost in flow's ten shipped columns measure whether twelve scores in one turn crowd the others out.
- A new flag is judged on its page: would the writer be better for changing that sentence? A flag on a sentence a person would write unremarked is a flag the score should not have raised.
