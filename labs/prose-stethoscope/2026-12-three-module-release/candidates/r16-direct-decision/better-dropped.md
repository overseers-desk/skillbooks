---
vectors: better-dropped
can-start: untried
can-start-why: Tried only alone, and as the last turn of a session.
order: 7
---
{reader}

The text, each paragraph starting with its number:

{text}

What this reader is reading the text for. {reading-for}

Score each sentence 0 to 9 on the question below (0 = no chance, 9 = nearly certain).

1. Better dropped: score 0 to 9 how likely this sentence, with one of its adjectives, adverbs or qualifying phrases dropped, is to move this reader's decision further the author's way than it does now.

Write a TSV and nothing else. One row per sentence where the score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the score, TAB, why: the words that would go, in quotation marks, and what this reader then takes differently, in at most 20 words besides the quotation. Last line: END.
