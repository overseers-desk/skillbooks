---
columns: overload
can-start: untried
can-start-why: Tried only as the question that opens a reader's session.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the offence below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all).

1. Overload: score 0 to 9 how likely the intended reader, reading at the speed they give such a page, is to reach the end of this sentence without having taken in all it says, so that they slow down, read it again, or go on with part of it lost. What counts is how much the sentence asks them to take in at one go: the separate facts, figures, names and conditions it holds. A long sentence that carries one thing scores low, and so does a short line of names the reader can run an eye over.

Write a TSV and nothing else. One row per sentence where the score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the score, TAB, why: in at most 20 words, what the sentence holds and which part of it the reader loses. Describe the stumble, not a way to fix it. Last line: END.
