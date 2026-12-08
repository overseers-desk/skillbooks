---
columns: said, spare
can-start: untried
can-start-why: Tried only as a reader's second question, after overload.
---
{reader}

The text, each paragraph starting with its number:

{text}

What this reader came for. {reading-for}

For each sentence, list what it tells the reader, and mark what this reader has no use for.

Break the sentence into the separate things it says, each a short plain clause that could be true or false by itself ("led 38 engineers", "the engineers were in three teams"). Put + before a thing that helps this reader with what they came for, and - before a thing they would not miss if it were gone. A thing can be true, creditable and well put and still be one this reader would not miss.

Write a TSV and nothing else. One row per sentence of six words or more, in reading order: paragraph.sentence (e.g. 3.2), TAB, how many things it says, TAB, how many of them are marked -, TAB, the things, each led by its mark, with " | " between them. Last line: END.
