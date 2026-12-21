What the challenger is handed, for one pass over one contact's draft. `spar::a::prepare_for_pool` (`bin/lib/spar/prompts-1.0.tm`) writes its template from `prompt.md` and `factcheck.md`; `spar::ApproachHarness` (`bin/lib/spar/harness-1.0.tm`) fills in the rest and launches a new session for each pass.

- `prompt.md`, which addresses it as the recipient of the message
- today's date
- the contact's profile file as text, front matter included; where there is none, the roster's `p_note` and `s_note`
- the prior correspondence the author's mail search found by the contact's email, where it found any; or a line saying the mailbox could not be searched
- the current draft, all of whose messages it is told reached it in order
- `factcheck.md`, pointing at the campaign file (its `segments.{segment}` block and `usps` registry), at the fact sources, to open only where a `usps` entry's `rests_on` names one, and at the antifact file, to read in full where the campaign names one
- the campaign's `prompt_appendices.a_challenger`, appended where set
- told to return a CSV row per sentence, its reaction, `REPLY_PCT`, any `FACTCHECK` lines and a `VERDICT` line
- `claude -p` on Sonnet (the `CHALLENGER_MODEL` line its preparer writes), with `--dangerously-skip-permissions`, so every tool is open to it and the paths those tools reach are not limited

Not handed: the procedure, the author's prompt and rationale, earlier drafts and earlier passes' responses, the roster, and the other jobs' prompts. It writes nothing the harness reads but its output, which the harness saves and hands to the author.
