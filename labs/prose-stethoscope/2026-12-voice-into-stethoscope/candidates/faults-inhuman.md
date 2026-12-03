---
runs: by-default
columns: total, defensive, glib, explained-to, shouted, inhuman
can-start: untried
can-start-why: Not tried first. Its prompt has no place for the reader line, so a session it opened would not tell the later modules who reads. This wording has not been run.
---
The text, each paragraph starting with its number:

{text}

Score each sentence on the six offences below. A score is roughly how many readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all).

1. Total: for a sentence that allows no exception (no, nobody, none, never, always, every, all, cannot, only, the one, the whole), score 0 to 9 how likely a reader is to think at once of a plain exception and doubt the sentence for it.
2. Defensive: score 0 to 9 how likely a reader is to wonder at this sentence whom it is answering, because it defends against or denies something nobody has said.
3. Glib: score 0 to 9 how likely a reader is to find this sentence glib: a confident line that sounds settled and says less than it seems to, or a line shaped as a saying where a plain statement belongs: two clauses joined by "and" or "so", the second capping the first, as in "The kitchen is where a restaurant is made, and the menu is how it is sold" or "A recipe is a list of steps, and steps are what a cook can follow"; nearly every reader hears that shape, whatever the line says. A quotation, a saying offered as one, or verse does not count.
4. Explained to: score 0 to 9 how likely a reader is to feel talked down to at this sentence, because it tells them what any adult already knows or can see for themselves.
5. Shouted at: score 0 to 9 how likely a reader is to feel shouted at or ruled over at this sentence, because its wording, its typography or a label on it claims more urgency, importance or authority than what it asks of them.
6. Inhuman: score 0 to 9 how likely a reader is to feel at this sentence that no person would have built it this way: an action with nobody doing it, as a noun or as a passive; a clause standing where a person would stand; a filename where the thing itself belongs. A sentence that is merely plain or dull scores 0. A line shaped as a saying is scored under glib (3), not here.

Spelling and grammar do not count. For the sixth score alone, the way a sentence is built counts.

Write a TSV and nothing else. One row per sentence where any offence scores 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the six scores comma-separated in the order above, TAB, why: what the reader meets at this sentence, in at most 15 words. Describe the stumble, not a way to fix it. Where total (1) scores 4 or more, the why names the exception the reader thinks of. Last line: END.
