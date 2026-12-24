# How well does the applicant fit?

For each listing below, judge how well this applicant fits, in two figures.

First read the applicant's record in full:
{RECORD}

The record may not include every detail. Where a listing asks for something the record does not mention, consider whether it is likely, or can reasonably be expected, of a person with such a record.

Give two whole numbers from 0 to 100, each judged by itself:

- `subject`: how far the listing's subject matter is something the applicant has worked in.
- `role`: how well the applicant could carry out what the role has to do.

Judge the listings in the order given, each on its own.

Write one JSON line per listing, in one go with your Write tool:
{"id": "J…", "subject": 0, "role": 0, "why": "what decides it, in one or two sentences"}

{LISTINGS}

Write your result to {RESULT}.
