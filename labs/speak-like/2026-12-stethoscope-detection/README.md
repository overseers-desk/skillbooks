# stethoscope-detection

## Question

speak-like finds the lines it rewrites with a label pass of its own. A reader codes each line of the draft against `anti-pattern.md` and `editorial-base.md`, and the edit pass rewrites the lines whose codes pass a threshold. The owner wants speak-like to find those lines with prose-stethoscope instead and to keep no list of faults of its own, on condition that the rewritten text comes out no worse. This folder tests that condition. It compares the rewrites the two ways produce, by measures in which neither way's detector takes part.

## Arms

- `shipped`: speak-like at commit 16bd5f70, run as its `SKILL.md` gives it, with identity `human`, no profile, no dialect and one cycle. Each pass runs as a fresh subagent on Opus.
- `stethoscope`: prose-stethoscope at the same commit, with flow and faults, the candidate `../../prose-stethoscope/2026-12-construction-module-against-inhuman-builds/candidates/officialese.md` read at 3 as well as at 4, and `marks.py`. Together they feed an edit pass that reads the table in place of the `.sc`. This is step 6 of the refactor plan of 4 December, and it is not yet built.

## Texts

| Text | What it is | What a good rewrite does | Tuned on by |
|---|---|---|---|
| letter-a | `../../this-guy-aint/2026-07-tga-register-leaks/letter-a.md`, an email an AI agent drafted for its sender (issue #170), with nine leaks keyed in `answer-key.tsv` | repairs the leaks and leaves alone the four sentences the sender kept word for word | the stethoscope arm: officialese's examples are this email's faults in other words |
| letter-b | `../../this-guy-aint/2026-07-tga-register-leaks/letter-b.md`, the email the sender sent | changes little | neither |
| note-a | `../../this-guy-aint/2026-07-restate-tells/note-a.md`, a nursery's watering procedure with seven planted leaks keyed in `answer-key.tsv` | repairs the leaks | neither |
| note-b | `../../this-guy-aint/2026-07-restate-tells/note-b.md`, the same procedure without them | changes little | neither |

## Measures

Neither arm's detector scores a rewrite, since each would be marking its own work.

1. **Keyed leaks.** A fresh Sonnet reader given `prompts/key-check.md` judges each keyed leak in a rewrite of letter-a or note-a as `repaired`, `kept` or `cut`.
2. **Facts lost.** A fresh Sonnet reader given `prompts/facts-lost.md` lists what the draft told its reader that the rewrite no longer tells. A row on a keyed leak whose person's form removes or replaces it is not a loss. (This rule was set after the baseline's reader listed the removal of note-a's planted leaks as losses.)
3. **Kept lines changed.** `scripts/changed.py` counts the sentences of letter-b and note-b that a rewrite changed, and of the four sentences of letter-a that the sender kept word for word.
4. **Cost.** The tokens of the two passes, as the subagent results report them.
5. **The owner's reading.** The two arms' rewrites of a draft are shown to him side by side and unlabelled. Where his reading and the counts disagree, his reading holds.

The readers of measures 1 and 2 are not told which arm made a rewrite. Each arm runs twice on each text, so that the spread between two runs of one arm is known before the arms are compared.

## What stops the move

Any one of these stops it: the stethoscope arm loses facts that the shipped arm keeps; it changes more of the lines a person kept; or the owner prefers its rewrites less often than the shipped arm's, by more than the spread between two runs of one arm. Leaving more keyed leaks unrepaired stops it as well, unless the arm costs much less and the owner accepts that trade.

## Layout

`runs/<arm>/<text>.r<n>.md` is one rewrite, the draft copied in and then edited in place. For the shipped arm, `.label.sc` is the label pass's sidecar as written and `.sc` is the same file after the edit pass cleared what it fixed. `<text>.r<n>.key.tsv` and `<text>.r<n>.facts.tsv` beside it are the two readers' replies, and `<text>.r<n>.changed.txt` is the script's output.

## Results

### The shipped arm, 4 December 2026

Two runs of each text. Tokens are the label and edit passes together, as the subagent results report them.

| Text | Keyed leaks repaired | Sentences changed | Facts lost | Tokens a run |
|---|---|---|---|---|
| letter-a | 1 of 9, 0 of 9 | 2 and 1 of the 4 the sender kept | none | 120,177; 123,060 |
| letter-b | | 3 and 3 of 24 | none | 118,026; 117,783 |
| note-a | 6 of 7, 6 of 7 | 17 and 18 of 24 | none; the reader's 3 and 2 rows all sit on keyed leaks | 117,768; 119,928 |
| note-b | | 1 and 1 of 14, the title | none | 109,121; 108,535 |

What the rewrites show, read by the evaluating session; no person has judged them yet:

- **letter-a.** The label pass coded passives (`W04`), chained clauses (`l06`), nominalisation (`W08`) and the like. The editor made the passives active and split the long sentences. Where a label fell on a line holding a keyed leak, it named something else in the line, such as the passive after "Here is the corrected set" or the chained clauses of the sentence on vocabulary. The leaks of build and address stayed: the filenames leading each item, the heading "What each patch does:", "Here is the corrected set", the remark put to Marc, "no rush given the travel" and the offer to rebase and resend. The one repair is the cleft "is what triggered the hold", in run 1.
- **letter-b.** In both runs the editor made "The notifier patch is withdrawn." active, cut "I noticed" from the next sentence, and cut "I had to admit". The answer key gives "I noticed" and "I had to admit" as the sender's own repairs of two of the draft's leaks (rows 6 and 8), so on the email as sent the skill undid two of its sender's repairs in each run. No fact was lost.
- **note-a.** Both runs repair six of the seven planted leaks, the two invented specifics among them. The one left is a restated reason, moved and kept (row 3 in run 1, row 2 in run 2). `W11` and `W02` caught the invented "10-15%" and "an equivalent secure spot".
- **note-b.** Both runs changed the title alone, for its title case and em dash.
- **"The notifier patch is withdrawn."** The sender kept this line of the AI draft. All four runs on the two letters rewrote it, under `W04`. In `../../prose-stethoscope/2026-12-construction-module-against-inhuman-builds/` the candidate `inhuman` flagged the same line and `officialese` left it alone.

What this means for the stethoscope arm:

- On letter-a the shipped arm leaves the leaks of build and address. Officialese heard the draft's leaks of build in the voice lab, but letter-a is the text it was written from, so a better result there would not show the arm better. A held-out text with leaks of that kind is needed.
- The refactor plan finds no stethoscope vector that hears an invented specific: height flagged 1 of 60 such findings. note-a holds two, which the shipped arm repaired in both runs. That is where the stethoscope arm is most likely to do worse.
- The shipped arm's changes to the sender's email come from the passive rule and from trims of the sender's own phrasing. The stethoscope arm is checked for the same on letter-b.

### Detection compared, 4 December 2026

prose-stethoscope at commit 7a8b568a, with flow, faults and `construction`, two runs of each text, one Opus reader to each question. `marks.py` was run beside it. The reader lines were the voice lab's line for the two letters and "a nursery hand doing the morning watering round" for the notes. The tables and replies are in `runs/stethoscope/`. Rewrites have not been made from these flags; this compares where each detector points the editor.

| Text | The stethoscope flags | The shipped label pass |
|---|---|---|
| letter-a, the nine keyed leaks | rows 2, 4 and 8 in both runs, by `construction` and long-dependency | coded the lines holding rows 2, 4 and 8 in both runs |
| letter-a, the leaks of address (rows 1, 5, 6, 7, 9) and the filenames (row 3) | none | none |
| letter-a, "The notifier patch is withdrawn." | not flagged | coded `W04` and rewritten in both runs |
| note-a, the seven planted leaks | rows 2, 4, 5, 6 and 7 in both runs, row 3 in one; row 1, the opening sentence that restates the title, in neither | six repaired in each run |
| note-a, "Approximately 10-15% of customers" | flagged in both runs by missing-link, for what it is for and not for its precision | coded `W11` and cut to "some" |
| letter-b, the email as sent | "I had to admit …" in both runs (flow, defensive, `construction`); "My own pointer patch … held that set" in both runs (unanchored reference, restate); "The notifier patch is withdrawn." in one; the footnote in one; "Kevin:" in one | four lines coded a run; the editor rewrote "The notifier patch is withdrawn." and the "I had to admit" sentence in both |
| note-b, the clean note | "between May and August; winter watering" in both runs (contradiction, for a reader in the north); one further line a run (missing-link) | the title alone |

- Of what the label pass caught on these texts, the stethoscope missed one leak: note-a's opening sentence that restates the title.
- The invented "10-15%" is flagged, though for the reader's not knowing why it is there.
- The stethoscope leaves the plain passive the sender kept. It flags more lines of the two texts a person wrote, mostly by flow, for a reader's stumble rather than for a sign that no person wrote it. An editor that rewrites every flag of 4 or more would change more of those texts than the shipped arm did.
- Neither detector hears the leaks of address on letter-a. `construction` was built in the voice lab, whose test emails are letter-a and letter-b.

### The stethoscope arm's rewrites, 6 December 2026

The candidate skill (speak-like reading prose-stethoscope's table, `edit-prompt.md` as rewritten for it) on the same four texts, two runs each, reusing the two runs of the detection comparison above as each run's read. The editor was given its agent type's instructions in a general-purpose agent, since the new agent type was not yet installed. Measured as for the baseline. Row 6 of note-a's key, the invented "10-15%", is left out of the counts, since the owner dropped that check from the skill (a figure more exact than the occasion needs) and filed it to come back.

| | Baseline | Attempt 1 | Attempt 2 |
|---|---|---|---|
| letter-a, keyed leaks repaired of 9 | 1, 0 | 3, 2 | 2, 3 |
| letter-a, the sender's 4 kept sentences changed | 2, 1 | 0, 1 | 0, 0 |
| letter-b, sentences changed of 24 | 3, 3 | 4, 4 | 6, 4 |
| note-a, keyed leaks repaired of 6 (row 6 left out) | 5, 5 | 3, 3 | 6, 5 |
| note-b, sentences changed of 14 | 1, 1 | 2, 0 | 0, 1 |
| facts lost (outside keyed leaks) | none | the checkin's author `kevin_walzer`, in letter-a run 2 | the same, in letter-a run 2 |

- Attempt 1's editor was told to keep every fact a sentence carried, and it kept note-a's restatements and closing summary. Attempt 2 lets it cut a sentence flagged as only repeating or telling the reader nothing, and passes it the reader line.
- In both attempts one run dropped the author's name from letter-a's sentence on vocabulary, reading it as shifting blame onto Kevin. The email as sent keeps the name.
- On letter-b, attempt 2's extra changes are flow rows: "held that set" made "held that set back", the withdrawn patch introduced as one from the first set, the footnote opened with "The patch maps". Like the baseline, it cuts "I noticed" and "I had to admit" in both runs.
- By the stop rule fixed above, attempt 2 still stops on two counts: a fact lost in one run, and more of the email as sent changed.

### The owner's reading, 6 December 2026

The owner read each changed sentence of attempt 2 against its input. On the AI-drafted email he found no problem in the repairs of the hold and of the long bracket. Of the changes to the email as sent, he found no problem in item 2, item 6 or the notifier line. He found two problems: the run that dropped the committer's name, which solves a problem that is not there, and the cut of "I had to admit … either", which leaves the email not answering what Kevin had raised. The second comes from faults' `defensive` score, which a reader without the thread cannot apply to a reply; it is recorded in `../../prose-stethoscope/2026-12-defensive-in-replies/`. He judged these regressions weaker than the gains on the flagged sentences, and attempt 2 shipped as speak-like at commit a90828f2, overriding the stop rule above.

The checks the shipped skill dropped are filed to come back: a figure more exact than its reader needs as issue #284, a substantial claim with no source under the economist profile as #285, faults that span sentences as #286. The defensive score's flags on a reply's answers are #283.
