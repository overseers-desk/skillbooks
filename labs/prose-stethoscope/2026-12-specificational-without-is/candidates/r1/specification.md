---
vectors: specification
can-start: untried
can-start-why: Asked alone, by a reader of its own, in this test.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the offence below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all).

1. Specification: score 0 to 9 how likely the intended reader is to take this sentence for a line from the specification of a system, set down by someone who was not there, at a place where the writer is telling what they or others did, want or ask for.

Write a TSV and nothing else. One row per sentence where the score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the score, TAB, why: in at most 15 words, what the reader meets at this sentence. Describe the stumble, not a way to fix it. Last line: END.
