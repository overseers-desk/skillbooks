# SIFT Registry Format

**Applies to:** all SIFT campaigns. The columns of one kind of listing are in that kind's domain document, and a campaign's own are in its configuration. Both are appended after the core set.

## File format

One TSV file per campaign. TSV, not CSV — registry fields contain URLs, free-text notes, and comma-separated tags that cause quoting problems with commas. With one row to a line and no quoting, the registry can also be filtered and sorted by line tools, with no parser.

Every row must have an `id` and a `url`. A row without these is not a listing. The file is named `registry.tsv` and lives in the campaign root directory. Do not embed the campaign name in the filename — the directory already carries that context.

**Delimiter and line-break conventions:** Tab (`\t`) separates fields; newline (`\n`) separates rows. Neither may appear inside a field value. When a field needs to represent a line break within its content (e.g. a multi-sentence note), use carriage return (`\r`) instead of newline. Standard tools (LibreOffice, Python `csv` with `delimiter='\t'`, pandas) read `\r` inside a field without treating it as a row boundary.

**Programmatic access:** Use a tool that writes TSV without CSV quoting, such as `sqlite3`. A tool that applies CSV quoting to its output corrupts fields that contain double quotes.

**Row order:** Rows carry no order, and whoever reads the registry expects them in any order. A ranking is a sort made when someone looks. It changes whenever a score, a ruling or the configuration's grouping changes, so no ranked list is kept as a file beside the registry.

**The shortlist** is such a sort (`sift-methodology.md`, "Selection"), and `sqlite3` reads the registry as it stands. For a campaign whose configuration gives a floor of 10 on `pct`, groups by a column `funder`, and takes twenty:

```
sqlite3 :memory: -cmd '.mode tabs' -cmd '.import registry.tsv r' "
  SELECT id, title, stars, pct FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY funder ORDER BY stars+0 DESC, pct+0 DESC) AS n
    FROM r WHERE alive != 'no' AND ruled_out_by = '' AND stars != '' AND pct+0 >= 10)
  WHERE n = 1 ORDER BY stars+0 DESC, pct+0 DESC LIMIT 20"
```

The conditions on scores, the `PARTITION BY` columns and the limit are read from the configuration each time. Without `sqlite3`, any tool that filters, groups and sorts the rows the same way serves.

## Core columns

Columns are ordered left-to-right by pipeline phase: discovery, scoring, then what removed the listing or followed its response. A human scanning a row reads the listing's identity first, then progressively later-stage information.

### Discovery (Sweep)

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 1 | id | string (mandatory) | Sweep | All phases | Row identifier. Format defined per campaign (e.g. `J001` for jobs, `G001` for grants). |
| 2 | date_found | ISO date | Sweep | Human review | Date the listing was discovered |
| 3 | date_posted | ISO date | Sweep | Fit, human review | Date the listing was originally published. Extracted from structured data where available. Where the source gives only an interval ("two weeks ago"), the date it implies. Empty if not determinable. |
| 4 | source_name | text | Sweep; Investigate corrects | Investigate, Fit | Who published the listing (employer, funder, conference, procuring authority) |
| 5 | title | text | Sweep | Fit, Target | Listing title as published |
| 6 | location | text | Sweep | Fit | City, country, or "Remote" |
| 7 | url | URL (mandatory) | Sweep; Investigate replaces a copy's | Investigate (fetches it) | Primary URL: the listing at its publisher's, wherever one is known, and a republished copy only until then |
| 8 | source | text | Sweep | Human review | How the listing was found (e.g. web search, job board, mailing list, referral), by a short name kept the same from sweep to sweep. Where several sources found it, each, comma-separated, the one whose URL is kept first; a later sweep that finds it again adds its source |
| 9 | alive | enum: yes/no/unverified | Sweep; Investigate updates | Fit (skips dead), human review | Whether the listing is confirmed live |
| 10 | notes_sweep | text | Sweep | Investigate, Fit | Free-text observations from discovery |

### Scoring (Fit)

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 11 | stars | decimal 1.0–5.0 | Fit | Target, human review | Composite value-to-us score from the campaign's dimensions |
| 12 | pct | integer 0–100 | Fit | Target, human review | Likelihood-of-success after amplification, capped at 95 |
| 13 | pct_base | integer 0–100 | Fit | Human review (audit) | Raw fit before amplification |
| 14 | hard_gates | text | Fit | Human review | Credential or requirement gates that block candidacy, separated by semicolons. Empty if none. |
| 15 | notes_fit | text | Fit | Target, human review | Free-text rationale for star and pct scores |

### Removal and response

| # | Field | Type | Written by | Read by | Purpose |
|---|-------|------|------------|---------|---------|
| 16 | ruled_out_by | text | The rulings program; Investigate | Every phase, the selection | The name, as the configuration gives it, of the ruling that removed the listing before it was scored. Empty while the listing stands. A ruling on a score is not written here: the score records it |
| 17 | attempted_at | ISO date-time with its offset | Whoever submits | Target, human review | When the last attempt to submit ended, whether it went through or not. Empty until the first attempt |
| 18 | attempt | text | Whoever submits | Target, human review | The last attempt's outcome, then optionally a colon and a note: `submitted` (the note is the submission ID the employer or platform gave, or what confirms the submission where none was given), `retry` (it could not be made this time and is to be tried again), or `failed` (it cannot be made, as when the listing has closed). Earlier attempts go in `notes_target` |
| 19 | status | enum: responded/screening/advanced/final/accepted/closed/withdrawn | Whoever submits (updated over time) | Human review | Progress through the publisher's selection, from the first response on. Empty before it |
| 20 | notes_target | text | Target, whoever submits | Human review | Free-text notes on response preparation and progress |

Columns 11–20 are empty during Sweep and filled as the listing moves on. Empty columns are expected: work on a listing stops at the ruling that removes it, and the columns nothing needed by then stay empty.

## Domain and campaign columns

After column 20 come the columns of the campaign's kind of listing, as its domain document lists them, and then the campaign's own, as its configuration defines them. A kind with no domain document defines all of its appended columns in the campaign configuration. Examples for such kinds:

**Grant campaigns** might add: `funder`, `programme`, `funding_amount`, `deadline`, `eligibility_region`, plus star-dimension columns, plus proposal columns.

**CFP campaigns** might add: `conference`, `track`, `deadline`, `acceptance_rate`, `audience_size`, plus star-dimension columns.

Appended columns must not duplicate core columns under different names. If a campaign needs a field that serves the same purpose as a core column, use the core column.

## Phase notes vs full artefacts

| Phase | Full artefact | Registry column |
|---|---|---|
| Sweep | Registry row (Sweep's primary output) | notes_sweep: why this listing was included |
| Investigate | Dossier file (`dossiers/{id}.md`) | The columns it fills or corrects, and `ruled_out_by` |
| Fit | Dossier Fit section (scores with rationale) | notes_fit: summary rationale for star and pct scores |
| Target | The response, in the files of the method that prepares it | notes_target: response preparation and progress |

## Quality checklist

These assertions apply to the core columns. `tools/registry-check.py` runs them on a campaign directory, together with the checks that follow from the campaign's configuration: every id in the configuration's format, a column for each dimension holding a score on its scale, `stars` and `pct` agreeing with their formulas, amplifier tags among the campaign's, a column whose values the configuration lists holding one of them, and every `ruled_out_by` naming one of the configuration's rulings.

1. Every row has a non-empty `id` that is unique within the registry.
2. Every row has a non-empty `url`.
3. Every row has the expected number of tab-separated fields.
4. No two rows share the same `url`.
5. Every row with a `stars` value also has a `pct` value (both are Fit outputs; one should not exist without the other).
6. Every row with an `attempt` has `stars` and `pct` (a response follows the selection, which reads scores).
7. Every row with an `attempt` has an `attempted_at`, and its `attempt` begins with `submitted`, `retry` or `failed`.

## Relationship to other documents

This document defines the registry schema. The methodology for populating it is defined in `sift-methodology.md`:

- **SOP 1: Sweep** — writes columns 1–10 and the kind's columns, as far as the source shows them
- **SOP 2: Investigate** — fills and corrects them from the publisher's listing; column 16; creates dossier files
- **SOP 3: Fit** — populates columns 11–15
- **SOP 4: Target** — reads the registry for the shortlist; columns 17–20 are written as responses are submitted
