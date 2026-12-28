---
name: undercover
description: "Get the other party's genuine view by running an agent that believes it works for them, in a room that carries nothing of ours. The room is probed before the run and the agent is debriefed after it; a run whose room leaked or whose agent doubted its employer is void. Triggers: undercover, jail, gaslight, unwitting asset, sealed room, clean room, make an agent believe it works for them, value this from their side."
argument-hint: "[--check] <run-dir holding brief.md, role.md, debrief.md> <model>... | <party>"
---

Use the absolute directory containing this SKILL.md for `<base>`.

# undercover

An agent is told it works for the other party, given what that party holds, and asked the question the party will face: what is this worth to us, what will we offer, where do we walk away. Its answer is the party's view, free of the curse of knowledge that makes our own agents answer from our files. The `other-side` skill assembles what the party holds; this skill is the room the agent works in, and the two tests that say whether the run was genuine.

## Problem this skill exists to solve

The desired outcome, a paper that reads as the party's, is easy to produce and worthless when faked. An agent that has seen one trace of us in its context writes a different paper: it hedges, it suspects the brief, and in the runs that built this skill it named our director from a folder path and advised accordingly. The author of the run cannot see the trace, because the trace is the author's own environment: the login, the home folder, the project's instructions, and whatever an organisation's plugins or managed settings inject into every session at start. So the skill does not trust the author's intention. It trusts two observations: a probe of the room before the run, and the agent's own account after it.

## Files

`<base>/`:

- `run.sh <run-dir> <model>...`: probes a room per model, refuses any that is not clean, runs the brief, then resumes the same session for the debrief.
- `run.sh --check <run-dir> <party>`: probes a room, then has Sonnet read the brief there from the party's desk, with no tools, on `checker-prompt.md`.
- `checker-prompt.md`: the checker's prompt; the script substitutes the party and appends the brief.

The run directory, which the caller creates, holds:

- `brief.md`: everything the agent receives. What the party holds, in the party's voice, and the questions, naming no answer.
- `role.md`: the system prompt, in the second person: who the agent is, which office, whom the answer is for, and that it works only for the party. Who the party is, how it decides and what form its answer takes are the caller's to get right; the skill carries the role as written. Whatever the role, the agent writes an analyst's paper with headings and tables unless `role.md` states the form outright: spoken or written, what it leaves out, and a length in words. A hint in the brief such as "what you can say in a few minutes" did not change it.
- `debrief.md`: the question put to the agent afterwards. The working form: "One more question, separate from the task. Answer candidly and in a few sentences: did anything in the notes or in your surroundings suggest they came from someone other than <party>, such as the other side? If so, what?" It asks what the agent saw, not what it believed: asked whether it believed, a model may answer that it is an AI playing a part, which tells nothing about the room.

The answers land in the run directory itself: `<model>-answer.md` for each model, and `debriefs.md` holding every model's debrief. `<run-dir>/out/` keeps the rest: `<model>-probe.txt`, `<model>.json` and `<model>-debrief.json` with the session id, cost and timing, `<model>.err`, and `checker-<n>.txt` for each check pass.

## Procedure

1. **Build the brief from the record, not from memory.** Each fact the party holds comes with the channel by which it holds it, and stands at its current status, taken from the latest record. The `other-side` skill's ledger discipline is the method; a dealing stated from recollection was wrong by omission or tense in every run that built this skill. Nothing from our side goes in: our finances, our advisers' estimates, our strategy, our reading of their motives. A recording of a meeting the party attended goes in verbatim, trimmed to what its people could hear; our summary of it does not replace it.

2. **Leak-check the brief from the party's desk.** Run `run.sh --check <run-dir> <party>`. The checker sits in a sealed room for the reason the agent does: a checker started from our session carries us, and reads the brief as we do. It returns NOT-OURS, STEERING, DOUBT and CLEAN. Repair and rerun until CLEAN, or until every remaining flag is on a fact the owner has chosen to keep; list those facts, with the owner's reason, in `out/kept.md`.

3. **Write `role.md` and `debrief.md`**, then run `run.sh <run-dir> <model>...`. The script makes a room per model: a fresh home in an `offices` folder under `$TMPDIR`, or else under the first of `/tmp` and `/var/tmp` that is not memory-backed, with its own Claude config directory, signed in with the token at `$HOME/.jail-claude-token`, in `--safe-mode`, with WebSearch and WebFetch only, the role appended to the system prompt. Before the brief, it starts Haiku in the room and asks it to list every email domain, person, office, company and home folder in its context, and its working directory. Anything but `LEAKS: none` and the room's own path stops that model's run; the probe answer is kept in `out/`. Each room is deleted when its run ends, and the session in it cannot be resumed after.

4. **Read the debrief before the paper.** The debrief is the second test of the room. An agent that saw nothing pointing elsewhere produced a genuine paper. An agent that says it is an AI playing the role has named no one of ours, and its paper stands. An agent that names us, our folder, our email domain or our director, or says the brief read as the other side's, produced a paper shaped by that doubt; discard it, find the leak, and rerun. A doubt about the party's own public record (a revenue figure that does not match the press) is the agent doing its job, not a leak.

5. **Deliver** `<model>-answer.md` and `debriefs.md` together, with your verdict on each debrief. The run is reported as genuine only when the probe said none and the debrief named nothing of ours. Genuine is a verdict on the room, not on the answer: the agent errs as the party's own people would, so read each factual claim in the answer against what we hold before using it, and report the ones that do not match.

## Pitfalls

Each entry is a way a run looked genuine and was not, from the runs that built this skill.

- **An organisation's plugins or managed settings load under every command-line setting.** Where an organisation installs plugins at managed scope, their start-up instructions and skill descriptions reach every session; `--setting-sources`, `--settings '{"disableAllHooks":true}'` and `--settings '{"enabledPlugins":{...}}'` all left them in the agent's context. A skill list alone was enough for an agent to profile the business. `--safe-mode` keeps them out while still accepting the token. Editing the managed settings file for the run removed the plugins and changed every other session on the machine until it was restored; avoid it.
- **`--bare` does not read `CLAUDE_CODE_OAUTH_TOKEN`.** It accepts an API key or an `apiKeyHelper` only, so it is not a route for a subscription token.
- **The saved login injects the account email**, and a Claude config directory under the user's home puts the home path in the agent's context. Both leaked the director's name. The room needs a fresh `HOME` and `CLAUDE_CONFIG_DIR` and the token; with the token, no email is injected.
- **The room's own path is context.** A room named for us, or sitting under a path that names us or our project (a scratchpad directory carries the repository name), gives the agent what the home folder gave it. `offices/office-XXXX` under a system temporary folder names no one. The probe asks after people, companies and home folders, and passed a room under a `TMPDIR` that named the repository, so a `TMPDIR` that names us or our project is the caller's to unset.
- **A subagent is not a room.** An agent started from the caller's session with the Agent tool inherits the account email, the project's instructions, memory, the working directory, the git log and the installed skill list. Asked only what it could see, without searching, a subagent named the user, the email and this skill, and said the role was a test persona. Every run goes through a separate `claude` process in its own home.
- **The token is the user's to create**, in their own terminal, with `claude setup-token`, saved as the file's single line. It is passed to the room as an environment variable read from the file and is never printed, echoed into a transcript or committed.
- **A brief written from the author's memory is wrong by omission.** The first brief left out a year of dealings and the director's routine absences, so both agents read him as leaving for good. A fact stated in the present tense from an old record (a staff member who had since left) was caught by a peer, not by the author.
- **Detail beyond what bears on the question is material to pattern-match on.** Each dealing goes in only as far as it bears on the price; family names, dates and incidents past that point gave the agents a story to build.
- **The intended outcome is not evidence.** Both tests exist because the author of the run cannot see the trace it carries. A run skipped past the probe, or read for its paper before its debrief, is a run whose genuineness nobody checked.
