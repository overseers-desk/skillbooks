# The listing file

One markdown file for each listing that was read, at `listings/{id}.md` in the campaign directory, where `{id}` is the registry's `id`. Why it is kept, and which phase writes each section, is in the methodology ("The listing file").

```markdown
---
id: {id}
source_name: {who published the listing}
source_account: {the publisher's page or account on the platform hosting the listing, if any}
title: {listing title}
url: {primary URL}
fetched: {ISO date the page was saved: the page's `fetched:`}
fetch_method: skill | interface | plain | dump | page | results
scored_by: {model that scored it, once Fit has}
---

## Listing description

(The listing's own text, from the page as it was opened, without the
 site's navigation, footers and other matter that is not the listing.
 Then, where a condition removed the listing on what its text says,
 or a value was estimated to settle one, a closing line for each:
 the condition and the words it rests on, or the column, the estimate
 and its basis. A copy's description closes with a line saying it was
 read as a copy, and at which address.)

## Source background

### Public
(The day it was researched, then what holds for any listing of
 the publisher: what it does, its size and standing, where it is
 based, how it is funded, who is behind it, recent news. Brief
 for well-known names; essential research for unknowns.)

### Researcher notes
(What concerns this listing alone: the original of a copy or
 that none was found, the basis of an estimate. Cite sources.)

## Fit

> Scored by {model} ({date}). Subject to audit.
> Fit judged {date}. Subject to audit.

| Judged | Figure | Rationale |
|---|---|---|
| {each thing the scorer judges, by its name} | ... | ... |
| fit | {subject},{role}, each 0 to 100, once they are judged | ... |

### Notes
(The scorer's rationale for the key judgements, and each
 estimate one rests on, with its basis.)
```

A line `Apply: {address}` among the lines the listing description opens with, up to its first empty line, or in the head of the page it was taken from, gives the address a submission goes to, where the site keeps it apart from the listing's own page. The same words further down are the publisher's, and may be of another listing. `bin/fetch.py` writes it where the kind's fetch yaml names the field under that label. The reader's `route` is that address, and `bin/batches.py apply` puts it there where the reader gave one that names no listing, or only the page the listing was found on.

`bin/fetch.py` writes into the head of each page it saves the date (`fetched:`) and the route that opened it (`fetched_by:`, one of `skill`, `interface`, `plain` or `dump` for the route that opened it, `results` where a find's text from a search was saved by `bin/enter.py`; the search's own page files say `skill`, `interface` or `page`, by how the search read the site), and the listing file carries them as `fetched` and `fetch_method`. A condition settled by a program on a value the registry records gets no closing line: the row holds both the condition and the value.

The Fit table names each figure, so that a `value` list put out of order is put right from the listing files.
