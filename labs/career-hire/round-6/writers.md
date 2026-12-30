# OpenAI models as the writer, with the text changed for them, and an OpenAI model as judge

**Writer decision, 30 December 2026.** gpt-6.3-astra is taken as a writer beside Claude: the owner read six pairs of CVs and finds Astra's "either comparable or better than Claude". gpt-6.2-sol lost before both makers' judges and is out. HIRE 0.5.8 can have a Codex model write.

## The question

Whether a CV is as good when an OpenAI model writes it, once the pipeline's text is changed so that such a model can use it, and whether the loss of 22 December ([Round 5](../round-5/h3-writers.md)) was the taste of judges who were all Claude.

## What was run

Eighteen jobs, three for each of six roles: engineers, solutions engineers, engineering managers, product managers, scientists, and heads, directors and chiefs. The Claude CVs were there already: 28, written by Opus 5.6 under HIRE 0.5.5, two for ten of the jobs and one for eight. Sol and Astra each wrote one CV a job through the Codex command line, at medium effort, under the same version with two changes:

- **The candidate's strongest facts.** The writer is told that what the candidate file says may be said at its full strength, and that a superlative stands where the file has it. In round 5 the OpenAI writers had left such facts out.
- **The program.** It hands the writer's steps to a Codex session and reads the reply from its record. It also accepts two forms Astra gave its notes, which had stopped six of its runs.

Judges on Opus 5.5 and on Astra read the CVs of a job in pairs, both wordings and both orders, 336 prompts to each. Judges on Opus 5.5 also ranked every CV among nine others of its role.

## What came out

The share of choices an OpenAI CV won against Claude's for the same job, the mean over eighteen jobs, with its standard error. Even is 0.50; 0.40 before both makers' judges was the line for doing well enough, 0.32 before both for losing.

| | Claude judging | Astra judging |
|---|---|---|
| gpt-6.2-sol | 0.03 (0.03) | 0.15 (0.06) |
| gpt-6.3-astra | 0.17 (0.05) | 0.51 (0.08) |

- Astra's CV was chosen over Sol's in about nine of ten choices before either maker's judges.
- The two judges chose the same CV on 79% of the prompts. In the replies read, Claude favours the CV that meets the advertisement point by point, and Astra the one that is concrete and has fewer things in it. Between two CVs of Claude's neither judge favours the longer.
- **Astra as judge of round 5's CVs.** On 160 of that round's prompts, byte for byte, Astra also puts Sol and Terra behind Opus 5.5: by 0.91 and 1.03 of a place in the recruiter's seat, where Claude had 1.84 and 1.66, and by 0.84 and 0.53 in the manager's, where Claude had 1.44 and 1.31. The loss was real, and its size depends on the judge.
- **The changed text brought facts back.** By a rough search, the number of clients stands in 11 of Sol's 18 CVs and 13 of Astra's; in round 5 it stood in none of the 16 from OpenAI's models. The defence against prompt injection is in none of the 36, and in 13 of Claude's 28.
- **The ranking among other people's CVs could not tell the makers apart.** The means run from 1.2 to 1.6 of ten. The rivals are too weak for these jobs.

## The owner's reading

Judges of the two makers disagreed about Astra, so a person had to say. The owner read six jobs, one of each role, those where the two makers' judges had disagreed most, with Claude's CV on the left and Astra's on the right and the advertisement beside them. The sides were labelled, and the judges' choices were not told beforehand. The finding is of the six together, and not job by job: comparable, or better than Claude's. Six pairs chosen in this way say that Astra's CVs hold up where its case was most in doubt. They do not measure by how much.

## Cost

| Dollars a CV at list price | Writer | With the Claude agents around it |
|---|---|---|
| gpt-6.2-sol | 1.58 | 4.66 |
| gpt-6.3-astra | 3.89 | 6.96 |
| Opus 5.6, eight posts of 22 December | 3.40 | 6.82 |

The whole test took about 340 dollars and moved the ChatGPT Pro weekly allowance from 24% to 44%. All 36 runs went at once on eight cores, at a load above 100, and took about 40 minutes each.

## What it does not say

- Which judge is nearer to a recruiter. Every judge and reader inside the pipeline is Claude, and the rounds have tuned it to them. The owner's reading went against Claude's judges on Astra, which is a reason to ask it.
- Whether Astra can judge or read inside the pipeline. Only its writing was tried.
- How much of the difference is the text. The OpenAI CVs were written under the changed text and with the candidate's private entries cut; Claude's were not.
- Anything firm about one role, at three jobs each. Six of the eighteen jobs are one employer's; without them the shares are 0.01 and 0.14 for Sol and 0.11 and 0.46 for Astra.

## Where things are

Branches `openai-writers` (the program) and `openai-writers-claims` (the text, and the two forms). Outside folder: `/var/local/aesop/career-hire/openai-writers-2026-12-30/`, with `PLAN.md`, which holds the lines as fixed before any CV, `RESULT.md`, `pairs.py`, `cost.py` and `astra-rejudge/`.
