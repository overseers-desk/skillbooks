What the scorer is handed. `bin/batches.py prepare scorer` writes its input file (`specs/batches.md`).

- `prompt.md`, its last line naming the result file
- its list of ids, which `bin/batches.py prepare scorer` drew at random from all the rows waiting for Fit and gives in that order, each with the path of its listing file, which it may change; the scorer does not choose its own rows
- the configuration's `value.weighs`, each thing with its guidance and scale, in the configuration's order and with its retired places marked
- the configuration's `chance.tags`
- the configuration's `currency`, `rates` and `units`, and the entries of its `other` that bear on a judgement, and the applicant profile entries they name
- the applicant profile: the files `applicant_profile` lists, by their paths
- `bin/registry.py` and the campaign directory's path, to read and change its rows

Not handed: the methodology, the formula, the factor and every condition (nothing computed from its judgements, and no floor it could score towards), the registry beyond its own rows, other listing files, the listings' pages, web search, and the other jobs' prompts.
