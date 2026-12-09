# defensive-in-replies

A method tried for faults' `defensive` score, so that it stops flagging a reply's answer to an accusation made earlier in its thread. The method did not work. No reader was run; the ratings below are the estimates of the session that devised the method (Opus 5.5).

## Problem

`defensive` asks "how likely a reader is to wonder at this sentence whom it is answering, because it defends against or denies something nobody has said." The fault it exists for is a defence against an objection raised while the text was written: the person who asked for an edit objects, and the AI answers the objection inside the text, where the reader never heard it. An example is a lawyer's letter whose events the AI, told to order them by date, reorders and then says are "ordered by date, not in a random order I came up with".

A reader of the score holds the draft and the reader line, and nothing said before the draft. In a reply, an earlier message may have made the charge the sentence answers. The score then flags the answer.

The case on record is the email of issue #170 as its sender sent it (`../../this-guy-aint/2026-07-tga-register-leaks/letter-b.md`). Kevin's earlier mail had quoted a block of code holding three terms. The sender wrote:

> I had to admit I don't know what "idle ring", "queue presentation" or "layout expose evaluation" mean either; they first arrived with checkin 45fcca1982 ("Additional progress on drawing", 2026-06-21, kevin_walzer), before my first patch of 24 June.

`defensive` scored it 5 and 6 in two runs ("'Had to admit' and 'either' answer an unstated charge, pointing blame at Kevin"; "The checkin date and 'before my first patch' read as denying blame nobody assigned"). speak-like, rewriting the email from prose-stethoscope's table, cut "I had to admit" in each of its four runs on the email and "either" in one (`../../speak-like/2026-12-stethoscope-detection/`). The email no longer answers what Kevin raised.

## The method tried

Three rules, from what the defence is about:

1. A defence of the text's own making (its order, wording, sources, the writer's care) is flagged in any text, since a reader does not raise objections about how a text was made.
2. A denial about the subject, in a text that shows it is a reply ("the block you quoted", a quoted mail), is not flagged unless the thread is supplied and shows that nobody raised the point.
3. A denial about the subject, with no sign of a reply and no thread, is reported as "cannot tell without the thread", not as a flag.

The first rule is defence as metadiscourse, language about the text itself (Hyland). The second and third rest on the presupposition of negation (Givón): a denial is natural only where someone has raised its affirmative.

## Test

Every sentence that `defensive` flagged in `../2026-11-reader-stumble-scores/runs/`, with the number of runs that flagged it, and the estimate under the method. None of these texts is a reply.

| Text:sentence | Sentence | Flagged | Under the method |
|---|---|---|---|
| 015:49 | "I do not say so as a complaint." | 12 | flag (the writer's reason for saying it); the owner's ruling is flag |
| 015:45 | "Nobody chose the lower reading." | 9 | cannot tell |
| 015:79 | "Everyone in the room knew what kind of remark that was, and what it was not for." | 1 | cannot tell |
| 013:86 | "I do not think that is an accident." | 1 | cannot tell |
| 013:131 | "The owner stays the master of the house." | 2 | cannot tell |
| 014:22 | "I was not in that conversation." | 5 | cannot tell |
| 017:3 | "The reason is not intelligence." | 1 | cannot tell |
| 017:34 | "It was not the email." | 7 | cannot tell |
| 017:80 | "Not human, productive. Behaving like a person is not the goal." | 9 | cannot tell |
| 017:100 | "The phrase is Leopold Aschenbrenner's, from *Situational Awareness*, June 2024, where he set 2027 as the year." | 7 | flag (defends its sourcing), though it is a citation |
| 030:3, 030:6, 030:11, 030:13 | the CRITICAL and IMPORTANT orders, the "serious violation", "do not skip any of them" | 1, 2, 2, 1 | cannot tell |
| 031:9 | "…so this procedure files invoices and pays none." | 1 | flag (the text's own scope), though it scopes and does not defend |
| 017:79 | "IV." | 1 | none |

## Conclusion

The method does not work, in the judgment of the session that devised it. It turns the score's flags in standalone texts into "cannot tell": text 015 is the draft its record describes as having "answered charges no reader had made", and its 015:45 would no longer be flagged. It flags two sentences that defend nothing, a citation and a statement of scope.

The fault it made: it treats every text as if part of its context might be missing. An essay, a procedure or a note has no thread outside it; its context is the text and the reader line. A narrower proposal follows from that and is untested: score standalone texts as now, and treat a denial about the subject as "cannot tell" only in a text that shows it is a reply and whose thread was not supplied. Under it, every row above is unchanged, and the sender's sentence is "cannot tell". Where the thread is missing, a reply's defence against out-of-band context cannot be told from its answer to in-band context; that remains open.
