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
- `dimensions`: what the campaign weighs, as every campaign's configuration does;
- `currency` and `rates`: the currency pay is recorded in, and the rates for converting others into it;
- `values`: the seniority ladder for the applicant's occupation (`seniority`) and the list of role families (`role_family`);
- `response_method`: the method that prepares the candidacy, where the campaign uses one;
- `shortlist`: its size, and under `group_by` what makes two posts alternatives for one candidacy (an employer's posts for the same kind of work in one place, say);
- `other`: what counts as pay beyond salary, and the hours and weeks by which a rate by the hour or the day is made an annual figure.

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

## Columns

A job campaign's registry carries these after the core columns, in this order. The campaign's own columns follow them.

| Field | Type | Written by | Purpose |
|---|---|---|---|
| work_mode | enum: remote/hybrid/onsite/unknown | Sweep | Where the work is done |
| seniority | enum | Sweep | Level of the post, on the configuration's ladder |
| comp_estimate | string | Sweep; Investigate and Fit revise | Annual pay as the listing states it, in the campaign's currency. `45k-52k` is a stated range, `50k` a stated figure, `>60k` a stated floor, and `~50k` an estimate, made where the listing states no pay, or worked out from a rate by the hour or the day as the configuration says |
| role_family | enum | Sweep | The kind of work, from the configuration's list |
| one column for each of the campaign's dimensions, in the configuration's order | number | Fit | The dimension's score, under the dimension's name |
| pct_amplifier | text | Fit | The amplifier tags that apply, comma-separated |
| approach_channel | enum: cold-apply/warm-intro/recruiter/network | Investigate | How the employer is to be reached: a direct application, an introduction by someone the applicant knows, through a recruiter, or by building a relationship first |
| contact_notes | text | Investigate; the applicant's additions | Contacts the applicant has named, referral paths, recruiters' names, an employer's limit on applications |

## The response

Investigate records, from the post itself, how the employer is to be reached (`approach_channel`) and where a candidacy is submitted.

Where the configuration names a method that prepares the candidacy, SIFT's part for a shortlisted post ends with the shortlist. SIFT does not choose what the candidacy opens on and argues, or what it emphasises. `../sift-campaign-directory.md` says how the campaign directory sits beside that method's files. When the candidacy is sent, whoever sends it records the sending in the listing's registry row (`attempted_at`, `attempt`, `status`).

Where the configuration names none, the methodology's general rule applies: Target notes in `notes_target` what the applicant's CV should emphasise for this listing.
