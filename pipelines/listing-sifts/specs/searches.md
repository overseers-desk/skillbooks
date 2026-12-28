# What `bin/fetch.py search` writes

**Applies to:** a source's searches in a Sweep: `bin/fetch.py <campaign-dir> search`, and what reads its files (`bin/enter.py match`).

A run of `search` makes the searches of each source in `campaign.json5` (`--search 3,5-7` makes only those of the source's list, by their places in it, so a source searched as a visitor would is taken search by search) and writes two files for that source into `data/searches/`, with one stamp for the run (`YYYYMMDD-HHMMSS`, local time of its start):

```
data/searches/{source}-{stamp}.tsv          the listings the source's searches returned
data/searches/{source}-{stamp}.report.tsv   one line per search
data/searches/{source}-{stamp}.pages/       the whole texts the results carried, where they carried any
```

`{source}` is the source's `name`. Both files are tab-separated with a header line, written and read by column name; nothing is quoted, and a tab, a newline or a carriage return in a value is written as a space. `search` writes nothing to the registry, and a search that fails leaves the lines it had written.

## `{source}-{stamp}.tsv`

One line per listing a search returned, in the order the searches returned them. Columns, in this order:

| Column | Holds |
|---|---|
| `search` | The search's place in the source's `searches` list, counted from 1 |
| `key` | A stable name for the listing at its site (the site's own id, with the site's name before it); unique in the file. A listing a later search returns again gets no second line |
| `page` | Where the result carried the listing's whole text: its path under `data/` (`searches/{source}-{stamp}.pages/{key}.md.gz` (also reads `.md`)); else empty |
| the registry's columns | Every column of the registry that the source's results can show, under the registry's own names and in the registry's order: `date_posted`, `source_name`, `on_behalf_of`, `title`, `location`, `url`, `source`, then the kind's columns (`work_mode`, `comp_estimate` and so on). A column the result does not show is empty |

`source` is the source's `name`. A value is as the source shows it: `date_posted` as `YYYY-MM-DD`, any other value in the source's words, to be put in the registry's notation by whoever enters it. A page is Markdown headed `fetched: YYYY-MM-DD`, `fetched_by: skill`, `interface` or `page`, then `Title:` and `Url:` lines, then `---` and the text.

## `{source}-{stamp}.report.tsv`

One line per search, in the order of the list: `search` (as above), `returned`, `total`, `pages`, `stopped`, `earlier`, and, once `bin/enter.py match` has read the searches file, `new`, and `entered`.

- `returned` is the number of results the search returned, a listing an earlier search of the run had brought included, so it can exceed the lines the file holds for the search.
- `total` is the site's own count of the listings the search matches, where the result gave one; else empty. A search that stopped at its `page budget` with `returned` below `total` is reported as `page budget (truncated)`.
- `pages` is the number of pages or board requests the search read.
- `earlier` is how many of the search's results an earlier search of the run had already returned; the file holds them under that earlier search.
- `new` is how many of the lines the file holds for the search the registry did not hold when `bin/enter.py match` read the file; `match` writes it into this file by column name, under its lock, and a figure already there stays.
- `entered` is the searches file's mark, the same on every line: the time (`YYYY-MM-DD HH:MM`) once the registry holds every one of its new finds, which `bin/enter.py` writes, or `no: ` and the reason, which `bin/enter.py leave` writes on a file that is not to be entered, because its finds went in some other way or are not wanted. While it is empty the file waits: `bin/transition.py` names it, and `bin/enter.py take` takes it. A file with a mark is not matched again.
- `stopped` is one of: `end` (the list ran out), `page budget` (or `page budget (truncated)`), `older than the window`, `no new rows on a page`, `fetch failed`, `ceiling (truncated)` (the platform's ceiling; the list may hold more), `held` (a HOLD file, the overseer's breaker, an overseer interval below the safe one, a platform that refused the caller, or an earlier search of the site that ended on a failed fetch; it was not made, or is incomplete), `interrupted` (the run was stopped while it was made), `cut off` (the run ended without a line for it, or no report was kept; `bin/enter.py` writes the line, with the number of listings the file holds).

A search that ends on `fetch failed` ends the searches of its site, another source's there included, so that a site in trouble is not asked again and again. A source of the type `boards` goes on, each board being asked on its own, until the platform refuses the caller (HTTP 429 or 999).

A search entry may give its window of posting dates as `within_days: N`, counted back from the day the search runs. `search` turns it into what the site's search takes, from the `window` of the site's entry in the kind's fetch yaml: the parameter it is passed in (`since`, a date, where the entry names none) and, where the site takes periods instead, the smallest period that holds N days, or a date where none does. An entry with a fixed `since` or `posted` is passed as written.

A search whose parameters the program cannot make (a source with no search defined in the kind's yaml, an entry without what it needs) gets no line and a message on stderr.
