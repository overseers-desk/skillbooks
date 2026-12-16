---
vectors: against-case
can-start: untried
can-start-why: Tried only as the last turn of a session, and alone.
order: 7
---
{reader}

The text, each paragraph starting with its number:

{text}

Every detail the author chose either works for the case this text is making to this reader or works against it. Score each sentence 0 to 9: roughly how many intended readers in ten would find a detail in it working against that case (0 = none, 9 = nearly all).

Write a TSV and nothing else. One row per sentence where the score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the score, TAB, why: the words concerned in quotation marks and what this reader takes from them, in at most 20 words besides the quotation. Last line: END.
