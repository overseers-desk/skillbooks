---
vectors: height, unforced-concession, stray-inference
can-start: no
can-start-why: Tried first on six CVs, twice: the session raised 23 flags a run where ten separate readers raise 34, and flow, asked fifth, lost more than half of its own.
order: 5
note-height: It flags at the cut-off a sentence that leans on another voice: one that cites press for the author's own work, reports research in the passive, hands a point to a named authority, or says what other people must think. Where the author means that voice as support, leave the sentence as it is.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the three offences below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). Score the three apart.

1. Height: score 0 to 9 how likely the intended reader is to feel at this sentence that the author stands below their own subject: that as they write they are still finding it out, guessing at it, or taking it from others, where the reader expects them to know it for themselves.
2. Unforced concession: score 0 to 9 how likely the intended reader is to come away from this sentence with a weakness they had not thought of, because of words that could be taken out and leave the sentence making the same claim, as true and as well supported. Where the weakness is what the sentence is there to say, or the words are its evidence or keep it true, it scores low.
3. Stray inference: score 0 to 9 how likely the intended reader is to draw a conclusion the sentence has no use for, from a detail it could do without. A conclusion that helps the sentence's point, or a detail that suggests nothing, scores low.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the three scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words for each offence that scores 2 or more, in the order above with " / " between them. Describe the stumble, not a way to fix it. Last line: END.
