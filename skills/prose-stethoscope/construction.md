---
runs: by-default
vectors: agent-demotion, stacked-statements, turned-into-statement, unneeded-prop-word
can-start: untried
can-start-why: Not tried first: in every run on record it is asked after flow.
order: 4
turned-into-statement-why: Covers what linguists divide between specificational sentences ("X is the Y that …") and nominalisation (an act made into a noun), and some sentences that are neither, such as an instruction told as a description. Named for what they share: what somebody did, wants or asks for has been turned into a statement about a thing.
note-stacked-statements: It flags short sentences too, where one makes two statements.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the four offences below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). Score the four apart.

1. Agent demotion: score 0 to 9 how likely the intended reader is to feel at this sentence that its author would not say it this way out loud, because a thing or an abstraction stands where the one who acted would be. A plain passive, or a thing as the subject in the way people write every day, scores low.
2. Stacked statements: score 0 to 9 how likely the intended reader is to reach the end of this sentence with its beginning gone from them, because it makes several statements before its full stop. The reason counts the statements and names the one the reader has lost.
3. Turned into statement: score 0 to 9 how likely the intended reader is to find this sentence put together as nobody would put it in speech, and to hear behind it the plain one a person would have said.
4. Unneeded prop word: score 0 to 9 how likely the intended reader is to hear in this sentence a turn of phrase no speaker uses, because "one" or "ones" stands in for a thing the text could name and does not, picked out only by a description ("the last one saved whose name ends in final", "that one my cousin lent me"), so the reader has to work out which thing is meant. "One" standing for a noun just said, where the reader knows which thing it is, as people say "the red one" or "that one on the left", scores low, and so does "one" as a number ("his one chance").

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the four scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words for each offence that scores 4 or more, in the order above and " / " between two. Describe the stumble, not a way to fix it. Last line: END.
