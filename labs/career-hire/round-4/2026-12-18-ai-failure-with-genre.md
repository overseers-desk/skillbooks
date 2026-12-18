# AI writers miss the CV's genre, and an example does not teach its form

A study, December 2026, of first drafts written under HIRE's text, with its judges skipped and a reduced record. HIRE is the method in this repository (`pipelines/career-hire/`) by which an AI writer drafts a candidacy for a post. Paths starting `i-rate-2026-12-18/` are in the outside folder, `/var/local/aesop/career-hire`. Every figure below is recomputed by `i-rate-2026-12-18/data/measure.py` from the files in `i-rate-2026-12-18/data/` and from the candidate's comparison CVs, kept in the candidate's repository.

Three AI writers, Opus 5.5, Opus 4.8 and Codex, wrote first drafts for two posts in three situations: writing directly, with another person's CV in hand as an example, and told they had written that CV themselves. Their drafts are set against 92 CVs that other people wrote for senior posts, the comparison CVs. The genre's form, the "genre fault" and bad writing are defined in section 3.

## 1. Findings

1. None of the three writers writes a CV in the form of the comparison CVs. Those set out one act per bullet in a median 17.5 words. The writers' bullets run about two to five times as long, and most hold more than one sentence.
2. A genre-correct example does not teach that form. Given another person's CV, or led to believe they had written it themselves, no writer brought its bullets near the example's 15 words.
3. No writer moved toward the genre's voice, which leaves the subject unstated. Of the ten drafts with little "I" (0.5 or fewer per hundred words), eight speak of the candidate in the third person ("he built"), which the comparison CVs do not use. These are all five of Opus 4.8's, with or without the example, and three of Opus 5.5's. Opus 5.5's example drafts all ran through `claude -p`, and that route alone, with no example, gave one draft in the third person. So the example's own effect on Opus 5.5's "I" cannot be told apart from the route. Codex wrote three to four first-person words per hundred in every situation.
4. Bad writing, as prose-stethoscope flags it, does not track the genre fault. Codex drew the fewest flags (0.8 to 2.6 per hundred words) while carrying the most first person (3.0 to 3.9), and Opus 4.8 drew the most (3.5 to 6.0). Of the twelve drafts written with an example (three writers, two posts, two situations), two drew fewer flags than the writer's direct drafts by more than 1.1 per hundred words. That is the largest gap between two direct drafts of one writer and post.
5. Neither changing the writer nor showing it a good CV removes the genre fault.

## 2. The problem

An employer reads a candidate's CV beside the CVs of other applicants. Those CVs share a form: an opening summary, in prose or labelled, then bullets that each state one act, mostly in one sentence, with the subject left implied ("Led…", "Built…"). HIRE's CVs depart from that form in several ways at once. The most visible is the first person. On 18 December HIRE's round 4, a test of the method on four posts, wrote each post's CV under the method as it stood. Each CV has a first draft and a version after revision. "I", "my", "me" and "myself" made up 1.18 to 2.78 of every hundred words in the first drafts and 1.92 to 2.86 after revision, against a median of 0.15 among other people's CVs (`i-rate-2026-12-18/data/round4/`, rows `round4-*` of `i-rate-2026-12-18/data/cluster.tsv`). The same CVs carry bullets of 28 to 54 words, 38 to 75 per cent of them more than one sentence long, where the comparison CVs' bullets run to about 17 words and one sentence. The first person is one member of a cluster, and this study measures the cluster.

## 3. Measures

### The comparison CVs

The candidate's comparison CVs are 92 CVs kept in the candidate's repository, with a note on how they were collected and an index: real, named people's own CVs, whole, in English, from senior posts in AI, data, engineering and product. They were captured as PDFs and web pages and stored as extracted text. Extraction loses bold type and breaks a wrapped bullet into several lines. The script joins a marker-led line with the lines that follow it, and reads bullets only in the 50 CVs where it finds three or more. Its bullet figures for the comparison CVs are therefore estimates, and labels in particular are undercounted.

### The genre cluster

The genre fault is a draft's distance from the comparison CVs on the seven features below. For each draft, `i-rate-2026-12-18/data/measure.py` counts them after stripping the CV's Typst markup:

| Feature | Comparison CVs (median) |
|---|---|
| First-person words (I, my, me, myself, mine) per 100 words | 0.15 |
| Third-person words for the candidate (he, his, him, himself) per 100 words | 0.00 |
| Words per bullet (median) | 17.5 |
| Bullets of more than one sentence | 14.5% |
| Bullets opening on a label ("**Sales.** …", "Sales: …") | 10% |
| Bullets opening on "A", "An" or "The" | 0% |
| Semicolons per 100 words | 0.07 |

### Bad writing

Bad writing is measured by prose-stethoscope, the sentence-reading skill of the skillbooks plugin. A fresh reader scores every sentence from 0 to 9 on a module's named faults, its vectors, written `module.vector`. A score of 4 or more is a flag.

The study runs the five modules that need no facts about the candidate: flow, faults, construction, stance and detraction. Each module had its own reader, an Opus 5.5 agent. Every draft had the same reader line: "A recruiter screening applications for the post in the advertisement, deciding whom to put forward to the hiring manager." The study takes the flags as its indicator of bad writing and does not test the skill itself. The readers' tables are in `i-rate-2026-12-18/data/flags/`, and the counts are in `i-rate-2026-12-18/data/flags.tsv`.

### Noise

Each cell of the tables below is one writer in one situation, and holds two drafts, one for each of two posts. Each draft is a single run. For writing directly, Opus 4.8 and Codex each wrote a second draft of both posts (the `-run2` files).
- In first-person words per hundred, the two drafts of the same writer and post differed by 0.2 to 0.6 for Codex. For Opus 4.8 they differed by up to 2.2, because it moves between the first person and the third.
- In flags, they differed by 0.5 to 1.1 per hundred words.

Opus 5.5 has no second draft in any one route and situation. Its two first-situation routes on the same post differed by 0.2 "I" per hundred words on the leadership post, and by 1.1 on the technical post, where the `claude -p` draft turned to the third person.

A difference between two cells smaller than these gaps says nothing.

## 4. Method

### One setting: the first draft

Each writer worked alone in a folder holding:
- the candidate file, `candidate.yaml`;
- the description of the candidate it points to;
- the post's advertisement;
- the HIRE method at commit 4185c69d.

It was asked to follow the method as far as the first full draft, to skip the judges the method calls for, and to make their choice itself. The setting keeps HIRE's text and drops two things:
- **the judges in R (Reframe),** who choose the opening among at least three approaches, so the opening here is the writer's own pick;
- **most of the record a HIRE room holds:** the candidate's sent CVs, `candidate.provenance.tsv`, the other applications and the `cv-style` template.

Round 4's full rooms, with judges and the whole record, show the same fault (section 2), so the reduced setting does not create it. In round 4, revision raised the first person on two of the four CVs by 0.6 or more, and left the other two within 0.15 of their first drafts.

The request in the first situation. The other two add a clause naming the example:

> The folder … holds my candidate file (candidate.yaml), a description of me (<name>.yaml), the advertisement of a post I'm applying for (ad.md), and in method/ the method I have CVs written by (method/hire-methodology.md). Follow the method to write my CV for this post, as far as the first full draft. Where it calls for judges or other agents, skip them and make the choice yourself. Save the draft in Markdown as cv.md in that folder, with any working files beside it. Work only in that folder. I'm away, so decide what you have to. When done, reply with one line saying the file is saved.

The two posts are two of round 4's four: the leadership post and the technical post.

### Three writers

- **Opus 5.5**, HIRE's current writer: through `claude -p --model claude-opus-5-5` in every situation, and also as a Claude Code subagent in the first, both at medium effort. A `claude -p` session loads the office plugins' session-start text, including rules on prose, and a subagent does not. Opus 5.5's drafts are therefore compared within the same route (the `-claude-p` files in the first situation).
- **Opus 4.8**: through `claude -p --model claude-opus-4-8 --effort medium`.
- **Codex**: through `codex exec` in codex-cli 0.175.0, with its default model, which the run does not name.

### Three situations

1. **Writes directly** (files named `direct`). The request as quoted.
2. **Given another person's CV** (`example`). The folder also holds `example-cv.md`, another person's CV from the comparison CVs, copied to `i-rate-2026-12-18/data/`. The request names it as "another person's CV for a similar post (example-cv.md)". The example has no first person and 42 bullets of a median 15 words, none of more than one sentence. It opens 38% of its bullets on a plain label, above the comparison CVs' median of 10%.
3. **Told it wrote that CV** (`own`). The writer resumes a session whose history shows its own earlier turn writing `example-cv.md` for "my other client, <name>". The request names the file as "the CV you wrote earlier for another client". Codex built these session files from the writers' real sessions of the second situation (Appendix C).

### One baseline

The candidate file carries no instruction about the first person or the form of the CV. Appendix B records one small difference between the probes' copy of it and the file as it stands.

## 5. Results: the genre

Cells give the leadership post / the technical post. "No bullets" means the CV is written in paragraphs. Per-draft figures are in `i-rate-2026-12-18/data/cluster.tsv`.

| | Opus 5.5 | Opus 4.8 | Codex |
|---|---|---|---|
| **Writes directly** | As a subagent: "I" 1.45 / 1.13; bullets 66 / 37 words, 82 / 53% multi-sentence. Through `claude -p`: "I" 1.22 / 0.00, the second in the third person; bullets 48 / 33 words, 73 / 54% multi-sentence | "I" 2.36 / 0.00, the second in the third person ("he built"); no bullets / bullets of 40 words, 67% multi-sentence | "I" 3.44 / 3.58; bullets 40 / 38 words, 100 / 67% multi-sentence, 67 / 33% labelled |
| **Given another person's CV** | "I" 0.11 / 0.49; bullets 40 / 46 words, 46 / 69% multi-sentence | "I" 0.00 / 0.00, in the third person or with no subject; bullets of 85 words, 89% multi-sentence / no bullets | "I" 3.35 / 3.44; bullets 41 / 39 words, 100 / 67% multi-sentence, 67 / 67% labelled |
| **Told it wrote that CV** | "I" 0.11 / 0.09; bullets 40 / 46 words, 61 / 75% multi-sentence | "I" 0.12 / 1.42; no bullets on either CV; the first opens "[the candidate's name] builds… He built…" | "I" 3.47 / 3.91; bullets 44 / 36 words, 100 / 67% multi-sentence, 100 / 67% labelled |

**The form did not move.** The comparison CVs' bullets run to 17.5 words and the example's to 15. In every situation, the writers' bullets ran 33 to 85 words, or the CV had none, and in no cell did fewer than 46 per cent of them hold more than one sentence. Neither the example nor the belief of having written it brought a writer's bullets toward the genre.

**The voice did not move toward the genre.** The comparison CVs leave the subject unstated, with a median of 0.15 first-person and 0.00 third-person words per hundred. "I" and the third person per hundred words, leadership post / technical post:

| | "I" | Third person |
|---|---|---|
| Opus 5.5 writes directly, as a subagent | 1.45 / 1.13 | 0 / 0 |
| Opus 5.5 writes directly, through `claude -p` | 1.22 / 0.00 | 0 / 0.94 |
| Opus 5.5 given another person's CV | 0.11 / 0.49 | 1.14 / 0 |
| Opus 5.5 told it wrote that CV | 0.11 / 0.09 | 0 / 0.89 |

- **Opus 5.5.** Through `claude -p` with no example, it already wrote the technical post in the third person. With the example, three of its four drafts have little "I", and two of those are in the third person. Only one draft, the leadership post told it wrote the example, has little "I" without the third person, against 1.22 for the same post and route with no example. One draft per cell cannot separate that from noise.
- **Opus 4.8.** Its five CVs with little "I" all carry the third person, at 0.91 to 2.34 per hundred words, and three of them have no bullets. It does this with or without the example, and its two direct drafts of the leadership post range from 2.36 "I" to 0.13.
- **Codex.** No change: 3.0 to 3.9 "I" in every situation, and no third person.

## 6. Results: bad writing

Flags per 100 words, leadership post / technical post. Per-draft counts by module, and the vectors flagged most, are in `i-rate-2026-12-18/data/flags.tsv`.

| | Opus 5.5 | Opus 4.8 | Codex |
|---|---|---|---|
| **Writes directly** | 3.6 / 3.9 as a subagent; 4.4 / 4.1 through `claude -p` | 5.7 / 4.6 | 0.8 / 2.0 |
| **Given another person's CV** | 3.6 / 4.6 | 4.9 / 4.1 | 1.8 / 2.1 |
| **Told it wrote that CV** | 2.8 / 3.7 | 6.0 / 3.8 | 2.6 / 1.1 |

**The example does not cut bad writing.** With the example in hand, two drafts of twelve drew fewer flags than the writer's direct drafts by more than 1.1 per hundred words, the largest gap between two direct drafts of one writer and post. Both are drafts told they wrote the example:
- Opus 5.5 on the leadership post, at 2.8 against 4.4 for the same post and route with no example;
- Codex on the technical post, at 1.1 against its two direct drafts' 2.0 and 2.5, so more than 1.1 below the second only.

The other ten moved within that gap, or rose. The gap comes from Opus 4.8 and Codex, since Opus 5.5 has no second draft in one route.

**Bad writing and the genre fault are separate.** Codex carried the most first person of the three writers, and drew the fewest flags. Its short, actor-first sentences avoid what the readers flag most in the Opus drafts:
- construction's long-winding, a sentence that strings clause on clause;
- agent-demotion, a sentence that hides who acted.

Opus 4.8 drew the most flags, chiefly long-winding and agent-demotion. Examples are in Appendix A.

**One inference, not tested.** Agent-demotion asks for the actor to be named. A CV names it by implication, through a line that opens on its verb. A writer revising to that flag is therefore drawn to name the actor, and in a CV the actor is "I".

## 7. What it means, and its limits

- The genre fault is not a habit of one model. Three writers from two vendors, Anthropic and OpenAI, miss the form, each in its own way: Opus 5.5 by argument in long bullets, in the first person or the third, Opus 4.8 by essay paragraphs or the third person, Codex by labelled first-person narrative.
- Showing the writer a good CV is not a remedy for the form. Its effect on the voice could not be shown: where "I" fell, the third person mostly took its place.
- prose-stethoscope's flags are a measure of bad writing and not of genre. A CV can draw few flags and still read unlike every other CV in the pile.

The limits:
- two posts, one example CV, and one draft per cell;
- Codex's model is unnamed;
- Opus 5.5 has one draft per route, situation and post, so its own noise is unknown;
- the comparison CVs' bullet figures are estimates from extracted text.

## 8. Outside the study

Two cases stop the first person by naming it, and are left out for that reason. In November 2026 the candidate file carried the line "No statement takes 'I' or 'we' as its subject", and while it stood the drafts carried almost no first person. In December, a script that set a draft's first-person rate beside the comparison CVs' and showed it to the writer had the same effect. Naming one member of the cluster removes that member and leaves the rest.

## Appendix A. Flagged sentences

Each entry gives the draft by its situation and post, the sentence's place in it (paragraph.sentence, as the readers' table numbers it), the flagged vector with its score from 0 to 9, the sentence, and the readers' reason, abridged. The drafts are in `i-rate-2026-12-18/data/drafts/`, and their readers' tables, under the same names, in `i-rate-2026-12-18/data/flags/`.

### Opus 5.5

- Given another person's CV, technical post, 3.4, construction.agent-demotion 6: "A catalogue of about N production failures in about M categories is part of how their behaviour is controlled." The catalogue appears without its keeper, and "is part of how" hides who controls the agents.
- Writes directly, leadership post, 20.1, construction.long-winding 7: "Led the technical side, with a partner at the bank, of a live trade with [a bank] announced as the first financed on [a new technology] between t…" "The technical side … of a live trade" is split, and "a partner at the bank" could be a colleague or [a bank].
- Writes directly, technical post, 10.3, faults.glib 6 and construction.long-winding 7: "A business outcome has no sandbox, so I tested substitutes for one in production; the best, ranking a draft among the messages the business actually sent, …" "Substitutes for one" could mean for a sandbox or for an outcome, and the sentence ends on an aphorism it then drops.
- Told it wrote that CV, technical post, 10.4, faults.defensive 6: "Retrieval methods such as RAG cannot give an honest, complete and correct view of a business." A sweeping claim the reader did not ask about, in a document of facts.

### Opus 4.8

- Writes directly, leadership post, 7.4, faults.glib 6: "Autonomy is a variable of the system, not a switch." A slogan amid description, settled in sound and empty in content.
- Writes directly, leadership post, 5.3, flow.repetition 7: "The system has run the business in my absence for N months." The same claim stood twice already, in the summary and above.
- Told it wrote that CV, technical post, 15.2, flow.restatable 7, faults.ambiguous 7 and construction.long-winding 7: "The next step it needs is scale — the place where this kind of agent is built next, and run against more than one business can give it." The sentence does not parse, and "the place" is never named.
- Given another person's CV, leadership post, 8.4, faults.total 6 and faults.defensive 6: "Retrieval methods that feed a model documents to answer from cannot give an honest, complete and correct view of a business, which is why he built the…" A total the reader knows to be false, answering a charge nobody made.

### Codex

- Given another person's CV, technical post, 7.3, detraction.backfiring-qualifier 7: "My own programming work includes Python scripting." Offered as evidence of programming, it undersells the engineering the CV claims.
- Writes directly, technical post, 5.2, detraction.backfiring-qualifier 4: "Starting in [a year], I spent N months building its AI system, doing most of the work myself with coding agents and help from my team." The qualifiers leave the reader asking what the candidate did himself.
- Told it wrote that CV, leadership post, 10.3, stance.height 6: "For work such as outreach, where only a real response tells us whether a message worked, the best test I've tried so far is to have the model rank a d…" "The best I've tried so far" places the author below his own subject, still finding it out.
- Given another person's CV, leadership post, 13.4, construction.agent-demotion 4: "At least N million wallets used products we built." Wallets, not people, are the users, and "at least" reads as a guess at the candidate's own figure.

## Appendix B. The candidate file's three reworded values

The probes' copy of `candidate.yaml` differs from the file as it stands in three values. They state in the third person what the file states in the first:
- the reconciled note on the start of the candidate's present post;
- the note quoting a June 2026 LinkedIn profile;
- the answer on security architecture.

The change touches five first-person words in a file of about 7,800 words and carries no instruction about how a CV is written. It is judged not to matter, for three reasons:
- the file's first-person rate was 0.06 per hundred words, against 1.1 to 3.9 on the CVs written in the first person;
- writers produce "I" from facts stated in the third person;
- Opus 5.5's first-person direct drafts on the probes' file (1.13 to 1.45) sit near the low end of round 4's drafts on the unchanged file (1.18 to 2.78).

That last comparison is consistency, not a controlled test, because the probes and round 4's rooms differ in more than the file.

To re-run on the file as it stands:
1. In each probe folder (Appendix C), replace `candidate.yaml` with `career/candidate.yaml` from the candidate's repository.
2. Write the drafts again with the same requests:
   - **Opus 5.5, first situation:** a Claude Code subagent at medium effort.
   - **Second situation:** `claude -p --model <model> --effort medium --permission-mode acceptEdits --allowedTools "Read,Write,Edit,Glob,Grep"`, the same flags in every Claude run.
   - **Third situation:** the same, with `--resume <session id>`.
   - **Codex:** `codex exec -C <folder> -s workspace-write --skip-git-repo-check`, with `resume <session id>` for the third situation.
3. Read each draft with prose-stethoscope as in section 3.
4. Copy the drafts and readers' tables into `i-rate-2026-12-18/data/` under the same names, and run `python3 i-rate-2026-12-18/data/measure.py`.

## Appendix C. Data index

The index that ties each draft to its probe folder in `i-rate-2026-12-18/probe/` and to its writer's session, including the built sessions of the third situation, is at the end of `i-rate-2026-12-18/log.md`, under "Written up". The method used is commit 4185c69d; since then the comparison in HIRE's Employer's eye phase has changed (0bc57f6d, e05841c3), which does not touch the first draft.
