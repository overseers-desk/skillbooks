# SIFT for job listings

What holds for every SIFT campaign whose listings are jobs. `../sift-methodology.md` holds what holds for every listing, and the campaign's configuration holds what one applicant chose.

## Terms

- **Post.** The position a listing offers. A page that invites people to register interest with no post behind it, such as a talent community, offers none and is not a listing; Sweep does not enter it, and a row already entered for one is removed with its dossier, since the registry holds one row per listing. Where such a page is worth watching for posts, it is a source.
- **Employer.** The organisation the post is with. Where the employer publishes its own listing, it is the listing's publisher and its name is `source_name`. Where a recruiter or an agency publishes for an employer, the methodology's step on researching the source applies to that publisher, and what the listing says of the employer stays in the dossier's listing description.
- **Sector.** The industry the post belongs to.
- **Applicant.** The person looking for a post.
- **Response.** A candidacy: a CV and the written answers that travel with it.

## What the campaign configuration sets

A job campaign's configuration holds these, under the keys `../campaign-schema.yaml` defines:

- `sources`: the places of each kind of source the campaign searches, and what to search for there;
- `rulings`: what removes a post for this applicant, each with the column that settles it where one does;
- `value` and `chance`: what the campaign weighs and its tags, as every campaign's configuration does;
- `currency`, `rates` and `units`: the currency the pay rulings are in, the rates for converting others into it, and how many of each unit a rate is stated for make the year a pay ruling is for, which may differ by `commitment`;
- `values`: the seniority ladder for the applicant's occupation (`seniority`) and the list of role families (`role_family`);
- `response_method`: the method that prepares the candidacy, where the campaign uses one;
- `shortlist`: its size, and under `group_by` what makes two posts alternatives for one candidacy (an employer's posts for the same kind of work in one place, say);
- `other`: what counts as pay beyond salary.

## Sources

Sweep looks in these kinds of place:

- The employer's own careers page or applicant-tracking board. Sweep prefers it over a copy elsewhere.
- The applicant-tracking boards of every employer of the kinds the applicant would consider, not only those a board search turned up: the employers already in the registry, and those in directories of such employers, such as an accelerator's portfolio or a list of a sector's companies. Most employers publish through one of a few tracking systems, whose public boards list each employer's open posts.
- The job boards investors keep for the companies they fund, which list those companies' open posts together and link each to the employer's own board.
- Hiring threads in the communities of the applicant's occupation, such as a forum's monthly "who is hiring" post, where small employers post before, or instead of, using a board.
- Job boards for one occupation or sector.
- General job boards.
- Job boards for one country or region.
- Alert emails a job board sends for a saved search.
- A listing passed on by a person, entered with `source` set to `referral`.

An agent with a skill installed for a job board uses it to search the board and to read a listing.

A recruiter or an agency engaged to fill a post acts for the employer, so its own post is an original. A board that gathers posts from other sites is a copy.

## One post, and several

An employer's requisition number, or the address of the post on its tracking board, is the publisher's identifier for the listing. One requisition open in several cities is one listing whose `location` names them all. Posts the employer gives separate identifiers are separate listings, though their text be the same; whether they are alternatives for one candidacy is the configuration's `group_by` to say. An employer that limits how many of its posts one applicant may apply for within a period is noted in `contact_notes` of its rows, and whoever submits keeps within the limit, taking the employer's shortlisted posts in the shortlist's order.

## Core columns in a job campaign

`on_behalf_of` is the employer: the same name as `source_name` where the employer publishes its own post, and the employer's where a recruiter or an agency does. `submission_route` is `platform` (the job board's own form), `employer-site` (the employer's or recruiter's site or tracking system) or `contact` (an email or message to a named person). `status` runs `responded`, `screening`, `advanced`, `final`, `accepted`, `closed`, `withdrawn`.

## Columns

A job campaign's registry carries these after the core columns, in this order.

| Field | Type | Written by | Purpose |
|---|---|---|---|
| work_mode | enum: remote/hybrid/onsite/unknown | Sweep | Where the work is done |
| seniority | enum | Sweep | Level of the post, on the configuration's ladder |
| comp_estimate | string | Sweep; Investigate and Fit revise | Pay as the listing states it: its currency's code where it is not the campaign's, the figure, and, where it is stated for less than a year, a slash and the unit, by the names the configuration's `units` gives (`AUD 250k`, `275-425/h`, `SGD 12k-24k/mo`). `45k-52k` is a stated range, `50k` a stated figure, `>60k` a stated floor, `<60k` a stated top ("up to"), and `~50k` an estimate, made where the listing states no pay. A currency symbol is read as the campaign's currency; any other currency is given by its code |
| role_family | enum | Sweep | The kind of work, from the configuration's list |
| commitment | enum: full-time/part-time/fractional/unknown | Sweep; Investigate corrects | How much of the applicant's time the post takes, as the listing states it |
| approach_channel | enum: cold-apply/warm-intro/recruiter/network | Investigate | How the employer is to be reached: a direct application, an introduction by someone the applicant knows, through a recruiter, or by building a relationship first |
| contact_notes | text | Investigate; the applicant's additions | Contacts the applicant has named, referral paths, recruiters' names, an employer's limit on applications |

## The response

Investigate records, from the post itself, how the employer is to be reached (`approach_channel`) and where a candidacy is submitted.

Where the configuration names a method that prepares the candidacy, SIFT's part for a shortlisted post ends with the shortlist. SIFT does not choose what the candidacy opens on and argues, or what it emphasises. `../sift-campaign-directory.md` says how the campaign directory sits beside that method's files. When the candidacy is sent, whoever sends it records the sending in the listing's registry row (`attempted_at`, `attempt`, `status`).

Where the configuration names none, the methodology's general rule applies: Target notes in `notes_target` what the applicant's CV should emphasise for this listing.
