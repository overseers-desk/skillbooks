# skillbooks

[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE) [![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-d97757)](https://claude.com/claude-code)

Every book read is a stat permanently raised.

skillbooks is a Codex and Claude Code plugin of crafts your agent keeps. Most read the work cold, the way its next reader will: the editor who never saw the chat, the reviewer who takes no refactor at its word, the colleague who brings you only the questions that are really yours. That cold read is the one thing you cannot do to your own work, because you were in the room. Your agent runs a skill automatically when a request fits its description, or invoke one from the Codex `$` picker or as `/skillbooks:<skill>` in Claude Code.

## The moments it exists for

- An AI-drafted email is competent and reads machine-made: bullet points where a person would write sentences, the session's date presented as "today", a closing offer to answer questions nobody asked.
- A document written across a long conversation goes to a colleague who was not in it, and paragraph two leans on "the approach we discussed".
- A report states a figure with confidence, and you can no longer say which source it came from, or whether the source agrees.
- A rename landed weeks ago, and a test fixture, a CI file, and a doc still describe the world as it was.
- A review ends in a long questionnaire, and the safe fixes sit unapplied among the decisions that are really yours.
- Your agent hits a decision mid-run and stops the whole plan to ask you, when it could have settled safely and kept walking.
- The work continues tomorrow on another machine, and everything this session learned lives in a transcript that will expire.

## Before and after

One pass of `edit-email` over an AI draft (illustrative):

> Hi Alice, I hope this email finds you well! I wanted to reach out regarding the March workshop. Here are the key details: the workshop will take place on Saturday March 14th at 10am. Please don't hesitate to reach out if you have any questions.

becomes

> Hi Alice, the March workshop is confirmed: Saturday the 14th, 10am. If anything is unclear, ask.

## Skills

| Skill | What it does | Category |
|---|---|---|
| **edit-email** | Polish or compose an email so it reads as a person wrote it, not a project: fixes the tells of machine-written mail (to-do lists, session dates, smuggled inferences, a buried lead) and applies a standing like-human-do pass. `--register` picks how the mail is pitched to its recipient; `--voice` picks whose hand it is written in. | Writing |
| **densify** | Shrink a verbose text so every specific (dates, numbers, names, commands, caveats) survives, gated by a cold reader in a fresh context rather than by feel. It densifies rather than summarises: the result goes back where the original stood. Benchmarked against the market: nothing lost, three times the cut of the only rival that also lost nothing ([results](labs/densify/2026-07-densify-gauntlet/results.md)). | Writing |
| **speak-like** | Rewrite a draft so it speaks as an identity (`human`, `director`, any phrase), tuned by manner adverbs (`--warmly`): fresh readers from prose-stethoscope mark the sentences a reader would stumble on, an editor rewrites only those, then smooths the seams. `speak-like human` is the pass for prose that must not read as AI-written. Accepts a judge's findings via `--findings`; optional project profile and dialect target. `--profile economist` edits a report to The Economist editorial standard. | Writing |
| **cold-reader** | Cold-read something written during a conversation, a draft, a page or a code diff, as its reader who has the project but was not in that conversation: every term the writer coined is pointed at where the reader gets it or reported with its spread, and the sections to rewrite whole are named, before you send, publish, or commit. On a diff it also edits the comments in place: restated operation, narrated change, counts in words, duplicated facts and name-dropping go, so a rename fans out into fewer comments; a pointer to the guarding test or the authoritative copy stays, in the form the toolchain checks. | Review |
| **prose-stethoscope** | Listen to a prose draft before it reaches its reader: fresh readers score every sentence for where a share of readers would stumble (a paragraph that leaves them waiting, a missing link, a reference with nothing behind it) or stop trusting it (a total the passage does not support, a defensive or glib line), each with the reader's reason. The writer, who knows what each sentence is for, decides what follows from a row. | Review |
| **this-guy-aint** | Cold-read work written under an assumed identity (`human`, `aussie`, `developer`, `manager`, any phrase) as a fresh reader who is one: believed or not, with the giveaways that leak a non-member. The judge edits nothing; `--speak-like` hands its findings to speak-like for repair and re-judges once. `this-guy-aint human` is the light gate for code comments and short pieces. | Review |
| **quote-me** | Locate the exact source passage behind a claim, run a challenge-and-minimum-edit cycle, and verify the fix with a context-free subagent. Triggered by "quote me". | Verification |
| **nswp-scout** | Scout a codebase for redundant solutions, most sharply one problem solved twice in two vocabularies where neither arm earns its place, and other solutions that answer no live problem. | Codebase audit |
| **drift-scout** | Find the stale debris a refactor, rename, or move left in a codebase's edges: extract each change's retired vocabulary, sweep the periphery, confirm by running, and report only what provably breaks or misleads. | Codebase audit |
| **stub-hunter** | Find the tests that stub the seam they exist to guard: where production decides which store, config, binary or installed copy it uses, and every test replaces that decision, so the suite stays green while the install is wrong. Quotes the stub, the production line it cuts, and the defect it hides; also weighs assertion strength and whether a runner's verdict can disagree with its own count. Detection only. | Codebase audit |
| **other-side** | Work out what an adversary, counterparty or assessor will conclude from what they hold rather than from what we hold: a fresh agent answers from a ledger of the party's information, gated by a checker that knows nothing of our side. | Agent workflow |
| **undercover** | Get the other party's genuine view by running an agent that believes it works for them, in a room that carries nothing of ours: the room is probed before the run and the agent debriefed after it, and a run whose room leaked or whose agent doubted its employer is void. Lists the ways a run looks genuine and is not. | Agent workflow |
| **floor-and-fork** | Sort a pile of review findings into the floor (fixes an agent applies) and the forks (decisions you own), treatment by treatment, so a safe fix is never held hostage to the larger option beside it; then find the few master decisions the rest hang on. The pile's sort; halfway-house takes each surviving fork singly. | Agent workflow |
| **halfway-house** | Tell a decision your agent can safely settle from one that blocks the path: settle it, land the change, file the road not taken, and bring only the true forks to you. | Agent workflow |
| **writing-invariants** | Write or amend a repository's `INVARIANTS.md`: the questions a candidate rule has to pass, the single-line form, and why changing one is the owner's call rather than the author's. | Agent workflow |
| **worklog** | Write a durable WORKLOG in the repository so a session's knowledge survives when its JSONL is gone or you continue the work on another machine or in a fresh session. | Handoff |
| **typst-pdf** | Render a markdown file to PDF with Typst, optionally applying a per-repo template. | Rendering |

## Install

In Codex, install from the marketplace and start a fresh session.

```sh
codex plugin marketplace add overseers-desk/overseers-desk
codex plugin add skillbooks@overseers-desk
```

In Claude Code

```sh
claude plugin marketplace add overseers-desk/overseers-desk
claude plugin install skillbooks@overseers-desk
```

For development, load it from disk without installing (reads the working tree live):

```sh
claude --plugin-dir /path/to/skillbooks
```

## Prerequisites

Reader workflows require subagents with fresh context. **undercover** runs its isolated sessions through Claude Code and requires its own setup token. **typst-pdf** needs [Typst](https://typst.app) on `PATH`.

## License

[MIT](LICENSE).
