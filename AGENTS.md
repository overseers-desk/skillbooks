# Aesop — notes for AI sessions

This repo holds the **AESOP methodologies** (SPAR/SIFTS/TEND/SAGE/SCOPE/PLACE/LAMP/MIND/MOVE/CART/HIRE) and their working data, in
the top-level dirs (almanac, brandreview-mind, contact-graph, correspondence-tend, events,
market-place, matter-cart, pmf-sage, presence-move, scatter-scope, seo-lamp, travel, tests, webworks). These are SOPs written for AI
agents to execute.

The almanac is the exception: it is method only. Its data (the user's profile, the rated
event list, the event cache) lives in the user's own repository and is handed to the sweep
as a data root at run time. Nothing naming the user's cities, interests or decisions
belongs under `almanac/`.

Repository-wide invariants are in `INVARIANTS.md` beside this file, imported below. Each methodology's own `INVARIANTS.md` is imported by that directory's `CLAUDE.md` (`AGENTS.md` in a pipeline), so it arrives in context when you work there.

@INVARIANTS.md

`pipelines/` holds methodologies written as pipelines, each stage handing a named thing to the next, one folder each with its own `AGENTS.md`.

`labs/` holds versions of a methodology that are being compared with each other. Nothing in it is a methodology to follow.

## The git block an agent is handed

Claude Code hands every agent it starts here the repository's git block (branch, status with untracked file names, git user, latest commit subjects), from which an agent learns whose repository it is in and what is being worked on. `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1` removes it when set on a `claude -p` command and cannot be given to a subagent of a session started without it, so where the work calls for an agent kept from the block, that is a reason for `claude -p` in place of a subagent.

## Authoring AESOPs

Before creating or revising an AESOP, read `authoring/`: it holds the prompt that runs the author-test-fix loop (cases in `tests/NN/`) and a worked example. The rules for how AESOPs are written are in `sop-authoring-rules.md`; they override authoring instincts.

A remark from the owner on something a methodology produced shows a problem; it is not a line to file. The pull is to give each remark a home of its own, a rule in the procedure, a case, an invariant or an entry in an instance's data, so that seven remarks become seven lines (the office's cue for this is Borges, the map drawn at the scale of the empire). Read the remark for the problem it shows, then look for what solves that problem: a rule the methodology already has at a more general level, a step that already settles the matter case by case, a repair to the one output, or nothing. A new line is the answer only where it holds for every instance and every occasion; a rule whose right answer changes with the occasion is not one.

A fault seen where two methodologies meet, or where a methodology meets a consumer's own files, is placed before it is fixed. A fix that writes a record belongs to whoever keeps that record; a fact of one consumer's tools or arrangements belongs in that consumer's files. A fix landed before this is settled tends to move twice. First case: HIRE, where seven of the owner's remarks on drafts were being written into the method as seven cases and rule edits, and none of the seven needed one.

