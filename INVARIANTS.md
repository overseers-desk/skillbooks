# Invariants

Rules whose breach is a design change, not a fix; changing one is the owner's decision.

- A skill's frontmatter description carries no example.
- This plugin is public and depends on no private plugin, which a stranger installing this one could not get.
- A skill runs no `claude -p`; where it needs a fresh reader or worker it launches a subagent through an agent type, which can leave out the session's skills, CLAUDE.md and a plugin's start-up text (issue #276), so turning skills or plugins off is no reason for `claude -p`. A lab may use it.
