# voice-into-stethoscope

This folder holds candidates for one new score of prose-stethoscope's faults module, named `inhuman`, and for a new module named `tenor`. They are here to be evaluated before either ships. Nothing in `skills/` reads this folder, and the shipped skill runs each file as it stands, since `stethoscope.py` takes the path of a module file anywhere.

On 4 December 2026 the owner ruled that speak-like and this-guy-aint come to depend on prose-stethoscope and keep no list of faults of their own. Inhuman and tenor take the part of those lists that no score of prose-stethoscope asks about. Inhuman takes this-guy-aint's officialese, a sentence built as no person builds one. Tenor takes its secretary, a line pitched wrongly for who the reader is to the writer. The design behind them was settled that day in a page that is not in this repository and is not public. What an evaluation needs from it is in these files: the criteria, and which score should hear each leak of the test email.

The test email is from issue #170 of this repository (overseers-desk/skillbooks). An AI agent drafted it for its sender, who held it and sent a version of his own. The issue lists nine leaks in the draft in an answer key at its foot, a table of what the AI wrote, what the human sent and why the AI's form leaks.

## The files

- `candidates/inhuman.md` asks `inhuman` alone, in the frame of the skill's one-score questions. It scores a sentence built as no person builds one: an action with nobody doing it, a clause standing where a person would stand, a filename where the thing itself belongs.
- `candidates/faults-inhuman.md` is faults' question rewritten as a whole with `inhuman` as its sixth score. The five shipped criteria keep their wording. Inhuman's criterion, the sixth, leaves a line shaped as a saying to glib. In the rest of the question only the counts change and one line: "Spelling and grammar do not count" becomes the line `questions/restate.md` uses, since construction is what inhuman asks about.
- `candidates/tenor.md` asks three scores in one question, each scored apart. `distance` hears a line that assumes more or less closeness than there is. `power` hears a line that speaks down or up where the writer has no such standing. `imposition` hears an ask made without the care it calls for. The module needs the fact `relation`, a sentence saying who the reader is to the writer, and stops without it.
- `texts/170-draft.md` is the email as the AI agent drafted it, and `texts/170-sent.md` is the email as its sender sent it. The signature line is dropped from each.

## The texts' front matter

The lines follow the texts of `../2026-11-reader-stumble-scores/`, whose README describes them under Layout. `reader` is the reader line, and `relation` is tenor's fact. `role` says what the text is. A `flag` line is a place where a score should reach 4, and a `quiet` line is a place where none should. Each names its scores, its sentences and what is there. `[owner]` marks a change the owner made in the email he sent.

Two things differ from that lab. Sentences are named as `stethoscope.py`'s table names them, as paragraph.sentence, counted by its `units` and `SPLIT`. A flag carries `any` where the design names no score for its leak.

The draft carries one flag for each of the nine leaks in the issue's answer key, quoting the line and what was sent in its place. The design expects inhuman, tenor's three scores and flow's long-dependency between them to flag all nine, and it names the score for seven. The flag for the filenames and the flag for the list's heading share sentences 5.1 to 9.1, so a row's reason tells which of the two it hears. The email as sent should be quiet throughout for inhuman and tenor. So should the three lines of the draft that it keeps word for word, among them the agentless "The notifier patch is withdrawn."

## Running a candidate

`stethoscope.py` reads front matter as text, so strip it first. From the repository's root, with `<dir>` a new folder the readers can write in:

```
sed '1,/^---$/d' labs/prose-stethoscope/2026-12-voice-into-stethoscope/texts/170-draft.md > <scratch>/draft.md
python3 skills/prose-stethoscope/stethoscope.py <scratch>/draft.md --prompts <dir> --reader "<the text's reader line>" --modules <path to candidate> [--fact relation="..."]
```

- Flow and faults run by default, and a candidate runs after them. A minus leaves faults out, as in `--modules -faults,<path>`.
- `faults-inhuman.md` runs beside the shipped faults unless faults is left out, so name it with `-faults`. Its `runs: by-default` line takes effect only when the file sits beside the script as `faults.md`.
- `tenor.md` takes `--fact relation="..."`, the text's `relation` line. Without it the script stops and names the fact.

The readers then answer the prompts, and `--replies <dir>` prints the table, as the skill's `SKILL.md` describes. A candidate's column is headed by its file's name, as in `faults-inhuman:total,defensive,glib,explained-to,shouted,inhuman`.

## What the evaluation decides

- Whether inhuman and tenor hear what they are for. The nine leaks should be flagged in the draft, and the email as sent should stay quiet. Issue #232 gives a second test of the same kind: 355 questions that the owner reads mostly as inhuman, each with a plain rewrite, in a file linked from the issue and not copied here.
- Whether inhuman can share faults' question. `../2026-11-how-many-scores/README.md` gives the rule under "Second rule for tests 3, 5 and 6". The shared question fails if one of the five scores falls past its spread between runs, and by at least a third, on flags a run or on objections met, or rises so on kept lines scored. Inhuman would then be asked as a further question of faults, from `inhuman.md`.
- Whether inhuman stays quiet on CVs that people other than the owner wrote. Inside faults it reaches every CV by default, and a CV's fragments and passives are where it may fire without cause. The reader-stumble-scores lab ran each of its scores on four such CVs, which stay private.
- Whether tenor's three scores hear three things. Two that flag the same lines for the same reason are one score, and the owner decides before fewer than three ship.

## Results

Nothing here has been run yet. Whoever evaluates adds the results to this page, with the commit of the files they ran.
