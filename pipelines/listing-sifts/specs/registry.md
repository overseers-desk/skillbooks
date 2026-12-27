# SIFTS Registry Format

**Applies to:** all SIFTS campaigns. The columns of one kind of listing are in that kind's spec (`specs/{kind}.md`), and a campaign's own are in its configuration. Both are appended after the core set.

## File format

One TSV file per campaign. TSV, not CSV — registry fields contain URLs, free-text notes, and comma-separated lists that cause quoting problems with commas. With one row to a line and no quoting, the registry can also be filtered and sorted by line tools, with no parser.

Every row must have an `id` and a `url`. A row without these is not a listing. The file is named `registry.tsv` and lives in the campaign root directory. Do not embed the campaign name in the filename — the directory already carries that context.

**Delimiter and line-break conventions:** Tab (`\t`) separates fields; newline (`\n`) separates rows. Neither may appear inside a field value. When a field needs to represent a line break within its content (e.g. a multi-sentence note), use carriage return (`\r`) instead of newline. Standard tools (LibreOffice, Python `csv` with `delimiter='\t'`, pandas) read `\r` inside a field without treating it as a row boundary.

**Programmatic access:** Read and change the registry through `bin/registry.py`, which takes the campaign directory and SQL statements for a table named `registry`. It reads and writes the file as it is, with no quoting, and holds the registry's lock for the whole change, so two writers cannot erase each other's rows; one that goes round it can. The lock is a `flock` on the campaign directory and not on the file, which each write replaces, and git too where the remote changed it. The programs' own pull holds the lock. A `git pull` made by hand while they work does not: a row written as it replaces the file is lost, and with `--rebase` it takes the file back to the remote's state for a moment. It prints how many rows each statement changed. A value holding a tab or a newline is refused. Any other TSV an agent writes or changes for a campaign, such as a party's spellings joined in the limits file, goes through Miller (`mlr`) by column name, not by joining fields by hand, so a missing value stays empty in its own column and does not shift the rest; one that others may write at the same time is changed under the same lock (`flock <campaign directory> <command>`).

**Row order:** Rows carry no order, and whoever reads the registry expects them in any order. A ranking is a sort made when someone looks. It changes whenever a judgement, a formula, a condition or the configuration's grouping changes, so no ranked list is kept as a file beside the registry.

**The shortlist** is such a sort (the methodology, "Shortlist"). `bin/states.sql` computes it from the registry, the configuration and the limits file: it reads each row's `value` by the configuration's order, computes what a column decides, applies the formula, computes the fit from the two figures `fit` holds, drops the rows a condition removes, ranks the rest, and takes from each party's listings its share of the party's room. No stored column holds the stars, the computed fit or a place on the list, so the same registry gives another list the moment the configuration changes.

## Core columns

Columns are ordered left-to-right by pipeline phase: discovery, judgement, then what removed the listing or followed its submission. A human scanning a row reads the listing's identity first, then progressively later-stage information.

### Discovery (Sweep)

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 1 | id | string (mandatory) | Sweep | All phases | Row identifier. Format defined per campaign (e.g. `J001` for jobs, `G001` for grants). |
| 2 | date_found | ISO date | Sweep | Human review | Date the listing was discovered |
| 3 | date_posted | ISO date | Sweep | Human review | Date the listing was originally published. Extracted from structured data where available. Where the source gives only an interval ("two weeks ago"), the date it implies. Empty if not determinable. |
| 4 | source_name | text | Sweep; Investigate corrects | Investigate, Fit | Who published the listing: the party itself, not the board or platform that hosts it |
| 5 | on_behalf_of | text | Sweep; Investigate corrects | Fit, the shortlist | Whose need the listing states: the party an agent, an intermediary or a platform account published it for, and the publisher itself where it states its own need. Always filled, so listings can be grouped by it |
| 6 | title | text | Sweep | Fit | Listing title as published |
| 7 | location | text | Sweep | Fit | Where the work or the engagement takes place, as the listing gives it |
| 8 | url | URL (mandatory) | Sweep; Investigate replaces a copy's | Whoever opens the listing | Primary URL: the listing at its publisher's, wherever one is known, and a republished copy only until then |
| 9 | source | text | Sweep | Human review | How the listing was found, by a short name kept the same from sweep to sweep. Where several sources found it, each, comma-separated, the one whose URL is kept first; a later sweep that finds it again adds its source |
| 10 | notes_sweep | text | Sweep | Investigate | Free-text observations from discovery |

### Judgement (Fit)

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 11 | value | numbers, comma-separated | Fit | The shortlist | What Fit judged the listing to be worth on each thing the configuration weighs, in the configuration's order. A place Fit has not judged is empty (`0.5,,1`), as is that of a thing a column decides, and places at the end may be left off. A row is scored where this is filled |
| 12 | fit | two integers 0–100, comma-separated | Fit | The shortlist, human review | `subject,role`: how far the listing's subject matter is something the applicant has worked in, and how well the applicant could carry out what the role has to do (`55,48`). Empty until it is judged, which it is only where the row's stars meet the `shortlist` conditions that rest on them alone |
| 13 | notes_fit | text | Fit | Human review | Free-text rationale for the figures in `value` |

### Removal and submission

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 14 | removed_by | text | The programs that settle conditions; Sweep; Investigate | Every phase, the shortlist | The `id`, as the configuration gives it, of the condition that removed the listing, or `same_listing` where the row repeats a listing another row holds (the methodology, "Listings and their identity"). Empty while the listing stands. A `shortlist` condition is not written here |
| 15 | route | text | Sweep | Every phase, Submit | Where a submission goes: a web address (the form's, or else the page a submission is made from), an email address or a telephone number; the page's own words where it names a person and gives no address; `none stated` where it says nothing. The reader fills it after saving the listing file, so a filled route shows that an AI has read the listing |
| 16 | submission | enum: sent/held/tried/closed | Submit; whoever finds a listing closed | Every phase | What happened last to the listing's submission, one of the four words below. Empty where nothing has |
| 17 | submission_at | ISO date-time with its offset | With `submission` | The shortlist, human review | When that happened. A date alone where the time is not known, for which `bin/submission.py` writes that day's noon, and empty only for a `closed` whose day is not known |
| 18 | submission_session | text | With `submission` | Human review | The session that recorded it, by its id, or `user` where a person did |
| 19 | notes_submission | text | With `submission` | Submit, human review | For `sent`, the reference the publisher gave or its words of confirmation; for `held`, what it waits for: on whom and for what; for `tried`, what went wrong, opening with `after <ISO date or date-time>: ` where it is known when it can be tried again; for `closed`, the page's words |
| 20 | status | text | Submit (updated over time) | Human review | Progress through the publisher's process, from the first submission on, by the kind's list of stages. Empty before it |
| 21 | notes_target | text | Target, Submit | Human review | Free-text notes on submission preparation and progress |

### Entry

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 22 | assay | number, or empty | `bin/enter.py`, once, when it enters the listing | `bin/states.sql` | Over the words of the title, their pairs and the places of `location`, how much likelier each was on the listings the campaign wanted than on the others it had read and scored, as logarithms added up (`lib/assay.py`). Empty where the check of the title removed the listing, or fewer than 300 listings were scored, or none was wanted. A listing is opened only where it is empty or above the configuration's `assay.cutoff`, and one in twenty of the others all the same; pages are opened the highest assay first, with one of those kept below the cut-off after every nineteen, then those with none. It stands last, after the kind's columns |

`submission` records what happened, and no column says what follows from it: whether a listing is submitted, may be sent or waits is computed from the row when someone looks.

| `submission` | What happened | What follows |
|---|---|---|
| `sent` | The publisher confirmed the submission | It is submitted, and no other word replaces this one |
| `held` | It waits on someone: an answer, a sign-in, a box only the applicant may tick, or the finding out whether a form that gave no confirmation went | No submission is written for it, and it is not sent, until the hold is released, which empties the four cells. It keeps its place in its party's write share, and takes no send place |
| `tried` | It was not sent, and waits on nobody, as when a site is down or a publisher's limit is reached | It is held until the time its note opens with, or a day after the attempt where it gives none, and then sent again once it has a send place |
| `closed` | The listing was found to take no more submissions | Nothing. Where it is found open again, the four cells are emptied |

`bin/submission.py` writes the four cells, `submission` to `notes_submission`, together; for a `sent` it also fills a `status` that is empty, and writes the record of the sending in the submitter's account (`specs/working-folder.md`). `bin/fetch.py` and `bin/batches.py` write the four where they find a listing closed. Each write replaces the one before.

A registry made before `assay` has none: `bin/states.sql` reads every assay as empty, so every listing waits to be opened, and `bin/enter.py enter` enters nothing. This adds the column and fills it for the listings that wait to be opened:

```
echo "ALTER TABLE registry ADD COLUMN assay; UPDATE registry SET assay = assay(title, location) WHERE state(id) = 'openable';" | bin/registry.py <campaign-directory>
```

Columns 11–21 are empty when Sweep writes a row and filled as the listing moves on. Empty columns are expected: work on a listing stops at the condition that removes it, and the columns nothing needed by then stay empty.

## The kind's columns

Between column 21 and `assay` come the columns of the campaign's kind of listing, as its spec lists them, so that every campaign of one kind has a registry of the same shape. A kind with no spec of its own defines its columns in the campaign configuration. Examples for such kinds:

**Grant campaigns** might add: `programme`, `amount`, `deadline`, `eligibility_region`.

**Call-for-papers campaigns** might add: `track`, `deadline`, `acceptance_rate`, `audience_size`.

What a campaign weighs adds no column: it is a place in `value`. A column must not repeat a core column under another name.

## The limits file

Where the kind's spec names one, a TSV beside the registry, one row per party, with a header row of these columns: `names`, every spelling of the party's name, separated by semicolons (`Mistral; Mistral AI`); `cap`, how many submissions it accepts in the period over all its listings (how often it accepts one for the same listing is no limit of the party's); `days`, the rolling period in days; `stated`, the party's own words, and where and when it states them. `cap` and `days` are whole numbers, or both empty on a row that only joins spellings, and such a party takes the campaign's default. Party names in this file, `on_behalf_of` and `sending.by_hand` are trimmed and compared with Unicode case folding. How many are used is computed from the registry, and nothing else is kept here. `bin/submission.py … limit` sets a party's row or empties its `cap` and `days`, under the registry's lock.

## Phase notes vs full artefacts

| Phase | Full artefact | Registry column |
|---|---|---|
| Sweep | Registry row; the listing description in the listing file, for a listing it read | notes_sweep: observations from discovery; the columns it fills, and `removed_by` |
| Investigate | The source background in the listing file, and `publishers.jsonl` | The columns research corrects, and `removed_by` |
| Fit | The listing file's Fit section (judgements with rationale) | `value`, `fit`; notes_fit: summary rationale |
| Target | The submission, in the files of what prepares it | notes_target: submission preparation |
| Submit | The submission as sent, with the publisher's confirmation | `submission`, `submission_at`, `submission_session`; notes_submission: the confirmation, or what stopped it; `status` |

## Quality checklist

These assertions apply to the core columns. `bin/registry-check.py` runs them on a campaign directory, together with the checks that follow from the campaign's configuration: every id in the configuration's format, `value` holding no more places than the configuration lists and each filled place a figure on its scale, a column that decides a thing weighed holding an amount on every open row, `fit` two whole numbers from 0 to 100, `assay` a number or empty, a column whose values the configuration or the kind's spec lists holding one of them, and every `removed_by` naming a removal condition from `read` or `score` or the word `same_listing`. The checker also reports each undefined shortlist bound.

1. Every row has a non-empty `id` that is unique within the registry.
2. Every row has a non-empty `url`.
3. Every row has the expected number of tab-separated fields.
4. No two rows share the same `url`, those closed or removed as `same_listing` apart.
5. Every row with a `fit` also has a `value`.
6. Every `submission` is one of its four words, and every one but `closed` has a `submission_at`.
7. No row repeats the listing of another, by the identifier a platform gives it in the row's `url` or `route` or on the `Apply:` line of its listing file; each repeat is named with the row that stands.
8. No `route` lacks the listing's own address where the `Apply:` line of its listing file gives it.
9. No two live rows of one party hold the same number of five digits or more, or the same uuid, in an address (`url`, `route` or the `Apply:` line; those at a source that republishes left out), but for two addresses at one site whose paths each have a number the other's has not. A pair named here may be one listing, or two whose addresses hold the number of one place, department or site.
10. Every row with a `route` has its `listings/{id}.md`. The figures in its Fit table agree with the corresponding places in `value` and with `fit`.
