# Invariants

Rules whose breach is a design change, not a fix; changing one is the owner's decision.

- A skill's frontmatter description carries no example.
- This plugin is public and depends on no private plugin, which a stranger installing this one could not get.
- A skill runs no `claude -p`; where it needs a fresh reader or worker it launches a subagent through an agent type in `agents/`. The reasons that seem to call for `claude -p` do not hold: a plugin's start-up text does not reach a subagent, and it does reach `claude -p` whatever flags are passed; the skill list is gone when the agent type's `tools:` line leaves out Skill; the tools are only those `tools:` names; CLAUDE.md is left out by `omitClaudeMd: true`; the model and effort are set by `model:` and `effort:`. A lab may use `claude -p`.
