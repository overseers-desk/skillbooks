# SIFTS Registry Format

**Applies to:** all SIFTS campaigns. The columns of one kind of listing are in that kind's spec (`specs/{kind}.md`), and a campaign's own are in its configuration. Both are appended after the core set.

## File format

One TSV file per campaign. TSV, not CSV — registry fields contain URLs, free-text notes, and comma-separated lists that cause quoting problems with commas. With one row to a line and no quoting, the registry can also be filtered and sorted by line tools, with no parser.

Every row must have an `id` and a `url`. A row without these is not a listing. The file is named `registry.tsv` and lives in the campaign root directory. Do not embed the campaign name in the filename — the directory already carries that context.

**Delimiter and line-break conventions:** Tab (`\t`) separates fields; newline (`\n`) separates rows. Neither may appear inside a field value. When a field needs to represent a line break within its content (e.g. a multi-sentence note), use carriage return (`\r`) instead of newline. Standard tools (LibreOffice, Python `csv` with `delimiter='\t'`, pandas) read `\r` inside a field without treating it as a row boundary.

**Programmatic access:** Read and change the registry through `bin/registry.py`, which takes the campaign directory and SQL statements for a table named `registry`. It reads and writes the file as it is, with no quoting, and holds a lock on it for the whole change, so two writers cannot erase each other's rows; one that goes round it can. It prints how many rows each statement changed. A value holding a tab or a newline is refused. Any other TSV an agent writes or changes for a campaign, such as the limits file, goes through Miller (`mlr`) by column name, not by joining fields by hand, so a missing value stays empty in its own column and does not shift the rest; one that others may write at the same time is changed under a lock on it (`flock`).

**Row order:** Rows carry no order, and whoever reads the registry expects them in any order. A ranking is a sort made when someone looks. It changes whenever a judgement, a formula, a condition or the configuration's grouping changes, so no ranked list is kept as a file beside the registry.

**The shortlist** is such a sort (the methodology, "Shortlist"). `bin/shortlist.py` computes it from the registry and the configuration: it reads each row's `value` by the configuration's order, computes what a column decides, applies the formula, computes the fit from the two figures `fit` holds, drops the rows a condition removes, keeps the best of each group, and prints the top of the list with its stars and fit. No stored column holds the stars, the computed fit or a place on the list, so the same registry gives another list the moment the configuration changes.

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
| 10 | alive | enum: yes/no/unverified | Sweep; Investigate, Target and Submit update | Every phase | Whether the listing is confirmed live |
| 11 | notes_sweep | text | Sweep | Investigate | Free-text observations from discovery |

### Judgement (Fit)

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 12 | value | numbers, comma-separated | Fit | The shortlist | What Fit judged the listing to be worth on each thing the configuration weighs, in the configuration's order. A place Fit has not judged is empty (`0.5,,1`), as is that of a thing a column decides, and places at the end may be left off. A row is scored where this is filled |
| 13 | fit | two integers 0–100, comma-separated | Fit | The shortlist, human review | `subject,role`: how far the listing's subject matter is something the applicant has worked in, and how well the applicant could carry out what the role has to do (`55,48`). Empty until it is judged, which it is only where the row's stars meet the `shortlist` conditions that rest on them alone |
| 14 | notes_fit | text | Fit | Human review | Free-text rationale for the figures in `value` |

### Removal and submission

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 15 | removed_by | text | The programs that settle conditions; Sweep; Investigate | Every phase, the shortlist | The `id`, as the configuration gives it, of the condition that removed the listing. Empty while the listing stands. A `shortlist` condition is not written here |
| 16 | submission_route | text | Sweep | Every phase, Submit | Where a submission is sent, by the kind's or the campaign's list of values where one is given, and `other` where the listing names none of them. The reader fills it for every listing and nothing fills it before, so it also shows that an AI has read the listing |
| 17 | submission_notes | text | Sweep | Submit | The address or form, what it asks for, and any other route the listing offers |
| 18 | attempted_at | ISO date-time with its offset | Submit | Human review | When the last attempt to submit ended, whether it went through or not. Empty until the first attempt |
| 19 | attempt | text | Submit | Human review | The last attempt's outcome, then optionally a colon and a note: `submitted` (the note is the submission ID the publisher or platform gave, or what confirms the submission where none was given), `retry` (it could not be made this time and is to be tried again), or `failed` (it cannot be made, as when the listing has closed). Earlier attempts go in `notes_target` |
| 20 | status | text | Submit (updated over time) | Human review | Progress through the publisher's process, from the first submission on, by the kind's list of stages. Empty before it |
| 21 | notes_target | text | Target, Submit | Human review | Free-text notes on submission preparation and progress |

Columns 12–21 are empty when Sweep writes a row and filled as the listing moves on. Empty columns are expected: work on a listing stops at the condition that removes it, and the columns nothing needed by then stay empty.

## The kind's columns

After column 21 come the columns of the campaign's kind of listing, as its spec lists them, so that every campaign of one kind has a registry of the same shape. A kind with no spec of its own defines its columns in the campaign configuration. Examples for such kinds:

**Grant campaigns** might add: `programme`, `amount`, `deadline`, `eligibility_region`.

**Call-for-papers campaigns** might add: `track`, `deadline`, `acceptance_rate`, `audience_size`.

What a campaign weighs adds no column: it is a place in `value`. A column must not repeat a core column under another name.

## The limits file

Where the kind's spec names one, a TSV beside the registry, one row per limit, with a header row of these columns: `on_behalf_of`, the party as the registry names it, matched ignoring capitals; `limit`, how many submissions it accepts in the period; `days`, the rolling period in days; `stated`, its words, and where and when it states them. How many are used is computed from the registry, and nothing else is kept here.

## Phase notes vs full artefacts

| Phase | Full artefact | Registry column |
|---|---|---|
| Sweep | Registry row; the listing description in the listing file, for a listing it read | notes_sweep: observations from discovery; the columns it fills, and `removed_by` |
| Investigate | The source background in the listing file, and `publishers.jsonl` | The columns research corrects, and `removed_by` |
| Fit | The listing file's Fit section (judgements with rationale) | `value`, `fit`; notes_fit: summary rationale |
| Target | The submission, in the files of what prepares it | notes_target: submission preparation |
| Submit | The submission as sent, with the publisher's confirmation | `attempted_at`, `attempt` (its note holds a question that stopped it), `status`; notes_target: earlier attempts |

## Quality checklist

These assertions apply to the core columns. `bin/registry-check.py` runs them on a campaign directory, together with the checks that follow from the campaign's configuration: every id in the configuration's format, `value` holding no more places than the configuration lists and each filled place a figure on its scale, a column that decides a thing weighed holding an amount on every open row, `fit` two whole numbers from 0 to 100, a column whose values the configuration or the kind's spec lists holding one of them, and every `removed_by` naming one of the configuration's conditions.

1. Every row has a non-empty `id` that is unique within the registry.
2. Every row has a non-empty `url`.
3. Every row has the expected number of tab-separated fields.
4. No two rows that are not closed share the same `url`.
5. Every row with a `fit` also has a `value`.
6. Every row with an `attempt` has an `attempted_at`, and its `attempt` begins with `submitted`, `retry` or `failed`.
