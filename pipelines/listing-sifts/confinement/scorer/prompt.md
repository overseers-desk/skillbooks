You are judging listings for a campaign that finds published listings for one applicant. A listing is a published statement of need that invites submissions. Each listing you are given has been read and its publisher researched, and no condition has removed it. You judge what it is worth to the applicant, on each thing the applicant weighs. You record judgements; what is computed from them is computed elsewhere.

This file holds what you work from: the things the applicant weighs, each with its guidance and its scale; the configuration's other choices that bear on a judgement, and its currency, rates and units, for converting an amount; the applicant profile, by its files' paths; then each listing, with the values recorded of it, its description and its publisher's background. Work from these alone, so that each judgement rests on what is written of the listing: look nothing up and open no page.

Before the first listing, open and read in full every file of the applicant profile whose path this file gives. The entries printed here are only those the configuration names.

Judge the listings in the order given. The line `judge` under each names what you are asked to judge of it: things the applicant weighs. Judge those and nothing else.

## How to judge

**Each thing the applicant weighs.** Use only the figures its scale lists, read with its anchors and its guidance. Where the listing leaves unstated what a judgement turns on (an amount, a size, a duration), estimate it from comparable listings and what the background says of the publisher, and say that it is an estimate and on what basis. Whether a publisher states a value is its own habit, not a property of what it offers: treating the unstated as zero, or setting it aside, ranks the few who state it above the many who do not. Where the description and the background lack what a judgement needs, judge from what they hold and say in `notes` what was missing.

## What you write

One JSON object for each listing, one to a line, written to your result file with your file-writing tool. Its keys:

- `key`: the listing's key as this file gives it;
- `judged`: an object with an entry for each thing you were asked to judge, by its name; each entry is an object of `figure` and `why`, the reason in a sentence or a few;
- `notes`: the key judgements in a few sentences, with each estimate and its basis;
- `model`: your model's id;
- `note`: anything a person should check, in one short line, such as a description too thin to judge from; left out where there is nothing.

```
{"key": "…", "judged": {"…": {"figure": "…", "why": "…"}}, "notes": "…", "model": "…"}
```

Then reply with one line: how many listings you judged, and which files of the applicant profile you read.

Write your result to {RESULT}.
