What the profiler is handed, for one roster row. `spar::p::prepare_for_pool` (`bin/lib/spar/prompts-1.0.tm`) writes its prompt from `prompt.md`; `spar::ProfileHarness` (`bin/lib/spar/harness-1.0.tm`) adds the prefetched sections and launches it.

- `prompt.md`, naming the path of `procedure.md` beside it, which it is told to follow, with §4.13, §4.15, §4.16, §5, §5.1 and §5.5 pointed to
- `campaign-independent.md`, linked from `shared/`, cited for why the profile holds nothing campaign-bound
- `web-fetching.md`, linked from `shared/`, which the procedure points to for fetching pages
- the row's `contact_name`, `organisation`, `role`, `phone`, `email`, every filled `*_url` column, `s_note`, `p_note`, `discovered_via` and `stem`
- the path of the segment definition, to read its `rating_rubric`, `discovery_criteria` and `scope_note`
- the paths of the file it writes (`segments/{segment}/{stem}.md`), the roster and the sweep record, and the census's source names with each one's status token (or a line saying the segment has no sweep file)
- from the segment definition: for each entry of `platforms`, the paragraph `platform-required.md` or `platform-expected.md`, naming the full path of `knowledge/{platform}.md`; then `platform-mechanics.md`, naming the same folder; for `kinds`, `kinds-guidance.md`; for `no_profile_without`, `no-profile-without.md`
- the browser command the dispatcher resolved
- added by the harness before the call: where the row has a `linkedin_url` and `browser-serialiser` is on the path, the output of its LinkedIn `parse-profile` for that URL; and, where the local mail index holds any, the contact's own messages to us (`spar::dealings`)
- told that the file it writes is its only write surface, to write no TSV, to delegate only to the read-only Explore subagent, and not to commit or inspect git
- `claude -p` on Sonnet, under `--permission-mode dontAsk`, allowed WebSearch, WebFetch, Read, Write, Edit, Glob, Grep, ToolSearch, TodoWrite, Skill, Bash, Agent(Explore) and SendMessage, and denied Agent(general-purpose), Agent(claude), Agent(general), Workflow, Skill(deep-research) and Skill(ot:build-dossier); the paths those tools reach are not limited
- the same session resumed: with `continue.md` after a usage-limit pause; with `finalise.md` after a cost-cap kill, which names the roster as read-only; with `fix-missing.md` when no file was written; and with `fix-validation.md`, carrying the validator's errors, headed by a line naming `knowledge/{platform}.md` when a required platform's skill went unused. The third fix attempt runs on Opus

Not handed: the campaign, its file, fact sources, antifacts, plan block and `p_author` appendix; the approach files; other rows' profiles; and the other jobs' prompts. It writes only its profile; the harness applies its `roster_patch`, `rows_new` and `sources_new` to the roster and the sweep record.
