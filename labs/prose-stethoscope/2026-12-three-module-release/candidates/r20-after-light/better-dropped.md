---
vectors: better-dropped
can-start: untried
can-start-why: Tried alone, as the last turn of a session, and here as the turn after construction, which opens this round.
order: 0
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence 0 to 9 on the question below (0 = no chance, 9 = nearly certain).

1. Better dropped: score 0 to 9 how likely it is that this sentence holds an adjective, an adverb or a qualifying phrase whose removal would bring the intended reader closer to what the text is trying to win from them.

Write a TSV and nothing else. One row per sentence where the score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the score, TAB, why: the words that would go, in quotation marks, and what this reader then takes differently, in at most 20 words besides the quotation. Last line: END.
