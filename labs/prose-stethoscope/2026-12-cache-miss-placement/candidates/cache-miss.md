---
vectors: cache-miss
can-start: no
can-start-why: Asked only in the turn after flow's in this test.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the offence below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all).

1. Cache miss: score 0 to 9 how likely the intended reader is to falter at this sentence because it counts on more than they have before them at that point: a person or thing spoken of as already known that nothing earlier introduced, or more people, things and earlier points to keep track of at once than one sentence should ask of a reader, even where each of them could be traced alone. A word for the person or thing the passage is already about, picked up from the sentence before, scores low.

Write a TSV and nothing else. One row per sentence where the score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the score, TAB, why: in at most 15 words, what the reader meets at this sentence. Describe the stumble, not a way to fix it. Last line: END.
