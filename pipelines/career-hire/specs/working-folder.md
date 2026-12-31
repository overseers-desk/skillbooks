# The working folder

The candidate keeps their candidate file and provenance in their repository. The settings locate these inputs and the working directory. Each application has its own folder under `applications`. Use the posting identifier for the first run, then append `-2`, `-3` and so on. Different identifiers have separate folders. A registry can relate them. HIRE leaves submission choices to the caller.

The batch writes in place under a hidden name such as `.J1234.writing` and renames the directory to `J1234` when the deliverables are ready. An interrupted attempt stays hidden. A reader given a prompt sees only its own question. The writer has this application and a separate room with filtered inputs and a bench. The relay’s dispatches and temporary skill files stay outside both.

| Place | What the run records |
|---|---|
| `01-brief/01-brief.md` | Posting, reader, candidate facts and sources. Append assumptions here with confidence, basis, what depends on them and the candidate’s mark. |
| `02-approaches/01-approaches.md` | The three openings, shared outline and writer’s notes. The runner appends the tally and decision. |
| `02-approaches/` alongside that record | One numbered reply per judge who answered, with the two versions in the order shown and the vote. |
| `03-drafting/` | 01 first draft with selection, 02 sentence table, 03 common-sense reply, 04 revision with decisions, 05 fresh judge’s reply, 06 revision with source checks, 07 sentence table, 08 last draft and remaining concerns. |
| Application root | The editable dated Markdown and its PDF. Only the CV between the draft’s markers goes to readers and typesetting. The Markdown closes with a production credit. |

The writer uses the headings and markers in its turns. Each revision starts with the preceding CV and a fresh space for notes. Keep the skill’s TSV untouched. The runner puts known HIRE version, run and author model in Markdown front matter. The assessed draft also records the skill version, reader model, modules, reader facts and run count. The register across applications is the set of assumptions tables in the briefs.

For a run by hand, create the application folder and run `bin/examine.py step 1` with the title, listing location, advertisement, party, sources and skill. Supply `--writer` and `--judge` where known. Continue the same writer with each instruction printed. Use `--renderings` for the template replacements the readers need.
