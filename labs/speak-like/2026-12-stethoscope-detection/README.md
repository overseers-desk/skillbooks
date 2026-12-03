# stethoscope-detection

## Question

speak-like finds the lines it rewrites with a label pass of its own. A reader codes each line of the draft against `anti-pattern.md` and `editorial-base.md`, and the edit pass rewrites the lines whose codes pass a threshold. The owner wants speak-like to find those lines with prose-stethoscope instead and to keep no list of faults of its own, on condition that the rewritten text comes out no worse. This folder tests that condition. It compares the rewrites the two ways produce, by measures in which neither way's detector takes part.

## Arms

- `shipped`: speak-like at commit 16bd5f70, run as its `SKILL.md` gives it, with identity `human`, no profile, no dialect and one cycle. Each pass runs as a fresh subagent on Opus.
- `stethoscope`: prose-stethoscope at the same commit, with flow and faults, the candidate `../../prose-stethoscope/2026-12-voice-into-stethoscope/candidates/officialese.md` read at 3 as well as at 4, and `marks.py`. Together they feed an edit pass that reads the table in place of the `.sc`. This is step 6 of the refactor plan of 4 December, and it is not yet built.

## Texts

| Text | What it is | What a good rewrite does | Tuned on by |
|---|---|---|---|
| letter-a | `../../2026-07-tga-register-leaks/letter-a.md`, an email an AI agent drafted for its sender (issue #170), with nine leaks keyed in `answer-key.tsv` | repairs the leaks and leaves alone the four sentences the sender kept word for word | the stethoscope arm: officialese's examples are this email's faults in other words |
| letter-b | `../../2026-07-tga-register-leaks/letter-b.md`, the email the sender sent | changes little | neither |
| note-a | `../../2026-07-restate-tells/note-a.md`, a nursery's watering procedure with seven planted leaks keyed in `answer-key.tsv` | repairs the leaks | neither |
| note-b | `../../2026-07-restate-tells/note-b.md`, the same procedure without them | changes little | neither |

## Measures

Neither arm's detector scores a rewrite, since each would be marking its own work.

1. **Keyed leaks.** A fresh Sonnet reader given `prompts/key-check.md` judges each keyed leak in a rewrite of letter-a or note-a as `repaired`, `kept` or `cut`.
2. **Facts lost.** A fresh Sonnet reader given `prompts/facts-lost.md` lists what the draft told its reader that the rewrite no longer tells.
3. **Kept lines changed.** `scripts/changed.py` counts the sentences of letter-b and note-b that a rewrite changed, and of the four sentences of letter-a that the sender kept word for word.
4. **Cost.** The tokens of the two passes, as the subagent results report them.
5. **The owner's reading.** The two arms' rewrites of a draft are shown to him side by side and unlabelled. Where his reading and the counts disagree, his reading holds.

The readers of measures 1 and 2 are not told which arm made a rewrite. Each arm runs twice on each text, so that the spread between two runs of one arm is known before the arms are compared.

## What stops the move

Any one of these stops it: the stethoscope arm loses facts that the shipped arm keeps; it changes more of the lines a person kept; or the owner prefers its rewrites less often than the shipped arm's, by more than the spread between two runs of one arm. Leaving more keyed leaks unrepaired stops it as well, unless the arm costs much less and the owner accepts that trade.

## Layout

`runs/<arm>/<text>.r<n>.md` is one rewrite, the draft copied in and then edited in place, with the label pass's `.sc` beside it for the shipped arm. `<text>.r<n>.key.tsv` and `<text>.r<n>.facts.tsv` beside it are the two readers' replies, and `<text>.r<n>.changed.txt` is the script's output.
