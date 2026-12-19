What the researcher is handed. `bin/batches.py prepare researcher` writes its input file (`specs/batches.md`).

- `prompt.md`, its last line naming the result file
- `settling-conditions.md`
- the listings' ids, drawn at random from the rows waiting in the state Read and given in that order, each with the path of its listing file, which it may change
- the `score` conditions in the configuration's order, and the entries of the configuration's `other` and of the applicant profile they name, as they stand
- the configuration's `sources`, for their short names and which of them republish
- the core columns' descriptions from `specs/registry.md`, and the kind's spec (`specs/{kind}.md`) or, for a kind with none, the configuration's `columns`
- the kind's knowledge file, where the kind has one
- `bin/registry.py` and the campaign directory's path, to read the registry and change its rows
- tools to search the web and open pages, and any skill installed for a site it needs to read

Not handed: the methodology, what the applicant weighs and the rest of the configuration, the rest of the applicant profile, other listing files than its own, and the other jobs' prompts.
