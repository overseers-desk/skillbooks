What the reader is handed, in one input file that `bin/batches.py prepare reader` writes (`specs/batches.md`).

- `prompt.md`, its last line naming the result file
- `settling-conditions.md`
- the `score` conditions with no `field`, in the configuration's order, and the entries of the configuration's `other` and of the applicant profile they name, as they stand
- the `score` conditions with a `field`, so that it knows which values a program settles a condition on
- the columns it fills: the core columns' descriptions from `specs/registry.md`, the kind's spec (`specs/{kind}.md`) or, for a kind with none, the configuration's `columns`, and the configuration's `values`, `currency` and `units`
- the kind's knowledge file, where the kind has one
- the batch's listings: for each, its registry row and the page as `bin/fetch.py` saved it, its lines numbered, marked where it is a copy
- the keys of the result file's lines

Not handed: the methodology, what the applicant weighs and the rest of the configuration, the rest of the applicant profile, the registry beyond its rows in the batch, other listing files, and the other jobs' prompts. It has no tool but reading its input file and its file-writing tool for its result.
