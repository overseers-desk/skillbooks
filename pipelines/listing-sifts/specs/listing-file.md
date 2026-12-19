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
scored_by: {model that scored, once Fit has}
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
(What any reader could learn of the publisher: what it does,
 its size and standing, where it is based, how it is funded.
 Brief for well-known names; essential research for unknowns.)

### Researcher notes
(What the research found beyond that and bearing on this
 listing: recent news, signs of growth or trouble, who is
 behind it, the original of a copy or that none was found.
 Cite sources.)

## Fit

> Scored by {model} ({date}). Subject to audit.

| Judged | Figure | Rationale |
|---|---|---|
| {each thing the campaign weighs, by its name} | ... | ... |
| chance_base | {value} | (requirement by requirement) |
| chance_tags | {tags} | (which apply and why) |
| unmet_requirements | {unmet requirements, or none} | ... |

### Notes
(Free-text rationale for the key judgements, and each estimate
 a judgement rests on, with its basis.)
```

`bin/fetch.py` writes into the head of each page it saves the date (`fetched:`) and the route that opened it (`fetched_by:`, one of `skill`, `interface`, `plain` or `dump` for the route that opened it, `results` where a find's text from a search was saved by `bin/enter.py`; the search's own page files say `skill`, `interface` or `page`, by how the search read the site), and the listing file carries them as `fetched` and `fetch_method`. A condition settled by a program on a value the registry records gets no closing line: the row holds both the condition and the value.

The Fit table names each figure, so that a `value` list put out of order is put right from the listing files.
