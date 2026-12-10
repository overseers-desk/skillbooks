---
columns: unforced-concession, stray-inference
can-start: untried
can-start-why: Tried asked by itself, and as the last question of impression.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the two offences below. In each, a word or phrase inside the sentence works against it. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). Score the two apart.

1. Unforced concession: score 0 to 9 how likely the intended reader is to come away from this sentence with a weakness they had not thought of, because of a word or phrase that could be taken out and leave the sentence making the same claim, as true and as well supported. Where the weakness is what the sentence is there to say, or the words are its evidence or keep it true, it scores low.
2. Stray inference: score 0 to 9 how likely the intended reader is to draw a conclusion the sentence has no use for, from a word or phrase it could do without. A conclusion that helps the sentence's point, or a detail that suggests nothing, scores low.

Write a TSV and nothing else. One row per sentence where either offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the two scores comma-separated in the order above, TAB, why: for each offence that scores 2 or more, the words at fault in quotation marks and what the reader takes from them, in at most 15 words besides the quotation, in the order above with " / " between two. Describe the stumble, not a way to fix it. Last line: END.
