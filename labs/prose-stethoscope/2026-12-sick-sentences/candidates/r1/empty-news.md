---
vectors: empty-news
can-start: untried
can-start-why: Asked alone, by a reader of its own, in this test.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the offence below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all).

1. Empty news: score 0 to 9 how likely the intended reader is to reach the end of this sentence with nothing new to note, because the part that should carry its news, usually near its end, is filled with general words and placeholders, while the rest only picks up what they already had. A sentence whose news is plain, however short, scores low.

Write a TSV and nothing else. One row per sentence where the score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the score, TAB, why: in at most 15 words, what the reader meets at this sentence. Describe the stumble, not a way to fix it. Last line: END.
