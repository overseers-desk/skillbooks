---
columns: forgotten-beat, unanchored-reference, missing-link, repetition, contradiction, register-shift, long-dependency
can-start: untried
can-start-why: A candidate of the how-many-scores lab, not tried in a session of several modules.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the seven offences below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all).

1. Forgotten beat: for a paragraph's last sentence, score 0 to 9 how likely the intended reader is to be left waiting for something this sentence opens which the next paragraph does not take up.
2. Unanchored reference: score 0 to 9 how likely the intended reader is to have to search at this sentence for what a word (a name, "we", "this", a term) refers to, or to be confused because it relies on something the text only gives later.
3. Missing link: score 0 to 9 how likely the intended reader is to have to work out alone how this sentence connects to the one before, or to have expected this sentence to deliver a point, find that it does not, and take that as a fault in the writing rather than a deliberate setup.
4. Repetition: score 0 to 9 how likely the intended reader is to feel at this sentence that they are being told something they were already told.
5. Contradiction: score 0 to 9 how likely the intended reader is to feel at this sentence that it conflicts with something earlier.
6. Register shift: score 0 to 9 how likely the intended reader is to be jarred by a change of voice at this sentence that the text has not prepared; a sentence that announces a story is about to start counts as preparation.
7. Long dependency: score 0 to 9 how likely the intended reader is to have to hold words in mind at this sentence because the words that belong together sit far apart.

Spelling and grammar do not count.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the seven scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words except as the special instruction below requires. Describe the stumble, not a way to fix it. Last line: END.

Special instruction for the why field. Where contradiction (5) scores 5 or more, the why field must also say whether the conflict is real or only apparent, and why you think so. If it is apparent, quote the words that create it, say how they mislead, and say that the point itself holds. If it is real, name the two claims that cannot both be true. Leave any new wording to the writer. This changes the text you write, not the score: score what the reader feels, whatever your diagnosis.
