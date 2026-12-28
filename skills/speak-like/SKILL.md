---
name: speak-like
description: Before drafting prose for a reader other than the user, read its Writing mode. Explicit /speak-like <identity> rewrites a draft as that identity, sentence by sentence where fresh readers stumble; `speak-like human` strips AI tells; `--profile economist` edits a report to The Economist's standard for a reader outside the project.
argument-hint: <identity> [manner flags] [--reader "<who reads it>"] [--profile <name|path>] [--dialect <varieties>] [--findings <path>] [--two-pass] <draft-path>
---

Use the absolute directory containing this SKILL.md for `<base>`. In Codex, launch each fresh agent without conversation history (`fork_turns: "none"` where available). Use the configured model and give the agent the instructions after the front matter of `<base>/../../agents/speak-like-editor.md` with its first prompt path.

# speak-like

The writing skill. It rewrites a draft so the text speaks as the given identity (a human, a director, an aussie developer), rewriting the sentences fresh readers stumble on, and any paragraph a tired reader could not get through, and leaving the rest alone. It is the counterpart of `this-guy-aint`, which judges and edits nothing; this one writes. The two compose through a findings file, described below.

`speak-like human` is the most common invocation: remove what a person would not have written. It works on any prose a model emits: documentation, posts, release notes, messages, briefs.

## Writing mode

Prose a person other than the user will read is drafted without the em dash and without the signal words that `python3 <base>/../prose-stethoscope/marks.py --list signal-word` prints: words a model drifts toward when it tries to improve a text. Read that list, then draft. That is all of writing mode; the procedure below runs only on an explicit `/speak-like`.

In scope: email, chat and social messages, posts, letters, release notes, publications, code comments and docstrings. Out of scope: the reply to the user, dictation and transcription, and text one AI writes for another (memory, plans, worklogs, prompts, briefs, issue bodies).

## Invocation

```
/speak-like human release-notes.md
/speak-like director --warmly --reader "the board, who have read last quarter's update" board-update.md
/speak-like aussie developer --tersely --profile docs/style.md notes.md
/speak-like --profile economist report.md
```

The identity is every word before the first flag or path, compound as spoken (`aussie developer`). With no identity given, assume `human`. The identity says who writes; `--reader` says who reads and what they hold before the draft. Without `--reader` the draft is read by someone who comes to it fresh, and the summary says so.

Any flag that is not reserved (`--reader`, `--profile`, `--dialect`, `--findings`, `--two-pass`) is a **manner adverb**: `--warmly`, `--tersely`, `--formally`. Manner calibrates the writing within the identity: warmth from a director, not warmth plus costume.

## Problem this skill exists to solve

A model writing prose leaves fingerprints: a thing standing where the person who acted should be, a sentence that winds on after it should have stopped, a glib or defensive line, vocabulary that surged after late 2022. A reader who senses these stops trusting the text. Prose written under an assumed identity leaks in subtler ways: tourist vocabulary, overglossing, confidence in the wrong places. The job is to remove what the identity's real member would not have produced, without flattening the writing into something a model would equally have made, and without adding identity markers, because a costume worn at the reader is itself a leak.

A single sweeping rewrite cannot do that, because it cannot tell a sound sentence from a faulty one and rewrites both. So the acts are separate. Fresh readers from `prose-stethoscope` read the draft and score each sentence for where its reader would stumble, and a script finds the marks a search can see. An editor then rewrites the sentences they point at and smooths the seams. The readers aim the editor; they do not pass a verdict on the text. Verdicts belong to `this-guy-aint`.

## Procedure

The draft must already be a file on disk, so that no step reads a shortened copy.

1. **Read.** Run `prose-stethoscope` on the draft as its `SKILL.md` describes in steps 4 and 5, with `--reader` set to the reader line: `--reader`'s value, or else the profile's reader line where a profile gives one. Keep the table it prints in a file in your scratchpad.
2. **Marks.** Run `python3 <base>/../prose-stethoscope/marks.py <draft>` and keep its output in a file beside the table.
3. **Copy.** Keep a copy of the draft as it was, beside it as `<name>.orig.<ext>`, until the user accepts.
4. **Edit.** Write the editor's prompt file: `<base>/edit-prompt.md` with `$IDENTITY` the identity, `$MANNER` the manner adverbs or `(none)`, `$FILE` the draft's absolute path, `$READER` the reader line or `someone who comes to the draft fresh`, `$TABLE_PATH` and `$MARKS_PATH` the two files, `$PROFILE_PATH` the `--profile` path (for a name, the shipped `<base>/profile-<name>.md`) or `(none)`, `$DIALECT_TARGETS` the `--dialect` value or `(none)`, and `$FINDINGS_PATH` the `--findings` path or `(none)`. Save it with a name ending `.prompt` and launch this plugin's `speak-like-editor` agent with its path as the whole message. It rewrites every sentence flagged by `faults` or `construction` and every mark, acts on `flow` rows only where the draft's reader would stumble, cuts a sentence flagged as only repeating or telling the reader nothing, then smooths the seams, rewrites any paragraph that fails its two reader tests, and writes the draft back.
5. **Review gate.** Answer any question the editor left from what you hold, such as the conversation or the project, never by inference, and write the answer into its sentence; leave the rest as questions for the author. Then show the user the summary below. Nothing is committed until the user accepts.
6. With `--two-pass`, read and edit the revised draft once more, to catch what the first edit surfaced.

### Summary report

```
## Revision summary

Reader: <the reader line, or "fresh, no reader given">
Sentences rewritten:   <n>   (faults <n>, construction <n>, marks <n>, flow <n>, whole-draft <n>)
Rows left:             <n>
Questions for author:  <n>

### Sample edits
  3.1  construction: "an act of re-reviewing, not the sender, triggered the hold"
       BEFORE: ...   AFTER: ...

### Questions for the author
  9.1  ...
```

Then ask: accept these edits? On accept, delete the `.orig` copy; committing the draft is the user's act. On reject, restore the draft from the `.orig` copy.

## Composing with this-guy-aint

Two flows, one interface (the findings file):

- **Repair (detect, then write).** Driven from the detector: `this-guy-aint <identity> --speak-like <identity> [manner] <draft>` judges first, hands its findings here as `--findings`, and re-judges once. See that skill.
- **Compose, then gate (write, then detect).** After speak-like rewrites under an identity other than `human`, the standing convention is to run `this-guy-aint <identity>` on the result before handover. The judge is always fresh and is never told a rewrite happened.

## Profiles and dialect

A project adds its house standard through `--profile`: a file of rules the editor rewrites to, which may also give the reader line for the read. A name given to `--profile` picks a profile shipped here: `economist` is The Economist's editorial standard, read for a global generalist outside the project. `--dialect` names the target language variety, or varieties, and the editor brings the draft into it.

## Files

`<base>/`:

- `edit-prompt.md`: the editor's prompt
- `profile-economist.md`: the shipped `economist` profile, thirteen rules from *The Economist Style Guide*

The editor runs as `<base>/../../agents/speak-like-editor.md`, a fresh agent that reads only its prompt file and the files it names. It judges the draft on the page, not on the intent the calling context remembers.
