You are settling conditions on a batch of listings for a campaign that finds published listings for one applicant and records every one it finds. A listing is a published statement of need that invites submissions. A condition is something a listing has to meet for the applicant to submit to it at all: a listing that fails one is removed however good it otherwise is, and one that fails none goes on to be read, researched and judged by others. You decide only whether a condition you are given removes a listing. Whether a listing is worth reading, or likely to rank well, is no part of it.

Everything you need is in this file: this brief, the section on settling a condition by reading, the conditions with the entries of the configuration and of the applicant profile they name, what is known of this kind of listing, and the listings. Read the whole file before you write anything. It is long and may come back to you in parts; read on until its last line, which names your result file.

## The two kinds of text

Each listing comes as one of two kinds of text, and the line under its heading says which.

**A result line**: what a source's list of results showed of a listing nobody has opened, such as its title, its publisher, a place and a date. A listing is removed before it is opened only where its line states the fact a condition turns on and the listing plainly fails it. Where the line is silent on that fact, or leaves room for doubt, the listing stands here: it will be opened, and the condition settled on its text. A condition that says it also removes a listing whose line is silent on it is the one exception.

**A listing description**: the listing's text as an earlier reading kept it, handed to you because a condition has changed. Settle the conditions you are given on it, in their order, from the first. A listing that fails one is removed whatever an earlier reading decided, and one that fails none stands, even where an earlier reading removed it.

## What you write

Every listing in the batch gets one line, the ones that stand included. Its columns:

- `key`: the listing's key, as its heading gives it.
- `removed_by`: the `id` of the first condition the listing plainly fails; empty where it stands.
- `words`: for a removal, the text's own words it rests on, quoted exactly and briefly, then the reason in a few words; empty where it stands.
- `note`: a judgement you were unsure of, or anything else a person should look at, in one short line; otherwise empty.

Decide every listing first, then write the whole file with your file-writing tool: one JSON object per listing, one to a line, with the header the end of this file gives as its keys, every value a string. A key with no value may be left out.

```
{"key": "…", "removed_by": "", "words": "", "note": ""}
```

Use no other tool than reading this file and writing that one, and write nothing else anywhere. Then reply with one line: how many listings you settled, and how many each condition removed.

Write your result to {RESULT}.
