# HIRE — writing a candidacy

HIRE is a pipeline of four stages by which an AI agent writes the document that puts one candidate forward for one post: a CV, and the written answers that travel with it. It starts from a post already judged worth answering.

An agent given a candidate's record writes a CV that is correct, complete and addressed to nobody, and cannot see it, because it checks its sentences against the thought it already holds. HIRE therefore fixes the reader before any sentence is written, and puts the draft before readers who are not the writer.

## The order of a run

1. H, Hirer (`h-hirer.md`), writes `brief.md`.
2. I, Inventory (`i-inventory.md`), supplies what the application takes from the candidate file, and decides what the file is silent on.
3. R, Reframe (`r-reframe.md`), sets out the approaches, has judges choose among them, selects the facts and writes the first full draft, which the writer reads against the description of the genre.
4. The sentence readers, who are the writer's own check, and the common-sense reader of E, Employer's eye (`e-employers-eye.md`), read the first draft, which is also compared by script with what the candidate has already sent the same employer. The writer makes the second version from their reports.
5. Two judges comment on the second version. The writer reads both comments before changing anything, and makes the third version once.
6. The third version gets the sources check and the writer's own reading of the whole document, and takes their corrections.
7. The sentence readers read it again, and the writer makes the fourth version from their rows, rewording or cutting without changing what any sentence claims.

The fourth version is the document sent, and the run stops there at the latest. A document that has stopped is not thereby right, so `examine.md` then says what remains: the rows left standing and why, any check that could not be run, and the decisions in the register that most deserve the candidate's eye. Whoever asked for the document gets that account in ten lines or fewer, unless they allow more.

Every check goes into `examine.md` with what came of it, and its evidence into `examine/`: what each reader was given and answered, and each command with its output. A reader run as a skill or an agent leaves no file of its own, so whoever ran it saves both. Nothing else of a reader's session belongs in the folder.

A task is done when the act that finishes it has been done and seen: the file built and opened, the commit pushed, the open item closed or handed to the candidate by name. A file's time is read from the clock, since one written from memory is wrong (`cases/a-task-reported-done-without-the-act-that-finishes-it.md`).

Paths are given from the pipeline's folder. `specs/` gives the form of each file a run writes. A rule that reads as arbitrary names the case in `cases/` that explains it.

## Above the single application

A candidate applies to a hundred posts or more in one search and does not sit with each, so three files live above the application, in the candidate's own repository.

- **The candidate file** holds what is true of the candidate and what the candidate allows to be said, with defaults for where the record is silent, so that an application reads it and does not have to ask. It does not say how a document is to be worded or ordered, which R and E settle for each reader.
- **The provenance file** records each time the candidate said something an entry rests on, because an agent writing up what a candidate said hardens it: "I don't drink tea" becomes "never buy tea". Whoever writes or changes an entry adds its rows, and checks the entry's degree, extent and certainty against the quote. Nothing else reads it.
- **The assumption register** has a row for each assumption made in any application, about the hirer or, where the candidate file was silent, about the candidate. The candidate reads down it across applications and marks rows agreed or not. A row marked wrong corrects the candidate file, or becomes a standing assumption about that kind of hirer.

Each application has a working folder of its own. HIRE writes in these places and nowhere else.

## Written answers beside the CV

A form's questions are answered by the same four stages. An answer's angle is chosen before it is drafted: from the candidate file where the candidate has given one for that kind of question, otherwise as a registered assumption. Where none is chosen the judges end up choosing it, and nobody decided what the answer argues (`cases/an-answer-drafted-with-no-angle-chosen.md`). A word allowance is a ceiling, and the text ends at the last sentence the reader would miss (`cases/length-set-by-the-allowance.md`).
