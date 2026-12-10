# single-pass-versus-multipass

Which questions the prose-stethoscope skill puts to a reader can share one call without changing what the reader hears.

## Problem

A module of the skill is one question put to a fresh reader: a prompt file such as `flow.md`, scoring every sentence from 0 to 9 on one to nine offences, the skill's word for the kinds of fault a module listens for. A score of 4 or more is a flag. The skill gives each module a reader of its own, so a draft is read once for every module. When the runs on this page were made that reader was a `claude -p` call started by the skill's script, `stethoscope.py`; it is a subagent now. A caller may add modules of its own. The caller that has used the skill most, a private method for writing job applications, checks each CV under ten modules, eight of the skill's and two it wrote, with two runs each: twenty calls a draft, which this page calls a listen.

The number of calls was taken from the number of modules. Nothing on record compares modules sharing a call with the same modules asked apart. The reader-stumble-scores lab asked each later question alone because a criterion added to the flow module's call moved, by one point, a score that sat on the line between flagged and not. That is an observation about one borderline score, not a comparison of arrangements.

## What was known before the first call here

From the corpus beside this folder, which holds every module call the skill and the lab made from 16 to 28 November 2026, 16,517 calls recovered from the session store:

- **Cost.** A listen to a CV, ten modules run twice in twenty calls, wrote a median 338,000 tokens of input and 36,700 of output. The workstation those calls ran on has a plugin of its owner's installed, private to him, which at the start of every session adds a document of working rules for agents. This page calls it the plugin's start-up text. It is about 15,600 tokens, and it reaches every call whatever flags the script passes. Over twenty calls that text is nine tenths of the input. About 86% of output is the reader's thinking, the rest its table.
- **Noise.** Over 744 CV listens, where one run of a module flags a sentence, the other run of the same module flags it in 60% (work) to 77% (must-not-conclude) of cases. An arrangement is judged against that, not against full agreement.
- **Overlap.** Of 18,157 sentences some module flagged, 41% were flagged by two or more modules. Taken pair by pair over the 643 listens in which all ten modules ran twice on Opus with every reply complete, and as a share of the flags of whichever module of the pair has fewer: flow and restate flag the same sentence in 70%, learning-path and restate in 48%, frame and must-not-conclude in 46%, level and must-not-conclude in 32%, level and frame in 30%, height and level in 7%. `scripts/overlap.py` prints every pair.

From a study of the skill's readers on twelve procedures written for agents, 575 calls made on 29 November 2026 by another session for the skill's owner. Its record is kept outside every repository, because most of its texts are private. The figures are as its author reports them and were not measured again here:

- A reader that receives the plugin's start-up text scores the faults module's total 47% higher, defensive 35% higher and explained-to 50% higher than a reader in a sealed room, which receives none of it. A sealed room is a fresh home and configuration directory, made as the undercover skill makes one. Every call in the corpus is of the first kind.
- One call holding fifteen scores (flow's nine, faults' five, and one that study was trying out, for a line louder than its matter) lowered faults' total, defensive, glib and explained-to by 32% to 56%. Flow's scores stayed within 14%, except repetition, which rose 28%, and register-shift, which fell 68%.
- With the criteria placed ahead of the text, the same four faults scores fell 25% to 43%. With the text read as two halves in two calls, they rose 17% to 23%.
- It tested no module that scores what kind of author a text shows: height, level, frame, learning-path, work, must-not-conclude and the caller's two. Those are eight of the ten calls in a CV listen.

## Arrangements

- **separate**: each module in a call of its own, its prompt sent as the skill's script sends it.
- **three**: three calls. Flow and faults each in a call of its own as in separate, and every other module together in the third.
- **one**: every module in one call.
- **multi-turn**: one reader in one session. It gets the first module's prompt as the skill sends it, then each later module's question alone, a turn each, with the text and its own earlier replies still before it. A turn returns that module's rows and no other. Setting the modules' scores side by side in one table, and joining their reasons, stays with the caller, as it does for separate calls.

A shared call opens with the reader line, the sentence telling the reader who reads the text, and gives the text once. Then come each module's criteria word for word under the heading `Group <module>:`, numbered as in the module. It asks for one row per sentence where any score is 2 or more, holding one field of comma-separated scores for each group and a reason led by each group's name. A rule a module's own prompt adds to its reason is kept and named for its group. `scripts/arrange.py --show <material>:<arrangement>` prints the prompts and calls nothing.

## Texts

- **cv1 to cv6**: six CVs from the corpus, one author's, each heard under a different reader line. Of the 43 reader lines with a complete listen on 28 November, six were taken in ascending order of the SHA-1 of the line's first 80 characters, so that nobody chose them, and for each the latest version heard. Two of the six are for one post, read by two different readers. Each keeps the wording and facts its listen used, for ten modules: flow, faults, height, level, frame, learning-path, work and must-not-conclude from the skill, and restate and grain, which the method that called the skill supplied as module files of its own and which this repository does not hold.
- **own101, own102, own104**: the three versions of that author's CV which carry his recorded objections and the lines he kept. They are texts 101, 102 and 104 of the private root the reader-stumble-scores lab reads through `--root`, whose location that lab leaves out of its record. Seven modules: the skill's eight less frame, for which these texts carry no fact.
- **essay001, essay004, essay015, essay016**: the reader-stumble-scores lab's texts of those numbers, with flow, faults and height. With three modules, the three-call arrangement is the separate one, so these run separate and one.

The lab's texts carry expectations taken from the author's record. A flag expectation is a place a module should score. A quiet is a line he kept on purpose, which it should not score, and a quiet is broken when it does. Each flag expectation carries the strength of its source: `owner`, he objected in words; `accepted`, someone working with him objected and he accepted it; `audit`, an AI cut the line and he did not restore it; `reading`, a supervising session's reading alone.

The CVs and every run on them are private and sit in `private/`, which git ignores. Results on them are given as counts.

## Decided before running

### Separate, three and one

- Two runs of every call.
- Readers are launched as the skill launches them today (`--mode primed`), so that the separate calls already on record, in the corpus and in the lab's cells, are the control. Only the shared calls are new: 44 calls, being three and one on the nine CVs and one on the four essays, twice each. Whether to repeat these arrangements with sealed readers (`--mode clean`) is for the skill's owner to decide. The sealed calls of the last section are separate calls on the lab's texts alone.
- Measures:
  1. On the texts with expectations, flags met and quiets broken under each arrangement, by the rule of the lab's `tally.py`.
  2. For each module, how often a sentence flagged in a run of a shared call is flagged in a run of separate calls, beside the same figure between two separate runs; and the sum of its scores over a text under each arrangement.
  3. Tokens and reported cost of one run of each arrangement.
  4. Rows of a shared reply whose fields do not hold the number of scores asked for.
- Against sharing a call would count: a flag of strength `owner` or `accepted` that separate calls meet and the shared call loses; agreement with separate runs clearly below their agreement with each other; and a module moving. A module moves when its sum of scores over a CV falls or rises, in at least five of the six CVs, by more than the difference between its two separate runs' sums.
- One wording of the shared prompt, fixed in `scripts/arrange.py` before any call. A second wording is a new arrangement, not a repair of this one.

### Multi-turn

Multi-turn was fixed before any call of its own, after the other three arrangements had been run.

- It runs on the nine CVs and the four essays, twice each, with readers launched as the skill launches them, under the same measures and the same three things that count against.
- The modules are asked in this order, less any a text does not carry: flow, faults, height, level, frame, learning-path, work, must-not-conclude, restate, grain.
- A sealed room is clean for its first session only, so multi-turn is not run with sealed readers.
- Each module sits at one place in the order, so what its place does to it is not separated from the module. A second order, the same modules last to first, is run on the six corpus CVs, twice each, to separate them. It was fixed after the first order's results and before any call of its own. A module that moves in the first order and not in the second owes the move to its place.

### The chain with the skill's own reader

The skill's readers are now subagents, which receive none of the plugin's start-up text, and its script once ran the chain through a flag it has since dropped; its default is multi-turn, with `--parallel` for a reader a module. The chain launches one reader for a run, which works through a chain of files, each naming the next once its reply is written. A question that reaches a reader as a file it opens, inside one working pass, is not the resumed session of the multi-turn above, so it is tested again.

- **Pilot, already seen when this was written.** On cv1, two chain readers and ten separate readers. Neither chain reader opened a file before writing the reply before it, and a chain cost about half of ten separate readers.
- **Texts.** cv1, cv2 and cv3 with their ten modules, and own101 with its seven. Two runs of separate readers and two of the chain on each, the modules in the first order above. cv1's two chains and one of its separate runs are the pilot's.
- **Control.** Fresh separate readers of the same agent type. The separate runs on record carried the start-up text and do not serve.
- **Measures.** Flags a run by module; what becomes of a flag both separate runs agree on; on own101, flags met and quiets broken by the rule of the lab's `tally.py`; tokens and time of a run.
- **Against the chain.** A module moving down by the rule above, counted over the three CVs; an `owner` or `accepted` flag that separate readers meet and the chain loses; a reader that opens a file before its reply is written; a chain that costs no less than its separate readers.

## Results with readers launched as the skill launches them

The shared calls and the multi-turn sessions were made on 29 November 2026: 44 shared calls at $11.55 and 186 turns in 26 sessions at $12.89, as the CLI reports cost. Every reply was complete. The separate arrangement is the runs already on record: for the six corpus CVs their listens of 28 November, and for the lab texts the cells on record, compared on the modules those cells hold. `scripts/compare.py` and `scripts/shift.py` print every figure below.

### One reply for several modules reports less; multi-turn does not

Flags a run, the mean number of flags in one run of the arrangement on one CV, over the six corpus CVs. A sentence flagged on two offences counts twice.

| Module | separate | three | one | multi-turn |
|---|---|---|---|---|
| flow | 14.2 | as separate | 9.1 | 12.1 |
| faults | 3.0 | as separate | 1.4 | 4.5 |
| height | 0.9 | 0.0 | 0.2 | 0.8 |
| level | 1.1 | 0.3 | 0.4 | 0.9 |
| frame | 4.3 | 1.7 | 1.8 | 4.2 |
| learning-path | 0.2 | 0.1 | 0.2 | 0.8 |
| work | 1.5 | 0.3 | 0.3 | 1.9 |
| must-not-conclude | 3.0 | 2.0 | 2.5 | 3.6 |
| restate | 4.2 | 1.0 | 2.0 | 4.9 |
| grain | 1.8 | 1.8 | 1.3 | 2.4 |

By the rule set beforehand for a module moving:

- Under three, height, level, frame, learning-path and restate fell. Under one, those five and flow did.
- Under multi-turn no module fell. Learning-path rose, in six CVs of six. Faults rose in four, short of the rule's five.

### The order of the turns

The second order, the same modules last to first, ran on the six corpus CVs on 29 November 2026: 120 turns in 12 sessions, every reply complete, at $5.43. Flags a run:

| Module | separate | multi-turn, flow first | multi-turn, grain first |
|---|---|---|---|
| flow | 14.2 | 12.1, asked first | 5.9, asked last |
| faults | 3.0 | 4.5, second | 2.2, ninth |
| height | 0.9 | 0.8 | 0.2 |
| level | 1.1 | 0.9 | 0.6 |
| frame | 4.3 | 4.2 | 3.0 |
| learning-path | 0.2 | 0.8, sixth | 0.5, fifth |
| work | 1.5 | 1.9 | 1.0 |
| must-not-conclude | 3.0 | 3.6 | 3.5 |
| restate | 4.2 | 4.9, ninth | 2.9, second |
| grain | 1.8 | 2.4, last | 2.3, first |
| all ten | 34.2 | 36.1 | 22.1 |

- Faults and learning-path do not rise in the second order, so their rise in the first is owed to what was asked before them.
- The second order lowers other modules. By the rule for a module moving, flow, height and restate fell, in six, five and five CVs of six; level and frame fell in three and four. Flow, asked last, kept 53 of the 122 flags both separate runs agree on, where it kept 100 asked first.
- Place alone does not explain it. In the first order restate and grain are asked ninth and tenth and do not fall; in the second, restate is asked second and falls. What the two orders differ in is the reply that opens the session: flow's, the longest table of the ten, or grain's, among the shortest. A reader in a session seems to keep to the measure of its own earlier replies. That is a reading of these figures and was not tested by itself.
- Read sentence by sentence, the flags the first order adds to faults and learning-path are remarks the separate reader also makes, at 3 where the turn gives 4. The flow flags the second order loses are mostly the body of a CV repeating its summary, and with them a few plain ambiguities, such as "the company" where two companies have been named.
- A run in the second order cost $0.45, less than the first order's $0.61, since the longest reply comes last and is never read back.

### Four further orders

Fixed before any call of their own, to tell apart three readings of the two orders above: that flow has to come first, that any long opening reply serves, or that a module falls with its distance from the front. Each runs on the six corpus CVs, twice.

- **flow, then the other nine last to first.** If the nine hold their level, flow at the front is enough.
- **restate, flow, then the rest.** Restate's reply is long too. If the rest hold, a long opening reply serves, whichever module writes it.
- **grain, flow, then the rest.** Grain's reply is short. If flow holds here, flow suffers only when it comes late.
- **height, level, frame, faults, flow, then the rest.** Flow fifth, to see how far it falls by the middle.

The four ran on 29 November 2026: 480 turns in 48 sessions, every reply complete, at $25.12. Flags a run, with the module's place in the order in brackets:

| Module | separate | flow first | flow, then nine reversed | restate, flow | grain, flow | flow fifth | last to first |
|---|---|---|---|---|---|---|---|
| flow | 14.2 | 12.1 (1) | 11.8 (1) | 11.8 (2) | 5.8 (2) | 5.2 (5) | 5.9 (10) |
| faults | 3.0 | 4.5 (2) | 2.9 (10) | 4.0 (3) | 2.1 (3) | 2.6 (4) | 2.2 (9) |
| height | 0.9 | 0.8 (3) | 0.2 (9) | 0.7 (4) | 0.2 (4) | 0.8 (1) | 0.2 (8) |
| level | 1.1 | 0.9 (4) | 0.4 (8) | 1.2 (5) | 0.3 (5) | 1.4 (2) | 0.6 (7) |
| frame | 4.3 | 4.2 (5) | 3.2 (7) | 3.7 (6) | 2.5 (6) | 4.2 (3) | 3.0 (6) |
| learning-path | 0.2 | 0.8 (6) | 0.5 (6) | 0.8 (7) | 0.5 (7) | 0.4 (6) | 0.5 (5) |
| work | 1.5 | 1.9 (7) | 1.2 (5) | 1.5 (8) | 0.5 (8) | 0.9 (7) | 1.0 (4) |
| must-not-conclude | 3.0 | 3.6 (8) | 3.2 (4) | 3.3 (9) | 3.2 (9) | 3.3 (8) | 3.5 (3) |
| restate | 4.2 | 4.9 (9) | 4.2 (3) | 4.3 (1) | 2.8 (10) | 2.6 (9) | 2.9 (2) |
| grain | 1.8 | 2.4 (10) | 3.2 (2) | 2.4 (10) | 2.6 (1) | 1.3 (10) | 2.3 (1) |
| all ten | 34.2 | 36.1 | 31.0 | 33.8 | 20.6 | 22.8 | 22.2 |

- Flow is not special. Asked second it holds after restate and loses more than half after grain. What it needs is a long reply opening the session, its own or restate's.
- The opening reply sets the level of the session. The three orders opened by flow or restate raise 31 to 36 flags a run. The three opened by grain or height raise 21 to 23.
- Height and level also fade with distance. Behind a flow opening they hold at third and fourth place and fall at ninth and eighth. Frame and work fade less.
- Must-not-conclude and grain hold in every order, and restate holds wherever the opening is long.
- So an order that keeps the separate reader opens with flow or restate and asks height, level, frame and faults next. Two of the six orders tried are of that kind, and they raise 36.1 and 33.8 flags a run where separate calls raise 34.2.

### What becomes of a flag both separate runs agree on

Counted over the six CVs and both runs of each arrangement, as 4 or more / 3 / 2 / nothing:

| Module | three | one | multi-turn |
|---|---|---|---|
| flow | | 80 / 22 / 4 / 16 of 122 | 100 / 20 / 0 / 2 of 122 |
| faults | | 8 / 13 / 2 / 1 of 24 | 20 / 4 / 0 / 0 of 24 |
| height | 0 / 4 / 1 / 5 of 10 | 0 / 3 / 4 / 3 of 10 | 6 / 4 / 0 / 0 of 10 |
| level | 3 / 5 / 1 / 3 of 12 | 5 / 4 / 1 / 2 of 12 | 6 / 2 / 1 / 3 of 12 |
| frame | 11 / 11 / 3 / 11 of 36 | 11 / 10 / 1 / 14 of 36 | 26 / 9 / 0 / 1 of 36 |
| learning-path | 1 / 0 / 0 / 1 of 2 | 0 / 1 / 0 / 1 of 2 | 2 / 0 / 0 / 0 of 2 |
| work | 3 / 2 / 3 / 2 of 10 | 0 / 3 / 3 / 4 of 10 | 7 / 3 / 0 / 0 of 10 |
| must-not-conclude | 18 / 1 / 3 / 8 of 30 | 22 / 2 / 0 / 6 of 30 | 27 / 0 / 0 / 3 of 30 |
| restate | 8 / 15 / 6 / 7 of 36 | 18 / 14 / 2 / 2 of 36 | 29 / 4 / 0 / 3 of 36 |
| grain | 7 / 4 / 0 / 1 of 12 | 5 / 4 / 0 / 3 of 12 | 8 / 2 / 0 / 2 of 12 |

Under three and one, part of the loss is a lower score and part a sentence no longer heard. Counting their 3 as a flag does not restore the separate reader: so counted, a shared call has 18% to 67% of its flags in common with a separate run, where two separate runs have 56% to 100% in common.

A module's scores over every sentence of a CV correlate 0.56 to 0.89 between two separate runs. Between a shared call and a separate run they correlate 0.46 to 0.80, and between a multi-turn run and a separate run 0.51 to 0.83. A multi-turn run has nearly as many flags in common with a separate run as two separate runs have with each other for flow, faults, frame, must-not-conclude and restate (62% to 82%, against 67% to 83%). For height, level, learning-path, work and grain, where a run holds one or two flags, it has fewer (36% to 57%, against 56% to 100%).

### Against the author's record

- **own101**, the first version. Separate calls met 4 of 8 `owner` flags, 3 of 7 `audit`, 2 of 6 `reading` and the 1 `accepted`. The three-call arrangement met 2, 0, 2 and 1; one call met 2, 0, 1 and 1; multi-turn met 5, 3, 2 and 1. Of four quiets, multi-turn broke 1 and the others none.
- **own102.** For one module the record holds a single run made with the prompt as the lab's files now assemble it, so one separate run is compared: it met the 1 `accepted` flag and 2 of 5 `reading`. Each shared arrangement, over two runs, met 0 and 1. Multi-turn met 1 and 2.
- **own104**, the final version. Every arrangement met 2 of 3 `reading` flags. Of 3 quiets, separate calls broke 3, multi-turn 2, and each shared arrangement 1.
- **The essays**, against the recorded runs of flow on all four texts and of faults on two. One call met the same flags as separate calls: 2 of 6 on essay001, none set on essay004, 3 of 4 on essay015 and 1 of 1 on essay016. Multi-turn met one fewer on essay015 (2 of 4) and the same elsewhere. No quiet was broken. On essay015 and essay016, the two texts with recorded faults runs, faults' sum of scores was 170 and 178 under separate calls, 114 and 116 in one call, and 164 and 180 in multi-turn.

### Cost of one run on a corpus CV

| Arrangement | Calls | Input tokens read new | Input tokens read from cache | Output tokens | Cost |
|---|---|---|---|---|---|
| separate | 10 | 168,200 | 7,300 | 20,100 | $1.75 |
| three | 3 | 53,100 | 1,700 | 12,300 | $0.67 |
| one | 1 | 18,100 | 2,200 | 8,700 | $0.32 |
| multi-turn | 10 turns | 34,900 | 255,000 | 14,100 | $0.61 |

A call made here is costed at its bill, and a call taken from the record at the rates fitted to those bills, $8.00 a million input tokens read new and $20.00 a million output tokens. Input read new includes what a call writes to the cache. Of the separate arrangement's input, about 156,000 tokens are the plugin's start-up text, received once by each of ten calls. A multi-turn session writes that text to the cache once and reads it back nine times.

### The reply's form

A turn returns the module's rows as a separate call does, and nothing in a table is edited. Of the 2,469 rows of all turns, 1 did not hold the number of scores asked for. In the shared calls every row held the number asked for, and in 4 of the 44 replies every row gave the one-score groups as a single comma-separated list, where a field each was asked for. Those rows are read in order and counted apart.

### What this shows and what it leaves open

- With flow asked first, multi-turn keeps the separate reader at about a third of its cost. No module fell, flags the separate runs agree on were kept, and on the first CV version multi-turn met every objection of the author's that separate calls met and one more, and scored one of the four lines he kept.
- The order of the turns is part of the instrument. Asked last to first, the same ten modules raised 22 flags a run where separate calls raise 34, and flow lost more than half of its own. In the first order faults and learning-path score higher than alone.
- One reply for several modules is a quieter reader. For a CV checked under seven to ten modules, one call and three calls each lost five or six modules by the rule set before running. On the first CV version they met 2 of 8 `owner` flags where separate calls met 4, and no `audit` flag where separate calls met 3.
- The quieter reader also broke fewer of the lines the author kept, 1 of 3 against 3 of 3 on the final version. Three quiets are too few to say which reader is nearer his judgment there.
- For an essay under three modules, one call met every recorded objection separate calls met.
- Every reader in this section received the plugin's start-up text. Multi-turn with sealed readers, a second wording of the shared prompt, and a second author's CVs are untried.

## Results with the skill's own reader

Run on 29 November 2026: 82 readers for the chain and its separate control, the pilot's twelve among them, and eight more readers run multi-turn, two on own101 and six on the three CVs, each module sent to it as a message of its own. A subagent reports no bill, so cost here is tokens at $8.00 a million read new, $0.64 read from cache and $20.00 written. `scripts/files.py` writes the prompt files, `scripts/collect.py` gathers the replies and each reader's tokens, and `scripts/compare.py --mode agent` prints the figures.

### The chain does what it is told and costs about half

- In all eight chains the reader wrote each reply before it opened the next file.
- A reader's first step reads about 3,500 tokens before its prompt.
- One run of ten modules on a corpus CV: separate readers read 73,500 tokens new and 127,000 from cache and write 20,900, about $1.09. A chain reads 26,100 new and 211,300 from cache and writes 13,300, about $0.61.
- In a chain flow thinks as much as a separate flow reader, about 3,000 to 3,700 tokens. Each module after it thinks 0 to 650, where its separate reader thinks 250 to 1,650.

### It hears less of what comes after flow

Flags a run over cv1, cv2 and cv3:

| Module | separate | chain |
|---|---|---|
| flow | 14.2 | 13.8 |
| faults | 2.0 | 4.0 |
| height | 0.8 | 0.0 |
| level | 1.7 | 0.5 |
| frame | 3.2 | 2.7 |
| learning-path | 0.2 | 0.0 |
| work | 1.7 | 1.2 |
| must-not-conclude | 4.2 | 3.7 |
| restate | 4.2 | 3.8 |
| grain | 2.7 | 1.0 |

By the rule for a module moving, none fell in all three CVs; height and restate fell in two. Faults rose in all three.

### On the author's record it loses his objections to level

own101, two runs of each. The third column is the same reader run multi-turn, each module sent to it as a message of its own, the first holding the whole prompt and each later one the question alone.

| | separate | chain | multi-turn |
|---|---|---|---|
| `owner` flags met | 6 of 8 | 3 of 8 | 6 of 8 |
| `audit` flags met | 2 of 7 | 0 of 7 | 1 of 7 |
| `reading` flags met | 2 of 6 | 2 of 6 | 1 of 6 |
| `accepted` flags met | 1 of 1 | 1 of 1 | 1 of 1 |
| quiets broken | 0 of 4 | 0 of 4 | 0 of 4 |
| level, flags in each run | 7 and 13 | 4 and 3 | 6 and 7 |
| cost of a run | $0.78 | $0.40 | $0.66 |

The three `owner` flags the chain loses are all level's.

### Multi-turn, on the three CVs

Fixed before its calls: against it would count a module falling in all three CVs by the rule above, or an `owner` flag lost on own101. Six readers, two on each of cv1, cv2 and cv3, each launched by a small calling agent that sent it the ten modules one turn at a time, in the first order above. Flags a run:

| Module | separate | chain | multi-turn |
|---|---|---|---|
| flow | 14.2 | 13.8 | 14.0 |
| faults | 2.0 | 4.0 | 3.8 |
| height | 0.8 | 0.0 | 0.2 |
| level | 1.7 | 0.5 | 1.3 |
| frame | 3.2 | 2.7 | 3.8 |
| learning-path | 0.2 | 0.0 | 0.7 |
| work | 1.7 | 1.2 | 0.7 |
| must-not-conclude | 4.2 | 3.7 | 4.8 |
| restate | 4.2 | 3.8 | 4.5 |
| grain | 2.7 | 1.0 | 2.3 |
| all ten | 34.9 | 30.7 | 36.1 |
| readers' cost of a run | $1.11 | $0.61 | $1.00 |

- No module fell in all three CVs. Height, frame and restate fell in one each. Faults and learning-path rose in two, as they do after flow in every form of multi-turn.
- A run's flags have as many in common with a separate run as two separate runs have with each other: flow 75% against 80%, frame 79% against 84%, must-not-conclude 91% against 88%, grain 70% against 62%.
- Every reader answered each module in the turn that asked it. Two readers wrote a reply twice, within that same turn, to mend its form.
- The readers cost 88%, 94% and 91% of their separate readers. A reader taken through ten turns reads its own growing record back each time, 600,000 to 700,000 tokens from cache a run, which takes most of what it saves by starting once.
- Four readers first wrote an empty or placeholder file under a wrong name, and have no way to remove it.

### What this shows

- The chain fails by what was fixed beforehand: separate readers meet three `owner` flags that it loses.
- The loss belongs to the chain's single working pass and not to multi-turn. Run multi-turn, the same reader meets every `owner` flag separate readers meet.
- Multi-turn hears what separate readers hear, on the three CVs and on the author's record, and it is hardly a saving. Its readers cost 84% to 94% of separate readers, and the calling session spends a step on each module.
- So with this reader multi-turn can stand in for a reader a module, and save about a tenth. What multi-turn saved in the runs above was the plugin's start-up text, which this reader does not receive.
- Two slips of form in about 160 replies: one row set with a comma where the TAB before the reason belongs, and one reply without END.
- On this workstation a reader is not wholly out of the plugin's reach. When a reply it writes holds a name the plugin guards, a hook's warning lands in the reader's context; three chain readers reported one.
- One author's CVs and two runs of each arrangement.

### What the skill does, and why

The skill's default is multi-turn, tested above. One reader answers a run's modules a turn each, a turn being one module's question and the reader's reply to it. For each run the script prints one line of file paths: the opening module's whole prompt, then each later module's question alone. The calling session launches a reader with the first path, and sends it each later path as a message of its own once the reply before is written. Each module's file says in a `can-start` line whether it can open a session. The module that opens is the first one named whose line says yes, which among the skill's modules only flow's does, and the rest follow in the order the caller names them. With `--parallel` each module gets a separate reader. The same happens where one module is named, or none named can open.

Why multi-turn is the default:

- It passed both tests fixed beforehand for hearing what separate readers hear: no module fell in all three CVs, and on own101 it met the same 6 of 8 `owner` flags.
- Its readers cost about a tenth less than separate readers. That is hardly a saving, as the list above says, and would not by itself be worth the change.
- It starts one reader for a run where ten modules with separate readers start ten. This is the reason of the skill's owner. The sessions that call the skill for him often check several CVs at once, about six, and each check with separate readers starts ten or twenty readers together. He observed, with medium to high confidence and without measuring, that such bursts brought his workstation near to freezing for a minute or two, about once in fifteen minutes while several CVs were being written.
- He also judged that a caller would expect to ask for parallel readers by a parameter, and to get multi-turn without one.

The skill asks callers to name the modules in the order flow, faults, height, level, frame, then the others. Six orders were compared above with the earlier reader, which received the plugin's start-up text, and with this reader only this one was run. In the six, a session seemed to keep to the measure of the reply that opened it, so flow, whose reply is the longest, opens. Height and level faded when asked late, so they come early. Faults scores higher after flow than alone with both readers. Learning-path did so in every CV with the earlier reader and in two of three with this one.

Whether multi-turn takes longer on the clock than separate readers was not measured. It is serial, so a longer wait for each draft is to be expected.

## With and without the plugin's start-up text

Whether the start-up text makes the reader more useful, where useful means meeting the author's recorded objections without scoring the lines he kept. A higher score says nothing on that by itself.

- **Texts and modules.** The reader-stumble-scores lab's texts that carry expectations for faults (013 to 017, 019, 021 to 026, 030 and 031), with faults; essay001, essay004, essay015 and essay016 with flow, faults and height; own101, own102 and own104 with their seven modules.
- **The two readers.** The reader that receives the start-up text is the runs on record in the lab's cells. The reader that does not is a sealed room, each module in a call of its own: three runs on the public texts, two on the private ones.
- **Decided before running.** For each module, over the same number of runs of each reader: flags met by strength and quiets broken, flags a run, and how many flags two runs of one reader have in common. The start-up text makes the reader more useful if with it the reader meets more `owner` or `accepted` flags and breaks no more quiets. It makes the reader less useful if with it the reader breaks more quiets and meets no more of those flags. Anything else is reported as a trade, in counts.

### Result

114 sealed calls on 29 November 2026, every reply complete, at $5.29. Each read about 1,000 tokens beyond its prompt, where a call that receives the start-up text reads about 15,600. `scripts/readers.py` prints the figures. A text counts for a module when the record holds runs of that module made with the prompt as the lab's files now assemble it, which it does for flow on six texts and for height on the three CVs alone.

| Module | Texts with runs of both readers | Flags met: with the text | without | Quiets broken: with | without | Flags a run over the texts: with | without |
|---|---|---|---|---|---|---|---|
| flow | 6 | 2 of 6 | 3 of 6 | 0 of 3 | 0 of 3 | 64.0 | 54.0 |
| faults | 14 | 15 of 21 | 14 of 21 | 0 of 17 | 0 of 17 | 101.7 | 81.2 |
| height | 3 | none set | none set | 1 of 9 | 0 of 9 | 2.5 | 1.5 |
| level | 3 | 5 of 11 | 4 of 11 | 1 of 9 | 1 of 9 | 14.5 | 11.0 |
| learning-path | 3 | 1 of 7 | 1 of 7 | 0 of 8 | 0 of 8 | 2.5 | 2.5 |
| work | 3 | 4 of 6 | 2 of 6 | 0 of 8 | 0 of 8 | 4.5 | 4.0 |
| must-not-conclude | 3 | 5 of 9 | 5 of 9 | 1 of 9 | 1 of 9 | 9.0 | 10.5 |
| all | | 32 of 60 | 29 of 60 | 3 of 63 | 2 of 63 | 198.7 | 164.7 |

- **The start-up text adds about a fifth more flags and no clear gain on the author's record.** Of the flags of strength `owner`, each reader met 4 of 8: with the text, 1 of level's five, work's one and must-not-conclude's two; without it, 2 of level's five and must-not-conclude's two. By the rule set beforehand it is a trade.
- **Where the extra flags fall.** Counting a flag raised in most runs of one reader and in no run of the other, 30 belong to the reader with the text and 14 to the reader without, and 105 are raised in most runs of both. Of the 30, 13 are faults' total, 6 flow's unanchored reference and 4 glib. On the lab's public texts the two readers part on two of the author's rulings. The reader with the text meets one more of his nine objections to a total, 5 against 4. The reader without it meets the forgotten beat of text 001. Neither scores any of the five totals he kept.
- **Score by score**, flags a run over the texts, with the text and without: total 37.7 and 27.0, glib 52.7 and 43.3, defensive 7.8 and 6.5, flow's unanchored reference 23.7 and 14.0, its long dependency 7.0 and 4.3, its register-shift 0.0 and 2.2.
- **The join the reader-stumble-scores lab was built on**, the forgotten beat at sentence 19 of its text 001, scores 3, 3 and 4 in three runs with the text and 3, 4 and 4 without. It sits on the cut-off under both. The deliberate deferral of text 004 scores 3 in every run of both.
- **Steadiness.** Two runs of faults have 70% of their flags in common with the text and 66% without; two runs of flow, 66% and 71%.
- **Cost.** A run of seven modules on one of the author's CVs, each in a sealed call of its own, cost $0.35. The same seven modules as multi-turn with the start-up text cost $0.47.
- **Limits.** The runs with the text were made over two weeks in which the text itself changed, and the runs without it on one day. The private texts have two runs of each reader. Every text is one author's.

## The order of a CV check's modules, December 2026

Begun on 11 December 2026, after the five-module release, which asks a CV's modules a turn each of one reader. The question is where impression, whose level score is the one known to fade, should be asked among a CV's modules, and whether level heard less inside impression because of its place or because it shared a turn with unwanted.

- **Arrangements**, each a turn each of one sealed reader on CVs 101, 102 and 104: impression fourth, after stance (as released); impression second, before faults; impression third, after flow and faults, the earliest the skill's order allows; and level in a turn of its own beside unwanted in another. Each is named in `../2026-11-how-many-scores/scripts/turns.py`: `cv-released`, `cv-impression-second`, `cv-impression-third`, `cv-fix-shipped`.
- **Measure**: run-lines at which level scores 4 or more on its recorded objections on CV 101, and the owner's recorded objections and kept lines scored by any score on the three CVs.
- **Runs** sit in `../2026-11-how-many-scores/private/calls/turns/`. `turns.py judge` prints the comparison of any two arrangements.
- **What it set**: the skill asks modules in the order each module file's `order:` line gives. Flow, faults and impression are the first three by this test. Stance and selection follow in the order `cv-impression-third` asked them, and construction and purpose take places nobody has tested with impression.
- **Open**: four runs or fewer for each arrangement, and the same released arrangement gave different figures on two days. Whether stance or selection is better asked fourth, and where construction belongs when a caller names it with impression.

## Restate inside flow's turn, December 2026

Flow asks restate as a turn of its own, after its other nine scores. The ground is one sentence: in a CV draft (`../2026-11-how-many-scores/private/flow-loop-2026-11-30/texts/cv0922.md`, private), a sentence patched until its author could not say what it meant scored 2 when restate was a clause of long-dependency, and 4 or 5 when restate was asked after the nine. Restate was never tried as a tenth score of flow's one turn.

- **Arms.** A: `candidates/flow-ten/flow.md`, flow's nine and restate as one turn, the criteria word for word. B: flow as shipped, the nine then restate as two turns.
- **Reader.** The skill's own `stethoscope-reader` subagent on Opus, launched from the prompt files the skill's script writes, as in `../2026-11-how-many-scores/private/flow-loop-2026-11-30/` (`mk.sh` lays out an arm's prompts and `report.py` prints the target and guard sentences).
- **Texts and runs.** cv0922 (target: restate at the patched sentence), 001 (the hiccup and its two tangled sentences), 004 (the deliberate deferral, a guard), and the email before and after its author's repair (out-of-order target and guards). Three runs an arm a text.
- **Result:** `results/restate-in-flow-2026-12-11.md`.
- **Decided before running.** A replaces B if restate scores the patched sentence 4 or more in at least as many runs as under B, and none of flow's nine moves at a target or guard by more than one run in three. Otherwise B stays.

## Running

```
scripts/material.py corpus <archive> <unit> <out.json>
scripts/material.py lab <lab-dir> <texts-root> <text-id> <out.json> <module>=<prompt>+<format> ...
scripts/arrange.py [--cap USD] [--mode clean|primed] [--runs N] [--jobs N] <material.json>:<arrangement> ...
scripts/compare.py <runs-dir> <materials-dir> [--separate <archive>] [--cells <root> ...] [--mode clean|primed]
scripts/shift.py <runs-dir> <materials-dir> <archive> [--cells <root> ...]
scripts/overlap.py <archive>
scripts/files.py <material.json> <folder> <separate|multi-turn> [runs]
scripts/collect.py <agents-dir> <materials-dir> <out-dir> [<transcripts-dir>]
scripts/readers.py <clean-runs-dir> <materials-dir> --cells <root> ... [--lines]
```

A material file holds one text as its modules' prompts. `<archive>` is the corpus archive beside this folder, and `<unit>` the folder in it that holds one listen's calls. `--cells` takes the reader-stumble-scores lab's folder and any private root. `arrange.py` launches readers as the skill does unless `--mode clean` is given. `<prompt>+<format>` is a pair of the reader-stumble-scores lab's three-digit ids, as in `003+015`. `--mode primed` launches a reader as the skill does. `--mode clean` launches it in a sealed room made as the undercover skill makes one, a new room for every call.
