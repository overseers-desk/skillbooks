# Invariants

Rules whose breach is a design change, not a fix; changing one is the owner's decision.

- A skill's frontmatter description carries no example.
- This plugin is public and depends on no private plugin, which a stranger installing this one could not get.
- A skill runs no `claude -p`; where it needs a fresh reader or worker it launches a subagent through an agent type in `agents/`. Each reason that seems to call for `claude -p` fails on a mechanism. A plugin's start-up text: a plugin adds it through `SessionStart` hooks, which Claude Code does not run when a subagent starts, and does run in every `claude -p` session, whose flags unload no plugin. The skill list: it is sent only to an agent that holds the Skill tool, and an agent type whose `tools:` line leaves Skill out holds neither. Unwanted tools: `tools:` is the whole list of what the subagent may call. CLAUDE.md: `omitClaudeMd: true` in the agent type keeps it out of the subagent's context. Model and effort: the agent type's `model:` and `effort:` lines set them. What still reaches a subagent is a plugin's hooks on tool calls, and they reach `claude -p` as well. A lab may use `claude -p`.
