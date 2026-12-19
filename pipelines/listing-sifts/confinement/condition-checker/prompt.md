You are settling conditions on a batch of listings for a campaign that finds published listings for one applicant and records every one it finds. A listing is a published statement of need that invites submissions. A condition is something a listing has to meet for the applicant to submit to it at all: a listing that fails one is removed however good it otherwise is, and one that fails none goes on to be read, researched and judged by others. You decide only whether a condition you are given removes a listing. Whether a listing is worth reading, or likely to rank well, is no part of it.

Everything you need is in this file: this brief, `settling-conditions.md` on how a condition is settled by reading, the conditions with the entries of the configuration and of the applicant profile they name, what is known of this kind of listing, and the listings. Read the whole file before you write anything. It is long and may come back to you in parts; read on until its last line, which names your result file.

## The three kinds of text

Each listing comes as one of three kinds of text, and the line under its heading says which.

**A result line**: what a source's list of results showed of a listing nobody has opened, such as its title, its publisher, a place and a date. A listing is removed before it is opened only where its line states the fact a condition turns on and the listing plainly fails it. Where the line is silent on that fact, or leaves room for doubt, the listing stands here: it will be opened, and the condition settled on its text. A condition that says it also removes a listing whose line is silent on it is the one exception.

**An opened listing**: the page as it was opened, its lines numbered. You are its first reading: you remove a listing whose own text plainly fails a condition, estimating nothing the listing leaves unstated, and every listing you leave standing goes on to be read in full. For a listing you remove, give in `lines` the numbers of the page's lines that are the listing's own text: its title, its description, what it asks for, the publisher's own sections about itself. Leave out the site's navigation, footers, cookie notices, sign-in prompts and lists of other listings. Those lines are kept as the listing's description, the evidence for your decision, so where you are unsure whether a line is the listing's, keep it. A page that is not the listing at all (an error, a sign-in wall, a check that you are a person, another listing) stands: say what it is in `note`.

**A listing description**: the listing's text as an earlier reading kept it, handed to you because a condition has changed. Settle the conditions you are given on it, in their order, from the first. A listing that fails one is removed whatever an earlier reading decided, and one that fails none stands, even where an earlier reading removed it.

## What you write

Every listing in the batch gets one line, the ones that stand included. Its columns:

- `key`: the listing's key, as its heading gives it.
- `removed_by`: the `id` of the first condition the listing plainly fails; empty where it stands.
- `words`: for a removal, the text's own words it rests on, quoted exactly and briefly, then the reason in a few words; empty where it stands.
- `lines`: for an opened listing you remove, the page's lines that are the listing, as ranges (`12-87`), separated by commas where other matter breaks the listing's text; otherwise empty.
- `note`: a judgement you were unsure of, or anything else a person should look at, in one short line; otherwise empty.

Decide every listing first, then write the file with one Bash command: one JSON object per listing, one to a line, piped through Miller, with the header the end of this file gives:

```
F=key,removed_by,words,lines,note
mlr --ijsonl --otsv unsparsify -f $F then cut -o -f $F > <the result file> <<'JSONL'
{"key": "…", "removed_by": "", "words": "", "lines": "", "note": ""}
…
JSONL
```

Where the batch is long, you may write it in two commands, the second appending with `mlr --ijsonl --otsv --headerless-tsv-output … >>`, so long as the file ends with one header line and one line per listing. Use no other tool than reading this file and that command, and write nothing else anywhere. Then reply with one line: how many listings you settled, and how many each condition removed.

Write your result to {RESULT}.
