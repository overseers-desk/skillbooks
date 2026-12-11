---
vectors: agent-demotion, long-winding, overload
can-start: untried
can-start-why: Not tried first: in every run on record it is asked after flow.
cut-off: long-winding=5
order: 4
note-long-winding: Readers score it about a point above what its author would, and its cut-off is set to match. It also flags long sentences people write, built on dashes or a parenthesis, and text where a PDF extraction lost its stops; that cut-off was set with these accepted, so read such a row against what the sentence is for, and leave one that is long for a reason.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the three offences below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). Score the three apart.

1. Agent demotion: score 0 to 9 how likely the intended reader is to feel at this sentence that its author would not say it this way out loud, because a thing or an abstraction stands where the one who acted would be. A plain passive, or a thing as the subject in the way people write every day, scores low.
2. Long-winding: score 0 to 9 how likely the intended reader is to lose the thread in this sentence and have to go back, because of how it is built: a phrase wedged between a verb and its object, or a second sentence's worth run on after a colon or semicolon that follows a long first part. A long sentence that reads straight through scores low.
3. Overload: score 0 to 9 how likely the intended reader, reading at the speed they give such a page, is to reach the end of this sentence having caught only part of what it says, so that they slow down, read it again, or go on without the rest. Score only what is in fact missed: a fact, figure or condition that arrives while the reader is still placing the one before, or a chain of cause and effect that does not come clear at one pass. A sentence whose facts each come where a reader of such a page looks for them, as a result, then its figure, then how it was done, scores low however many it holds, and so does a list of names the reader can run an eye over.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the three scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words for each offence that scores 4 or more, in the order of the offences, with " / " between them. Describe the stumble, not a way to fix it. Last line: END.
