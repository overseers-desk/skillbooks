---
columns: agent-demotion, bookish, long-winding
can-start: untried
can-start-why: Not tried first, nor in any place: this wording has not been run.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the three offences below. Each is a way the sentence is built as no person would say it out loud. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all). The three are scored apart: give each the score it would have if it were the only thing you had been asked about this text, and let a high score on one leave the others where they were.

1. Agent demotion: score 0 to 9 how likely the intended reader is to feel at this sentence that the person who acted has lost the subject's place to the thing done or to an abstraction. A nominalization or a cleft displaces the first person: "the comparison of the traces is what isolated the fault" where a person says "I diffed the traces and found it".
2. Bookish: score 0 to 9 how likely the intended reader is to feel at this sentence that a bookish connective or a Latinate pick stands where a plain word exists: "thereby", "moreover", "prior to", "subsequently", "utilize", "which precedes the migration" for "before the migration". The ordinary speech-relative ("which is why I held it") is not this; the test is whether the author would say the word across a desk.
3. Long-winding: score 0 to 9 how likely the intended reader is to feel at this sentence that it stretches across what should be two or three sentences, splicing clauses with colons, dashes, semicolons and parentheticals so that the reader never gets a full stop, while carrying no more than the same clauses would as separate sentences.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the three scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words for each offence that scores 4 or more, the reasons in the order of the offences with " / " between them. Describe the stumble, not a way to fix it. Last line: END.
