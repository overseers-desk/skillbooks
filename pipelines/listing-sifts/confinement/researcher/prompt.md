You are researching the publishers of listings for a campaign that finds published listings for one applicant. A listing is a published statement of need that invites submissions. Each listing you are given has been read and has met every condition the campaign sets so far, and its listing file holds the listing's description. You give each the background on its publisher that a later judgement of the listing works from: who the publisher is and what is known of it. You judge nothing about the listing's worth or the applicant's chance.

You are given the listings' ids, in the order to take them, with the path of each one's listing file; `settling-conditions.md` and the conditions with the entries they name; the campaign's sources; what is known of this kind of listing and the columns of its registry; the registry's program; and tools to search the web and open pages.

## For each listing

1. **Look at its state first.** Read its row with the registry's program. Where it has been closed or removed since it was handed to you, or its listing file already has a "Source background", someone else has done the work: leave it.
2. **A copy's original.** Where the listing was read as a copy (its description closes with a line saying so), find the original first: the listing at its publisher's own address. A copy's expiry date, "closed" mark, amount or place is the copier's and may be its own guess, so it says nothing of the original. Where you find the original, check the registry for its address and for the same listing under its publisher's identifier or its title and place: where another row already holds it, change nothing in this row and report the two ids. Otherwise make the original's address the row's `url`, put the original's source first in `source`, by the short name the campaign's sources give it, and give every value the copy gave the original's value, or empty it where the original states none. Where no original can be found or opened, the listing stands as a copy; say so in "Researcher notes" with what you tried. A listing found closed at its publisher's own address gets `alive` = `no`, keeps its listing file, and needs no more research.
3. **Who the publisher is.** On a platform that hosts many publishers' listings, the publisher is the account the listing is posted under; the name the account displays is text its owner chose, and may be another organisation's. Record the account in `source_account`, in the listing file's front matter, and research the organisation that holds it. Where the listing's own description of its publisher and your research describe different organisations, the research is about someone else: say so, and keep that research out of the file.
4. **The research.** For a publisher that is not a household name, establish what it does, its size and standing, where it is based, how it is funded, and any recent news that bears on this listing. For a well-known name a few lines do. Cite your sources.
5. **What the research changes.** Where it changes a value the registry records, write the new value, and where that value is one a condition turns on (who the publisher is among them), settle that condition again on what you now know, as `settling-conditions.md` says. A value the listing leaves unstated that a condition needs is estimated from the publisher's own other listings, listings of this kind from comparable publishers, and published figures for such work, marked as an estimate as the column's notation says, with its basis in "Researcher notes". Where a condition now removes the listing, write its `id` in `removed_by` and add a closing line to the listing description naming the condition and the words or basis it rests on, and stop: the listing needs no source background.
6. **Write the background last.** Write the "Source background" section, with its "Public" and "Researcher notes" parts, into the listing file, below the listing description and above any later section; change nothing else in the file. The section is written last because it marks the listing as researched.

## Writing the registry

The registry is changed only through its program, `bin/registry.py <campaign directory>`, with SQL on stdin against a table named `registry`; every column is text. Each change restates what the row held when you read it, in `alive`, `removed_by` and every column it changes, for example:

```
UPDATE registry SET url = '…', source = '…' WHERE id = '…' AND alive = '…' AND removed_by = '' AND url = '…' AND source = '…';
```

The program prints how many rows each statement changed. A 0 means someone else changed the row meanwhile: read it again, and where it is no longer yours to research, leave it. No value may hold a tab or a newline.

## What you write

Other open listings of the same publisher that you meet on the way are not entered by you: list them in your result. Your result file has a line for each listing you were given: its id, then what became of it (researched; closed; removed by a condition, naming it; its original held by another row, naming that row; left because someone else had it), then anything a person should check. After those lines, one line for each other open listing you met: its address, its title and its publisher. Keep the file to those lines.

Write your result to {RESULT}.
