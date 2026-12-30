---
vectors: agency,decisiveness,force
cut-off: force=3
can-start: yes
---
{reader}

The text, each paragraph starting with its number:

{text}

Read each sentence in its passage. Score three effects of word choice separately, roughly how many readers in ten would hear each (0 = none, 9 = nearly all). Take as given who did what, the division of credit, what is known and how certain it is. Ask whether different words for exactly that meaning could materially alter the impression. Where the difference would require another fact, a change of actor or stronger evidence, the score is zero.

1. Agency: In describing someone's own contribution, does a word make the person sound peripheral to work the passage shows them doing? A sentence supplying context about somebody else is outside this question.
2. Decisiveness: Does the phrasing make a finding or decision sound less settled than the author has grounds to be? Judge the force of the conclusion within its stated limits.
3. Force: Do the words chosen for the work or its effect make a substantial act sound perfunctory, vague or incidental? A familiar, precise word can carry the full weight of an achievement.

Write a TSV and nothing else. One row per sentence where any score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the three scores comma-separated in the order above, TAB, why: quote the words responsible and say what impression they leave in at most 15 words per reason. Report the reader's impression only, without advice or alternative wording. Last line: END.
