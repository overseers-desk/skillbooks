---
columns: unforced-concession, stray-inference, unnecessary-downtoner, undercut
can-start: untried
can-start-why: Tried only asked by itself, with no other module after it.
order: 7
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the four offences below. In each, a word or phrase inside the sentence works against it. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). Score the four apart.

1. Unforced concession: score 0 to 9 how likely the intended reader is to come away from this sentence with a weakness they had not thought of, because a word or phrase in it admits one. An admission that answers a doubt the reader already has, or that the text turns to use, scores low.
2. Stray inference: score 0 to 9 how likely the intended reader is to draw a conclusion the sentence has no use for, from a word or phrase it could do without. A conclusion that helps the sentence's point, or a detail that suggests nothing, scores low.
3. Unnecessary downtoner: score 0 to 9 how likely the intended reader is to take what the sentence claims as less than it is, because of a word or phrase without which the sentence would be just as true. A limit that keeps the claim true scores low.
4. Undercut: work out what the sentence is there to establish, then score 0 to 9 how likely the intended reader is to believe that less because of a word or phrase in the same sentence. A fact the reader needs, though it goes against the point, scores low.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the four scores comma-separated in the order above, TAB, why: for each offence that scores 2 or more, the words at fault in quotation marks and what the reader takes from them, in at most 15 words besides the quotation, in the order above with " / " between two; where two offences have the same words and the same reason, give it once. Describe the stumble, not a way to fix it. Last line: END.
