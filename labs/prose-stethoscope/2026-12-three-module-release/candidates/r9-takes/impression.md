---
vectors: level, unwanted, stray-inference
can-start: untried
can-start-why: Not tried first. Tested asked third, after flow and faults, and fourth, after stance.
order: 3
---
{reader}

The text, each paragraph starting with its number:

{text}

What the author wants this reader to take from the page. {taken-for} {unwanted}

Score each sentence on the three offences below. Each is a way the sentence can leave this reader with something other than what the author wants them to take from the page. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). The three are scored apart: give each the score it would have if it were the only thing you had been asked about this text, and let a high score on one leave the others where they were.

1. Level: score 0 to 9 how likely the intended reader is to place the author lower than they are to be taken for at this sentence because of what the author chose to tell here about their own part: the kind of thing someone at that standing would not stop to report. Count every reader who would notice that, however sound the line is otherwise.
2. Unwanted: score 0 to 9 how likely the intended reader is to be led by this sentence toward one of the conclusions the author does not want drawn, or to take the author for someone other than they are to be taken for, in another line of work or at another stage of it.
3. Stray inference: score 0 to 9 how likely the intended reader is to draw a conclusion the sentence has no use for, from a word or phrase it could do without. A conclusion that helps the sentence's point, or a detail that suggests nothing, scores low.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the three scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words for each offence that scores 4 or more, in the order above with " / " between them. Describe the stumble, not a way to fix it. Where unwanted (2) scores 4 or more, the why names what the reader concludes. Last line: END.
