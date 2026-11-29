# SIFT Registry Format

**Applies to:** all SIFT campaigns. The columns of one kind of listing are in that kind's domain document, and a campaign's own are in its configuration. Both are appended after the core set.

## File format

One TSV file per campaign. TSV, not CSV — registry fields contain URLs, free-text notes, and comma-separated tags that cause quoting problems with commas. With one row to a line and no quoting, the registry can also be filtered and sorted by line tools, with no parser.

Every row must have an `id` and a `url`. A row without these is not a listing. The file is named `registry.tsv` and lives in the campaign root directory. Do not embed the campaign name in the filename — the directory already carries that context.

**Delimiter and line-break conventions:** Tab (`\t`) separates fields; newline (`\n`) separates rows. Neither may appear inside a field value. When a field needs to represent a line break within its content (e.g. a multi-sentence note), use carriage return (`\r`) instead of newline. Standard tools (LibreOffice, Python `csv` with `delimiter='\t'`, pandas) read `\r` inside a field without treating it as a row boundary.

**Programmatic access:** Use a tool that writes TSV without CSV quoting, such as `sqlite3`. A tool that applies CSV quoting to its output corrupts fields that contain double quotes.

**Row order:** Rows carry no order, and whoever reads the registry expects them in any order. A ranking is a sort made when someone looks. It changes whenever a dimension, a threshold or a ruling changes, so no ranked list is kept as a file beside the registry. The core columns keep their positions, so a sort can name them by number: 1 `id`, 5 `title`, 9 `alive`, 11 `stars`, 12 `pct`, 16 `decision`. The twenty highest-ranked listings that are alive and not skipped, by stars and then pct:

```
tail -n +2 registry.tsv | awk -F'\t' '$9 != "no" && $16 != "skip"' | sort -t$'\t' -k11,11gr -k12,12nr | head -20 | cut -f1,5,11,12
```

## Core columns

Columns are ordered left-to-right by pipeline phase: discovery, scoring, then disposition. A human scanning a row reads the listing's identity first, then progressively later-stage information.

### Discovery (Sweep)

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 1 | id | string (mandatory) | Sweep | All phases | Row identifier. Format defined per campaign (e.g. `J001` for jobs, `G001` for grants). |
| 2 | date_found | ISO date | Sweep | Human review | Date the listing was discovered |
| 3 | date_posted | ISO date | Sweep | Fit, human review | Date the listing was originally published. Extracted from structured data where available. Empty if not determinable. |
| 4 | source_name | text | Sweep | Investigate, Fit | Who published the listing (employer, funder, conference, procuring authority) |
| 5 | title | text | Sweep | Fit, Target | Listing title as published |
| 6 | location | text | Sweep | Fit | City, country, or "Remote" |
| 7 | url | URL (mandatory) | Sweep | Investigate (fetches it) | Primary URL. Publisher's own site preferred over aggregator mirrors. |
| 8 | source | text | Sweep | Human review | How the listing was found (e.g. web search, job board, mailing list, referral), named as the configuration's `sources` names the place. Where several sources found it, each, comma-separated, the one whose URL is kept first; a later sweep that finds it again adds its source |
| 9 | alive | enum: yes/no/unverified | Sweep; Investigate updates | Fit (skips dead), human review | Whether the listing is confirmed live |
| 10 | notes_sweep | text | Sweep | Investigate, Fit | Free-text observations from discovery |

### Scoring (Fit)

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 11 | stars | decimal 1.0–5.0 | Fit | Target, human review | Composite value-to-us score from the campaign's dimensions |
| 12 | pct | integer 0–100 | Fit | Target, human review | Likelihood-of-success after amplification, capped at 95 |
| 13 | pct_base | integer 0–100 | Fit | Human review (audit) | Raw fit before amplification |
| 14 | hard_gates | text | Fit | Target, human review | Credential or requirement gates that block candidacy. Comma-separated. Empty if none. |
| 15 | notes_fit | text | Fit | Target, human review | Free-text rationale for star and pct scores |

### Disposition (Target)

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 16 | decision | enum: respond/skip/watch/network-approach | Target | Human review | Final disposition |
| 17 | attempted_at | ISO date-time with its offset | Whoever submits | Target, human review | When the last attempt to submit ended, whether it went through or not. Empty until the first attempt |
| 18 | attempt | text | Whoever submits | Target, human review | The last attempt's outcome, then optionally a colon and a note: `submitted` (the note is the submission ID the employer or platform gave, or what confirms the submission where none was given), `retry` (it could not be made this time and is to be tried again), or `failed` (it cannot be made, as when the listing has closed). Earlier attempts go in `notes_target` |
| 19 | status | enum: not-started/responded/screening/advanced/final/accepted/closed/withdrawn | Target (updated over time) | Human review | Current progress through the selection process |
| 20 | notes_target | text | Target | Human review | Free-text notes on response preparation and progress |

Columns 11–20 are empty during Sweep and populated progressively as the listing moves through Fit and Target. Empty columns are expected; not every listing reaches every phase.

## Domain and campaign columns

After column 20 come the columns of the campaign's kind of listing, as its domain document lists them, and then the campaign's own, as its configuration defines them. A kind with no domain document defines all of its appended columns in the campaign configuration. Examples for such kinds:

**Grant campaigns** might add: `funder`, `programme`, `funding_amount`, `deadline`, `eligibility_region`, plus star-dimension columns, plus proposal columns.

**CFP campaigns** might add: `conference`, `track`, `deadline`, `acceptance_rate`, `audience_size`, plus star-dimension columns.

Appended columns must not duplicate core columns under different names. If a campaign needs a field that serves the same purpose as a core column, use the core column.

## Phase notes vs full artefacts

| Phase | Full artefact | Registry column |
|---|---|---|
| Sweep | Registry row (Sweep's primary output) | notes_sweep: why this listing was included |
| Investigate | Dossier file (`dossiers/{id}.md`) | (no note column — the dossier is the artefact) |
| Fit | Dossier Fit section (scores with rationale) | notes_fit: summary rationale for star and pct scores |
| Target | The response, in the files of the method that prepares it | notes_target: disposition reasoning and progress |

## Quality checklist

These assertions apply to the core columns. `tools/registry-check.py` runs them on a campaign directory, together with the checks that follow from the campaign's configuration: every id in the configuration's format, a column for each dimension holding a score on its scale, `stars` and `pct` agreeing with their formulas, amplifier tags among the campaign's, and a column whose values the configuration lists holding one of them.

1. Every row has a non-empty `id` that is unique within the registry.
2. Every row has a non-empty `url`.
3. Every row has the expected number of tab-separated fields.
4. No two rows share the same `url`.
5. Every row with a `stars` value also has a `pct` value (both are Fit outputs; one should not exist without the other).
6. Every row with `decision` = `respond` has a non-empty `stars` and `pct` (cannot disposition without scoring).
7. Every row with `alive` = `no` has `decision` = `skip`, empty Target columns, or `status` = `closed` or `withdrawn` (dead listings should not be pursued; one that closed after it was decided records the end in `status`).
8. Every row with an `attempt` has an `attempted_at`, and its `attempt` begins with `submitted`, `retry` or `failed`.

## Relationship to other documents

This document defines the registry schema. The methodology for populating it is defined in `sift-methodology.md`:

- **SOP 1: Sweep** — populates columns 1–10
- **SOP 2: Investigate** — updates column 9 (`alive`); creates dossier files (not registry columns)
- **SOP 3: Fit** — populates columns 11–15
- **SOP 4: Target** — populates columns 16–20
