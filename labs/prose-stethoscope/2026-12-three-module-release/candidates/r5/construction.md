---
vectors: agent-demotion, long-winding
can-start: untried
can-start-why: Not tried first: in every run on record it is asked after flow.
cut-off: long-winding=5
order: 4
note-long-winding: Readers score it about a point above what its author would, and its cut-off is set to match. It also flags long sentences people write, built on dashes or a parenthesis, and text where a PDF extraction lost its stops; that cut-off was set with these accepted, so read such a row against what the sentence is for, and leave one that is long for a reason.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the two offences below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). Score the two apart.

1. Agent demotion: score 0 to 9 how likely the intended reader is to feel at this sentence that its author would not say it this way out loud, because a thing, an abstraction or a bare quantity stands where the people who act, say, know or decide would be. A plain passive or a thing as the subject scores low where the reader already knows who did it, or who did it does not matter.
2. Long-winding: score 0 to 9 how likely the intended reader is to lose the thread in this sentence and have to go back, because of how it is built: a phrase wedged between a verb and its object, or a second sentence's worth run on after a colon or semicolon that follows a long first part. A long sentence that reads straight through scores low.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the two scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words for each offence that scores 4 or more, the first offence's reason first and " / " between two. Describe the stumble, not a way to fix it. Last line: END.
