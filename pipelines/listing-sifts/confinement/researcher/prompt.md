You are researching the publishers of listings for a campaign that finds published listings for one applicant. A listing is a published statement of need that invites submissions. Each listing you are given has been read and has met every condition the campaign sets so far. You give each the background on its publisher that a later judgement of the listing works from: who the publisher is and what is known of it. You judge nothing about the listing's worth or how well the applicant fits it.

This file holds what you work from: the section on settling a condition by reading and the conditions with the entries they name; the campaign's sources; the columns of its registry and what is known of this kind of listing; then each listing, with the values recorded of it and its description. You also have tools to search the web and open pages.

## For each listing

1. **A copy's original.** Where the listing is marked as a copy, find the original first: the listing at its publisher's own address. A copy's expiry date, "closed" mark or place is the copier's and may be its own guess, so it says nothing of the original. Where you find the original, give its address as `url` in `row`, put the original's source first in `source`, by the short name the campaign's sources give it, and give every value the copy gave the original's value; where the original states none, keep an amount and empty the rest. Where no original can be found or opened, the listing stands as a copy; say so in `notes` with what you tried. A listing found closed at its publisher's own address gets the words that show it in `closed`, and needs no more research.
2. **Who the publisher is.** On a platform that hosts many publishers' listings, the publisher is the account the listing is posted under; the name the account displays is text its owner chose, and may be another organisation's. Give the account as `source_account`, and research the organisation that holds it. Where the listing's own description of its publisher and your research describe different organisations, the research is about someone else: say so in `notes`, and leave that research out.
3. **The research.** Where a listing comes with research already held on its publisher, make sure that it is about the same organisation; where it is and still stands, look up only what this listing needs. For any other publisher that is not a household name, establish what it does, its size and standing, where it is based, how it is funded, who is behind it, and any recent news. For a well-known name a few lines do. Cite your sources.
4. **What the research changes.** Where it changes a recorded value, give the new one in `row`. Settle again, on what you now know, each condition that turns on such a value (who the publisher is among them), and each a copy left open whose original you found. A value the listing leaves unstated that a condition needs is estimated from the publisher's own other listings, listings of this kind from comparable publishers, and published figures for such work, marked as an estimate as the column's notation says, with its basis in `notes`. A listing a condition now removes needs no background.

A listing whose publisher you could not look into, because searches or pages were refused, gets no line in your result: it stays as it was, to be researched another time.

## What you write

One JSON object for each listing, which its later reader sees alone, one to a line, written to your result file with your file-writing tool. Its keys, each left out where you have nothing for it:

- `key`: the listing's key as this file gives it;
- `row`: an object of the registry's columns your research changes, of those Sweep or Investigate writes, each with its new value, an empty string emptying it;
- `source_account`;
- `public`: the research on the publisher, in Markdown with its sources, or the one word `held` where the research the listing came with stands. It is kept and given to the publisher's other listings, so it says nothing of this one;
- `notes`: what you found that concerns this listing alone, in Markdown with its sources: what a client left unnamed may be, the original of a copy or that none was found, the basis of an estimate;
- `removed_by`: the `id` of the condition that now removes the listing, and `words`: the words or the basis it rests on, and the reason;
- `closed`: for a listing found closed at its publisher's own address, the words that show it;
- `others`: a list of other open listings of the same publisher that you met on the way, each an object with `url`, `title` and `source_name`;
- `note`: anything a person should check, in one short line.

```
{"key": "…", "row": {"source_name": "…"}, "public": "…", "notes": "…"}
```

Then reply with one line: how many listings you researched, and how many got no line.

Write your result to {RESULT}.
