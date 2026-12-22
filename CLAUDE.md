# Aesop — notes for AI sessions

This repo holds the **AESOP methodologies** (SPAR/SIFTS/TEND/SAGE/SCOPE/PLACE/LAMP/MIND/MOVE/CART/HIRE) and their working data, in
the top-level dirs (almanac, brandreview-mind, contact-graph, correspondence-tend, events,
market-place, matter-cart, pmf-sage, presence-move, scatter-scope, seo-lamp, travel, tests, webworks). These are SOPs written for AI
agents to execute.

The almanac is the exception: it is method only. Its data (the user's profile, the rated
event list, the event cache) lives in the user's own repository and is handed to the sweep
as a data root at run time. Nothing naming the user's cities, interests or decisions
belongs under `almanac/`.

Repository-wide invariants are in `INVARIANTS.md` beside this file, imported below. Each methodology's own `INVARIANTS.md` is imported by that directory's `CLAUDE.md`, so it arrives in context when you work there.

@INVARIANTS.md

`pipelines/` holds methodologies written as pipelines, each stage handing a named thing to the next, one folder each with its own `CLAUDE.md`.

`labs/` holds versions of a methodology that are being compared with each other. Nothing in it is a methodology to follow.

## The git block an agent is handed

Claude Code hands every agent it starts in this repository a git block, unasked: the branch, the status with every untracked file's name, the git user and the latest commit subjects. An agent that has to read someone's work without knowing whose it is, such as a judge ranking one CV among others, learns it from that block, and a writer learns from the commit subjects what is being tested on it.

`CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1` removes the block. It works when it is set on a `claude -p` command, and it cannot be given to a subagent of a session that was started without it, since a subagent runs with its session's environment. Where the work calls for an agent kept from the block, that is a reason for `claude -p` in place of a subagent, and the office's gate on `claude -p` accepts it when the reason says so. A session that was itself started with the variable gives its subagents no block either.

The variable removes the git block and nothing else. The project's notes, the memory index and the plugins' session-start text still reach the agent by either route.

## Authoring AESOPs

Before creating or revising an AESOP, read `authoring/`: it holds the prompt that runs the author-test-fix loop (cases in `tests/NN/`) and a worked example. The rules for how AESOPs are written are in `sop-authoring-rules.md`; they override authoring instincts.

A remark from the owner on something a methodology produced shows a problem; it is not a line to file. The pull is to give each remark a home of its own, a rule in the procedure, a case, an invariant or an entry in an instance's data, so that seven remarks become seven lines (the office's cue for this is Borges, the map drawn at the scale of the empire). Read the remark for the problem it shows, then look for what solves that problem: a rule the methodology already has at a more general level, a step that already settles the matter case by case, a repair to the one output, or nothing. A new line is the answer only where it holds for every instance and every occasion; a rule whose right answer changes with the occasion is not one.

A fault seen where two methodologies meet, or where a methodology meets a consumer's own files, is placed before it is fixed. A fix that writes a record belongs to whoever keeps that record; a fact of one consumer's tools or arrangements belongs in that consumer's files. A fix landed before this is settled tends to move twice. First case: HIRE, where seven of the owner's remarks on drafts were being written into the method as seven cases and rule edits, and none of the seven needed one.

