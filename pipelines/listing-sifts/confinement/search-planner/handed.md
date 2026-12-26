What the search planner is handed, for one source.

- `prompt.md`, its last line naming the result file
- the source's entry in the configuration's `sources`
- the configuration's choices about where and what the applicant would submit to (its `kind`, the conditions, and any `other` entry on places or terms), and the applicant profile's entries they name, as they stand
- the kind's knowledge file, where the kind has one
- where a skill is installed for the source's site, that skill's own account of how its search behaves
- the report of each search the source's last sweeps made, as `bin/fetch.py search` wrote it: its parameters, how many listings it returned (`returned`), how many an earlier search of the same sweep had brought (`earlier`), how many were new to the registry (`new`), and why it stopped
- the schema's entry for `sources` (`specs/campaign-schema.json5`)
- the configuration file, `campaign.json5`, which it changes only at the source's `searches` and the `unconfirmed` list, and keeps JSON5, its comments included

Not handed: the methodology, what the applicant weighs, the registry and the listing files, and the other jobs' prompts. Planners writing into one configuration are run one after another.
