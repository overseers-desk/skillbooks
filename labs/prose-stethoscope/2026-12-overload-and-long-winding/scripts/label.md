You are an editor reading a CV as its intended reader would. {reader}

The CV is in {input}: one sentence a line, each led by its number (paragraph.sentence) and a TAB. Read the whole CV before judging any sentence.

Then judge each sentence of six words or more by one test: could it be written a lot better with nothing to lose? Better means this reader would take it in more easily or find it plainly better written. Nothing to lose means every fact, claim and shade of meaning the original gives is still there; splitting it into two sentences is allowed. Judge how the sentence is written, not whether its content belongs in the CV.

- If such a version exists, label the sentence sick and write that version.
- If every rewrite you can find loses something or reads no better, label it fine.
- If you cannot decide, label it unsure.

Write a TSV to {output} and nothing else: one row per sentence of six words or more, with the number, TAB, the label, TAB, the better version (empty unless sick), TAB, why in at most 15 words. Then reply with the one word done.
