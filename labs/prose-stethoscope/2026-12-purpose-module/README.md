# Does a reader hear the words inside a sentence that work against it?

## The question

A sentence can be worth its place and still hold a word or phrase that fights what the sentence is for. The known case is "a very small team", on most of the CVs that a private job-application method, whose files this repository does not hold, wrote for one candidate. The sentence tells of a system he built, which its reader came for, and "a team" would have been as true. `selection`'s `work` scores what a sentence is about, so it passes the sentence whole. `impression`'s `level` scores whether what is told suits the author's standing; it heard the phrase, mostly below the cut-off of 4.

A vector here is one thing a reader scores each sentence on, a column of the skill's table. The `purpose` module scores this fault on its own vectors, and `candidates/` holds the ones tried further, reworded or as they were. This experiment asks whether the vectors hear the known case, whether the other words they flag are ones the text would be better without, and whether they hear as well asked as a further question of `impression`, whose readers also say what a sentence leads them to conclude of its author.

## What is read

Texts known to hold the phrase, one or more for each kind of job applied for, so that the same words stand in different sentences before different readers. Some are texts where the phrase may serve the sentence, as when the point is how much was done by how few.

## Running it

```
scripts/prepare.py prompts private/list.tsv private/<run> --module candidates/words.md
scripts/prepare.py table private/list.tsv private/<run> --module candidates/words.md
```

The first command prints a line for each reader. Asked by itself, a module is one path, which goes to a `stethoscope-reader` agent of its own; the second command is for when every reader has answered. With `--session --module candidates/impression.md` a line holds several paths, sent to the same reader one at a time, each after it has answered the last. `private/` holds the list of texts, the prompts and the replies, and is not committed. The vectors are defined in the module files and nowhere else.

## Reading the output

- A row counts as hearing the known case only where the words it quotes are the ones at fault. The same sentences hold other phrases a reader may stumble on.
- A flag on anything else is judged on its page: write the correction it implies, and ask whether the reader would think better of the author for it. A limit that makes a claim believable, or a low starting figure that makes a result visible, is a flag the module should not have raised.
- Two vectors that quote the same words for the same reason are one hearing under two names.
- In a session, a new vector's flag adds nothing to `impression` where `level` or `unwanted` has flagged the same sentence for the same reason.
