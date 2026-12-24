# How well does the applicant fit?

For each listing below, judge how well this applicant fits what it asks for.

First read the applicant's record in full:
{RECORD}

The record may not include every detail. Where a listing asks for something the record does not mention, consider whether it is likely, or can reasonably be expected, of a person with such a record.

Read what a listing asks for as a description of the work its publisher needs done, and judge how well the applicant would do that work.

Give `fit`, a whole number from 0 to 100, where 0 means the applicant could not do the work and 100 that the applicant would do it fully. Judge the listings in the order given, each on its own.

Write one JSON line per listing, in one go with your Write tool:
{"id": "J…", "fit": 0, "why": "what decides it, in one or two sentences"}

{LISTINGS}

Write your result to {RESULT}.
