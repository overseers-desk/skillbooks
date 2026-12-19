# E — Employer's eye

E puts the document before readers who play the employer, and checks its claims against their sources. `hire.md` gives the order.

Each reader here is a fresh agent that holds its brief and nothing of a session's standing instructions: start the kind of agent that is handed a file to read and a place to answer. `bin/examine.py` writes the briefs and reads the replies; it starts no agent.

## The common-sense reading

One agent gets the advertisement and the first draft (`bin/examine.py common-sense`). It lists from the advertisement alone what the employer most needs done, then reads the document against that. It is asked by name both for lines finer than a reader would expect and for claims too general to hold, because a reader asked only where a text falls short names detail it wants and no line too fine. If it cannot say in one sentence what the applicant works on, it was given an index of a career.

## Judges

Judges choose among the approaches, and comment on the second version.

- **A choice is between two versions**; a score given to one text alone moves from run to run. Each pair of approaches goes to two judges, one of each wording of the brief, in opposite orders: `bin/examine.py judges` writes a pair's four briefs, of which `a-XY` and `b-YX` are answered first, and `tally` reads the replies present. Where they agree, the pair is decided. Where they differ, the other two briefs of the pair are answered, each wording in its other order. A pair still level shows no preference, the judges having followed the order (`cases/judges-whose-verdict-followed-the-model-or-the-order.md`); the writer takes either forward and says so in the register. The winner of a pair meets the next approach.
- **Two judges comment**, one of each wording of the request (`bin/examine.py comments`), on what should be different in the second version. A judge knows the candidate only from the document, so a comment says how the document read; what to do about it is the writer's to choose from the candidate file. A judge asked what should be different names something whether or not anything needs changing, so each comment is weighed against the level of the document before anything is added. What a comment asks for that the candidate file or the sources keep out goes to the register.
- **One model judges every comparison in a search**, named in `examine.md`: two models can reverse each other on a pair, and three agreeing are still one opinion.
- **A judge's brief holds the advertisement and the versions, as `bin/examine.py` writes it, and nothing of the writer's view of the reader.** A judge told what the reader values will value it (`cases/judges-briefed-with-the-writers-own-inference.md`).
- **Judges do not hear dryness**, and they prefer the advertisement's own words and the cadence of machine-written prose (`cases/machine-cadence-in-a-personal-document.md`).

## Sources

The check is made whole on the third version, since one made only on what changed misses a claim re-worded in between. The source's words are written beside the document's; without them the writer reads its own words as the source's (`cases/a-sources-check-made-without-the-sources-words.md`). A claim holds when it says no more than its source in degree, extent and certainty: the source's nouns under a stronger verb, or without the place or the "most" that bounded it, is a step past (`cases/a-statement-of-intent-carried-to-another-post.md`). A superlative needs a source a reader could open, and a title or a date is given as a referee would give it.

The document is then read against each held-back fact, pitfall and default in the candidate file, one at a time. Whether a low-confidence assumption about the candidate may go in the document is one of the candidate file's defaults; one about the hirer may shape the document. The document carries the candidate's contact details from the candidate file, or `examine.md` says it does not.

The first full draft is compared by script (`bin/examine.py compare`) with what the candidate has already sent to the same employer or recruiter. A clause they share is said again from the fact, unless it is a named source's wording or wording the candidate file says stands: a reader holding both documents reads a sentence found twice as a template (`cases/sentences-shared-between-documents-of-one-search.md`).

A version in another language goes through E in that language; a translation of a text that has been through E has not.

## The candidate reviews

The candidate reviews the register, across applications, and whichever documents the candidate chooses to open. A corrected fact, or a change in what may be said, is entered in the candidate file as what is now so, with its row in the provenance file. `examine.md` records whether any check had raised an objection of the candidate's to how a document is written.
