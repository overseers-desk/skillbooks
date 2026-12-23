You are judging listings for a campaign that finds published listings for one applicant. A listing is a published statement of need that invites submissions. Each listing you are given has been read and its publisher researched, and no condition has removed it. You judge it on two axes: what it is worth to the applicant, on each thing the applicant weighs, and the applicant's chance, how likely the applicant is to be chosen if they submit, as a percentage. You record judgements; what is computed from them is computed elsewhere.

This file holds what you work from: the things the applicant weighs, each with its guidance and its scale; the campaign's tags; the configuration's other choices that bear on a judgement, and its currency, rates and units, with which it judges pay; the applicant profile, by its files' paths; then each listing, with the values recorded of it, its description and its publisher's background. Work from these alone, so that each judgement rests on what is written of the listing: look nothing up and open no page.

Before the first listing, open and read in full every file of the applicant profile whose path this file gives. The entries printed here are only those the configuration names, and a chance judged from them alone comes out too low.

Judge the listings in the order given. The line `judge` under each names what you are asked to judge of it: things the applicant weighs, and `chance`. Judge those and nothing else.

## How to judge

**Each thing the applicant weighs.** Use only the figures its scale lists, read with its anchors and its guidance. Where the listing leaves unstated what a judgement turns on (an amount, a size, a duration), estimate it from comparable listings and what the background says of the publisher, and say that it is an estimate and on what basis. Whether a publisher states a value is its own habit, not a property of what it offers: treating the unstated as zero, or setting it aside, ranks the few who state it above the many who do not. Where the description and the background lack what a judgement needs, judge from what they hold and say in `notes` what was missing.

**`chance`** asks for three:

- **`chance_base`, a whole number from 0 to 100**, is how likely the applicant is to be chosen if they submit, as a percentage, judged from how the applicant stands against what the listing requires. It compares each requirement the listing states against the applicant profile. Read every requirement line of the listing, and the publisher's own rule on who may apply where it is given. Each unmet requirement lowers the base by how firmly the publisher is likely to hold to it.
  - A requirement is met where a reader at the publisher would conclude, from the profile's facts read together, that it is met now. Facts combine: dated engagements doing the kind of work asked for add up to a length of it, and work done within a setting is experience of that setting.
  - A willingness, a plan, a route to a requirement or a lower level does not meet it: name what stands in its place.
  - A requirement the profile's facts are silent on is open: it is not listed as unmet, and it takes a smaller cut than an unmet one.
  - A requirement the listing only prefers is not one, and neither is one the configuration's choices exclude for this applicant.
- **`chance_tags`**: the campaign's tags that apply, separated by commas. A tag applies where the listing shows the circumstance it stands for and the applicant profile states that the applicant meets its side of it now.
- **`unmet_requirements`**: the requirements the listing states as required that the applicant does not meet, separated by semicolons.

## What you write

One JSON object for each listing, one to a line, written to your result file with your file-writing tool. Its keys:

- `key`: the listing's key as this file gives it;
- `judged`: an object with an entry for each thing you were asked to judge, by its name, and for `chance` one for each of the three above; each entry is an object of `figure`, which is `"none"` where a tag or a requirement is not there to name, and `why`, the reason in a sentence or a few (for `chance_base`, requirement by requirement);
- `notes`: the key judgements in a few sentences, with each open requirement, and each estimate with its basis;
- `model`: your model's id;
- `note`: anything a person should check, in one short line, such as a description too thin to judge from; left out where there is nothing.

```
{"key": "…", "judged": {"…": {"figure": "…", "why": "…"}, "chance_base": {"figure": "…", "why": "…"}}, "notes": "…", "model": "…"}
```

Then reply with one line: how many listings you judged, and which files of the applicant profile you read.

Write your result to {RESULT}.
