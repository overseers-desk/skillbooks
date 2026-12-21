What the author is handed, for one contact. `spar::a::prepare_for_pool` (`bin/lib/spar/prompts-1.0.tm`) writes its prompt from `prompt.md`; `spar::ApproachHarness` (`bin/lib/spar/harness-1.0.tm`) adds the mail section and launches it, and resumes the same session for revision, assembly and fixes.

- `prompt.md`, with a numbered list of files to read before drafting:
  - the path of `procedure.md` beside it, §4.1 to §4.5 to read and §4.6 to skip
  - the paths of the campaign's fact sources, to read in full
  - the path of the contact's profile; where there is none, a line to treat the contact as yield 0 and work from the roster notes
  - the campaign file's path, to read its `segments.{segment}` block (`message_goal`, `objective`, `first_ask`, the USP framings, any subsegments), and the segment definition's path
  - the antifact file's path, where the campaign names one
  - the campaign principles file's path, where the campaign names one
- `campaign-independent.md`, linked from `shared/`, which the procedure cites for why warmth and angles are no part of a profile
- the contact's roster row inline: name, organisation, role, phone, email, LinkedIn, Facebook, star rating, `p_note` and `s_note`
- the channel description, the sender line, today's date and the language instruction
- added by the harness before the call: the output of `courier list` and of its search for the contact (by email, then by name and organisation in subject lines), or a line saying the mail search did not run and why
- the campaign's `prompt_appendices.a_author`, appended where set
- told to write no files while drafting, and to return its rationale and draft between markers
- after a challenger pass that ends REVISE, `revise.md`, carrying that pass's whole output
- then `assembly.md`, carrying the contact line, the first draft, every challenger response, every revision, the final draft, the challenger's model and the path of the approach file it writes; the campaign's `prompt_appendices.a_assembly` is appended where set
- where the approach file fails validation, `fix.md`, carrying the validator's errors, the file's path and the roster email
- `claude -p` on Sonnet, or on the model `SPAR_AUTHOR_MODEL` named when the prompt was prepared; the third fix attempt runs on Opus. It runs with `--dangerously-skip-permissions`, so every tool is open to it and the paths those tools reach are not limited

Not handed: the challenger's prompt, the sweep record, the roster file, other contacts' profiles and approach files, and the other jobs' prompts. The harness applies the approach file's `roster_patch` to the roster and stamps the models and the profile hash into the file.
