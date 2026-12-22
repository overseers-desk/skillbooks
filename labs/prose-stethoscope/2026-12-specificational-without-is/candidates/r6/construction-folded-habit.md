---
vectors: agent-demotion, stacked-statements, folded, told-as-habit
can-start: untried
can-start-why: Not tried first: in every run on record it is asked after flow.
note-stacked-statements: It flags short sentences too, where one makes two statements. It has been run on CVs only.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the four offences below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). Score the four apart.

1. Agent demotion: score 0 to 9 how likely the intended reader is to feel at this sentence that its author would not say it this way out loud, because a thing or an abstraction stands where the one who acted would be. A plain passive, or a thing as the subject in the way people write every day, scores low.
2. Stacked statements: score 0 to 9 how likely the intended reader is to reach the end of this sentence with its beginning gone from them, because it makes several statements before its full stop. The reason counts the statements and names the one the reader has lost.
3. Folded: score 0 to 9 how likely the intended reader is to be given, where they expected to hear what somebody did, wanted or decided, two descriptions with that doing folded up inside them and a verb between that tells little more than how the one stands to the other, as if "I'm hungry, I want this biscuit" had come out as "the degree of hunger is the amount a biscuit can address".
4. Told as habit: score 0 to 9 how likely the intended reader is to hear the habit or the state of a thing described at this sentence, and to have to guess that somebody chose it, did it, or is being asked to do it.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the four scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words for each offence that scores 4 or more, in the order above and " / " between two. Describe the stumble, not a way to fix it. Last line: END.
