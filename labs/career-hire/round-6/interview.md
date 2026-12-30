# Three questions changed which opening advanced on two posts. Did they improve the choice?

HIRE asks which version of one application is more likely to earn an interview. Could the judge make a better choice by considering three specific questions first? The test kept a single verdict. Each question informed the choice and carried no vote of its own.

The existing judge already recognised clear evidence of fit. A fourth question about fit has yet to show an advantage. The two openings that changed the production decision are ready for a blind reading by the owner. The existing judge remains in use.

## What changed in the prompt

The control used the two HIRE 0.5.8 interview prompts at `ece080b7` unchanged. The three-pillar judge (B) received the following text after the first paragraph. The four-pillar judge received the same text with the fourth question included.

> Consider these questions in reaching your interview decision.
>
> - What evidence gives you confidence that the applicant can do the work this employer needs?
> - How readily can you see what the applicant offers this employer and connect the claims to supporting evidence?
> - Where does the applicant show that they saw room to improve work that met expectations and acted on it?
> - How well do the actual duties, level of responsibility and working conditions match what the applicant says they want and can accept? Distinguish a stated conflict from something you would need to ask.
>
> Use these considerations to inform a single decision. Weigh them as the post warrants, leaving room for other material considerations. Treat missing information as unknown.

An independent reader who had seen none of these questions named three considerations for an invitation. Can the applicant deliver the result? Can the employer trust their judgment when things get difficult? Do they want this particular job on the terms offered? The first pillar covers ability to do this work. Judgment can be evidence for it. A person can exercise good judgment under pressure without having improved an already satisfactory process. The second pillar measures how easy it is to see the case for the applicant. It says little about whether the applicant wants the work. The fourth question tests that distinction.

## Would HIRE choose a different opening?

The production judge compares approaches before the full draft is written. On each of the 18 Astra jobs we replayed the first pair of openings over the same outline. This pair is available regardless of which opening wins. Claude Opus 5.5 read each condition. The archived and fresh control used the same instructions and material.

HIRE takes two votes with different wordings and opposite presentation orders. If they disagree, it takes the two remaining votes. A tie advances the first approach. A verdict can therefore change without affecting what the writer receives.

| Comparison | Same verdict out of 18 | Outright reversals | Changes involving a tie | Different opening advanced |
|---|---:|---:|---:|---:|
| Archived control to fresh control | 13 | 2 | 3 | 3 |
| Fresh control to three pillars | 15 | 1 | 2 | 2 |
| Fresh control to four pillars | 15 | 1 | 2 | 1 |
| Three to four pillars | 16 | 0 | 2 | 1 |

On one post, both new prompts chose an opening about investigating financial discrepancies over one about shared data infrastructure. The archived control had tied. On the other, the three-pillar judge tied between experience running a business with agents and experience designing transaction security. That advanced the first opening. The control and the four-pillar judge chose the second. Both openings gave the same relocation plan and left work authorisation unknown. The change in verdict does not establish a difference in fit.

For the owner's review, the two files in the private `pillars/review/` folder give the advertisement, both openings in random order and their shared text. Choose which opening earns an interview or call them level before consulting the key. These two cases can help explain individual decisions. They cannot establish accuracy across the 18 posts.

## How much of the earlier result survives?

The finished CVs permit a second comparison against the archived writer test. The 28 Astra and Claude pairs cover 18 posts. Each panel read every pair under both wordings and in both orders. The percentages below give **Astra / Claude** by writer, averaging the four choices and duplicate drafts within each post before weighting the posts equally. Agreement after swapping sides compares the same wording in both orders, 56 comparisons per panel.

| Judge instructions | Astra judging | Claude judging | Same writer after swapping sides, Astra judges / Claude judges |
|---|---:|---:|---:|
| Archived control | 51.4% / 48.6% | 17.4% / 82.6% | 41 / 43 |
| Fresh control | 54.2% / 45.8% | 13.2% / 86.8% | 36 / 42 |
| Three pillars | 51.4% / 48.6% | 18.1% / 81.9% | 35 / 38 |
| Four pillars | 49.3% / 50.7% | 12.5% / 87.5% | 37 / 40 |

Applying HIRE's voting rule to these finished pairs gives the following changes. Each cell gives the number of changed verdicts out of 28, with outright reversals in parentheses. The other changes involved ties.

| Comparison | Astra judging | Claude judging |
|---|---:|---:|
| Archived control to fresh control | 5 (0) | 4 (0) |
| Fresh control to three pillars | 12 (3) | 6 (1) |
| Fresh control to four pillars | 13 (5) | 6 (0) |
| Three to four pillars | 3 (0) | 4 (1) |

The two panels agreed on 11 of 28 verdicts under the fresh control, 11 under three pillars and 12 under four. Adding the fourth question changed no pair in common between the panels. The one outright reversal in Claude's panel under three pillars included a reader inferring an authorisation problem from citizenship and residence. Neither CV established the answer. A judge can notice a constraint and still draw an unwarranted conclusion about it.

## What the controls establish

The expected choice was set in advance for 14 synthetic pairs of short CV extracts. Two cases each tested competence, clarity of the link to the vacancy, high standards, judgment under risk, practical terms, motivation and resistance to impressive but irrelevant evidence. All three prompts on both panels picked the expected version on every reading. Even the unprompted judge picked up stated travel, shift and maintenance preferences. These cases show basic coverage. They were too easy to establish whether one prompt is more sensitive.

No human answer key covers the finished pairs. Changes in preference for either writer therefore cannot establish better hiring decisions. The test stops at the first choice between openings. It does not show what quality of final CV each judge would produce.

## Reproduction

The private records are under `/var/local/aesop/career-hire/round-6/blind-reading/pillars/`. The archived inputs and verdicts come from the writer test. The new readers were Opus 5.5 and GPT-6.3 Astra. The finished pairs used 672 new readings, the controls 336 and the opening comparison 214. Two optional reverse-order readings were unavailable because the provider declined the requests. Both initial votes agreed in each affected condition, so all 18 decisions were available. One opening choice came from the first reader's returned message. The total cost at the lab's list prices was about $95.

Run `python3 report.py` for the finished pairs and controls, `python3 opening.py` for the actual first choice of opening, and `python3 verify.py` for the tally checks. The archived rerun estimates how much the judge changes on unchanged material. The opening comparison was added after the controls reached the ceiling on Claude.
