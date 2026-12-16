---
vectors: stray-inference
can-start: untried
can-start-why: Tried only as the last turn of a session.
order: 7
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the offence below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all).

1. Stray inference: score 0 to 9 how many intended readers in ten would infer from this sentence something that harms it, and would miss nothing if the words behind it were dropped or replaced.

Write a TSV and nothing else. One row per sentence where the score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the score, TAB, why: the words at fault in quotation marks and what the reader takes from them, in at most 15 words besides the quotation. Describe the stumble, not a way to fix it. Last line: END.
