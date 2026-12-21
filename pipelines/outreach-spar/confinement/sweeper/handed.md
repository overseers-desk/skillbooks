What the sweeper is handed, for one source of one segment's census. `spar::s::prepare_for_pool` (`bin/lib/spar/prompts-1.0.tm`) writes its prompt from `prompt.md`; `spar::SweepHarness` (`bin/lib/spar/harness-1.0.tm`) launches it.

- `prompt.md`, naming the path of `procedure.md` beside it, with §6, §8 and §10 pointed to
- `web-fetching.md`, linked from `shared/`, which the procedure points to for fetching pages
- the segment's key and the round number
- the paths of the segment definition (`segments/{segment}.yaml`) and of the sweep record (`segments/{segment}.sweep.yaml`)
- where the segment definition names a market family in `sweeper`, the path of `sweeper-{family}.yaml`, if that file exists
- with a campaign, the campaign file's path, given as context and not as a target list; with none, a line saying no campaign is attached
- its source's `name`, `type`, `url`, `status` and `note`, from the sweep record
- the stems the roster already holds (or a line saying the roster does not exist yet), the roster's column names, and the roster's path, which it is told is read-only
- the path of the file it writes, `{stem}-return.md` in the run's logs folder
- a line on cost: the campaign's `worker_cost_cap_usd` where it sets one, and otherwise a line to work the source to its end
- the browser command the dispatcher resolved, and the path of the folder holding the platform files (`knowledge/`), to read `{platform}.md` there before a platform page
- `claude -p` on Sonnet (the `MODEL` line its preparer writes), under `--permission-mode dontAsk`, allowed WebSearch, WebFetch, Read, Write, Edit, Glob, Grep, ToolSearch, TodoWrite, Skill, Bash, Agent(Explore) and SendMessage, and denied Agent(general-purpose), Agent(claude), Agent(general), Workflow, Skill(deep-research) and Skill(ot:build-dossier); the paths those tools reach are not limited
- where the harness cannot apply its file, the same session resumed with `fix.md`, carrying the harness's errors and the file's path; the third attempt runs on Opus

Not handed: the profiles, the campaign's fact sources, antifacts and plan, the approach files, the other sources' prompts, and the other jobs' prompts. It writes only its return file; the harness writes its rows to the roster and its status, control, probe, round and escapes to the sweep record.
