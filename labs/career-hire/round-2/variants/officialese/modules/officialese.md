---
columns: officialese
can-start: untried
can-start-why: Not tried first, nor in any place: this wording has not been run.
---
{reader}

The text, each paragraph starting with its number:

{text}

Score each sentence on the offence below. A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all).

1. Officialese: Sentence machinery no one uses when speaking as themselves. Nominalizations and clefts displace the first person: "the comparison of the traces is what isolated the fault" where a person says "I diffed the traces and found it". Bookish connectives and Latinate picks stand where a plain word exists: "thereby", "moreover", "prior to", "subsequently", "utilize", "which precedes the migration" for "before the migration" — the ordinary speech-relative ("which is why I held it") is not this; the test is whether the claimed author would say the word across a desk. A technical justification twenty or thirty words long sits inside parentheses between one verb and the next, and the sentence carries on after the bracket closes; a person breaks the sentence, or moves the justification to a footnote or its own paragraph. Deliverables are introduced by their own filenames — "02-retry-backoff.patch adds jitter to the retry loop", item after item down a list — where a person names the problem and lets the file carry its own name. Pointing is not the leak: a commit hash that locates a change, a test name with its tally, an error string quoted as evidence are how members point at things; the leak is the artifact's catalog name doing the work of saying what was wrong. The question is: is the sentence built the way the claimed author would say it out loud? Example: a postmortem line reading "The examination of the deploy history is what surfaced the regression, which precedes the migration" — a person writes "I went through the deploy history and found the regression; it was there before the migration". A release note reading "the uploader now resumes interrupted transfers (each chunk carries a rolling checksum and the manifest records the last acknowledged offset, so the server can replay from that point) and deletes its temp files on completion" — a person ends the sentence at "transfers" and gives the checksum scheme its own line. Score 0 to 9 how likely the intended reader is to feel at this sentence that it is not built the way its author would say it out loud.

Write a TSV and nothing else. One row per sentence where the score is 2 or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, the score, TAB, why: in at most 15 words, what the reader meets at this sentence. Describe the stumble, not a way to fix it. Last line: END.
