# The form of a job campaign

What every campaign whose listings are jobs (`kind: jobs`) adds to the general forms of `registry.md` and `campaign-schema.json5`. How job listings are published and read is in `knowledge/jobs.md`.

## The core columns in a job campaign

- `on_behalf_of` is the employer: the same name as `source_name` where the employer publishes its own post, and the employer's where a recruiter or an agency publishes it. Where the recruiter leaves the employer unnamed, it is the recruiter.
- `route` is the address of the employer's or the recruiter's form where the post gives one, and the post's own page on the job board where it is answered there. Where the post asks for an email or a message to a person, it is that address or number. An address the post gives for something else, such as accommodation requests, is no route.
- `status` runs `responded`, `screening`, `advanced`, `final`, `accepted`, `declined` (the employer turned the submission down), `closed`, `withdrawn`.

## The columns

A job campaign's registry carries these after the core columns, in this order.

| Field | Type | Written by | Purpose |
|---|---|---|---|
| work_mode | enum: remote/hybrid/onsite/unknown | Sweep | Where the work is done, as the post states it |
| seniority | enum | Sweep | Level of the post, on the ladder the configuration's `values.seniority` gives |
| comp_estimate | string | Sweep; Investigate revises | Pay, in the notation below |
| role_family | enum | Sweep | The kind of work, from the configuration's `values.role_family` |
| commitment | enum: full-time/part-time/fractional/unknown | Sweep; Investigate corrects | How much of the applicant's time the post takes, as the post states it |
| approach_channel | enum: cold-apply/warm-intro/recruiter/network | Sweep | How the employer is to be reached: a direct application, an introduction by someone the applicant knows, through a recruiter, or by building a relationship first. `recruiter` is recorded only where the post itself names a recruiter, and `cold-apply` otherwise, unless the applicant has added another |
| contact_notes | text | Investigate; the applicant's additions | Contacts the applicant has named, referral paths, recruiters' names |

## The pay notation

`comp_estimate` holds pay as the post states it: its currency's code where it is not the campaign's, the figure, and, where it is stated for less than a year, a slash and the unit, by the names the configuration's `units` gives (`AUD 250k`, `275-425/h`, `SGD 12k-24k/mo`). `45k-52k` is a stated range, `50k` a stated figure, `>60k` a stated floor, `<60k` a stated top ("up to"), and `~50k` an estimate, made where the post states no pay. A currency symbol is read as the campaign's currency; any other currency is given by its code. What counts as pay beyond the salary is the configuration's `other` to say.

## The limits file

A job campaign keeps employers' limits on applications in `employer-limits.tsv`, in the form `registry.md` gives a limits file.
