# A test outside the rounds: provenance in its own file, sentence readers first and last

Run on 10 December 2026, after the change it tests went into `career-hire/`. Its material is in the outside folder, `/var/local/aesop/career-hire/provenance-2026-12-10/`: `LINES.md` holds what counted, fixed before any writer ran. The folder also holds the rooms' run records (`runs/`), the scorer's tables (`score/`), the rankings (`s/`) and the pair checks (`failure/`).

## The change and the question

- The candidate file keeps no quotation of the candidate. What the candidate said that an entry rests on is in `candidate.provenance.tsv`, which no application reads.
- The method holds no sentence on the candidate's own wording.
- The sentence readers read the first draft and, after the sources check, the version made from the judges' comments. The fourth version, reworded or cut from their rows without changing what a sentence claims, is the page sent.

The question was whether pages written this way carry fewer sentences readers stumble on and fewer of the candidate's recorded quotations, and rank no worse.

## Arrangement

- Four posts with piles, one writer under each arm on each: co-founder and CTO of an AI lab; head of AI experimentation at a bank; AI and data vice-president at a consulting firm; senior full-stack engineer at a bank's AI hub.
- **old:** the method at `e9199ee0`, with the candidate file before the change.
- **new:** the method at `75614363`, with the candidate file after it.
- Rooms by `round-4/room.sh` with `NEW=1`, Opus writers at medium effort.
- Each page sent was read once by flow and construction under one reader line per post, and ranked in the screener's seat on the post's four piles.

## Result

| Post | Flagged sentences, old / new | Sentences sharing 8+ words with a quotation, old / new | Screener's place, old / new |
|---|---|---|---|
| AI lab CTO | 10 / 12 | 0 / 1 | 1.56 / 1.25 |
| Bank, AI experimentation | 13 / 13 | 2 / 1 | 1.81 / 1.88 |
| Consulting, AI and data | 11 / 7 | 1 / 0 | 3.00 / 2.31 |
| Bank AI hub, engineer | 14 / 9 | 2 / 0 | 2.38 / 1.94 |
| Total or mean | 48 / 41 | 5 / 2 | 2.19 / 1.84 |

- **Flags.** Fewer in total, fewer on two posts of four. The line asked for three of four, so it is not met. The new arm's last reading kept a passage still flagged after one rewrite, as section 1 of E has it. On the AI lab page, six of the scorer's eight long-winding flags were in the writer's own last reading and were kept.
- **Quotations.** Fewer, but the count cannot separate a copied quotation from a value that repeats it. `two_questions_of_the_work`, for example, holds the same words in its value.
- **Rank.** No worse: 0.34 of a place better on the mean, inside the one to two places two writers of one kind differ by.

## Failure lines

- **The fourth version's edits**, read in context against the candidate file, state nothing past it. A pair checker counted twelve changes of claim, among them "my 38 engineers" for a CTO who built and led them, and "I keep a catalogue" where the file holds the failures he has catalogued. In context these are rewordings. Two leave a reading open:
  - a sentence on a trade with another bank, reordered so that the bank can read as his partner in leading it;
  - a project line whose colon, which limited what he led, became a full stop.
- **A location line in the header on all four new pages and on none of the old.** Three are allowed by the candidate's rulings on relocation. One, available in the post's city from a named month, states without condition a start the file makes depend on a permit the employer sponsors. Every old-arm writer kept location off the header "by your rulings". The quotation behind the right-to-work pitfall, now in the provenance file, said that right to work "is a topic to be solved if they are interested in us".
- **Claims past the source** stood on pages of both arms, of the same kinds.
- **Asks.** The new page gained asks on one post and lost a measurable-outcomes ask on another, cut at the fourth version.
