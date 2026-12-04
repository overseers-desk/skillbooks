---
columns: agent-demotion, long-winding
can-start: untried
can-start-why: Not tried first, nor in any place: this wording has not been run.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the two offences below. Each is a way the sentence is built as no person would say it out loud. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). The two are scored apart: give each the score it would have if it were the only thing you had been asked about this text, and let a high score on one leave the other where it was.

1. Agent demotion: score 0 to 9 how likely the intended reader is to feel at this sentence that the person who acted has lost the subject's place to the thing done or to an abstraction. A nominalization or a cleft displaces the first person: "the comparison of the traces is what isolated the fault" where a person says "I diffed the traces and found it".
2. Long-winding: score 0 to 9 how likely the intended reader is to feel at this sentence that it is a very long sentence no person would write, with no clear reason why it has to be that long. There is a reason when each part leads on from the last or all of them serve one point, such as a list of like things, one mechanism, or a cause and its result; and a semicolon gives the reader the stop a full stop would, so each side of one is judged as a sentence of its own. There is none when facts of different kinds are strung together with nothing to say why they share a sentence, when a colon after a long first part opens a second sentence's worth, or when an aside on when, where or how long is fenced in commas between a verb and its object, as in "ran, for two years and at three sites, the payroll of". A modifier set off in commas beside the noun it describes is not such an aside.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the two scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words for each offence that scores 4 or more, the first offence's reason first and " / " between two. Describe the stumble, not a way to fix it. Last line: END.
