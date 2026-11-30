# SIFT — Listing Evaluation and Response Methodology

## What SIFT is

SIFT is a four-phase methodology for evaluating published listings and choosing which to respond to. The name is an acronym:

- **S** — Sweep. Discover listings from all available sources, and record each with what its source shows.
- **I** — Investigate. Read each listing at its publisher's, for as long as it is still unsettled whether the listing can be answered, and research those that can.
- **F** — Fit. Score each listing still standing on two axes: value-to-us and likelihood-of-success.
- **T** — Target. Select the listings to answer from the scores, and carry each to its response.

A "listing" in SIFT is a published statement of need: someone has declared that they want something and invited responses. A job posting is a listing. A grant call is a listing. A conference CFP, a government tender, a programme admission, a partnership call, and an open-source bounty are all listings. The common structure is that the publisher has a need, has described it, and is waiting for candidates to present themselves.

The methodology applies to any domain where the universe of published listings exceeds the applicant's capacity to pursue all of them, and where each listing has both variable desirability and variable probability of success.

This document holds what is true of every listing. What is true of every listing of one kind (the columns a job posting or a grant call needs, where such listings are found, how the response is prepared) is in that kind's domain document under `domains/`. What one applicant chose (the rulings, what the campaign weighs, the sources, the tags) is in the campaign configuration, in the campaign directory in the applicant's own files. A kind of listing with no domain document defines its columns in the campaign configuration too.

## The problem SIFT solves

An applicant facing thousands of open listings cannot read all of them closely, and cannot rank what has not been read. Without structure, three failure modes emerge.

The first is premature filtering. The applicant skims titles, discards anything that does not immediately appeal, and pursues a handful of familiar-looking listings. This is comfortable but leaves high-value opportunities undiscovered, and a listing that was never recorded cannot be reconsidered when the applicant's standards change.

The second is orphaned judgment. The applicant scores a listing based on the posting text alone, then the posting goes dead. The score cannot be audited because the evidence is gone. Three months later, a similar listing appears at the same organisation, and the applicant cannot remember why the first one scored well or poorly.

The third is uniform effort. Every listing is fetched, researched and scored alike, although for most of them one stated fact, an amount, a place, a rule on who may apply, already shows that the applicant will not answer. The work spent on those is taken from the listings that could be answered.

SIFT addresses the first by recording every listing found, whatever it shows. It addresses the second by making every score traceable to a dossier. It addresses the third by its rule of work: a listing is worked on only for as long as something about it is unsettled, and what settles it is written down, so that nothing is settled twice.

The two-axis scoring framework addresses a subtler problem: the conflation of desire with feasibility. A five-star listing where the applicant's likelihood of success is 10% is a different proposition from a three-star listing where the likelihood is 85%. A single-axis ranking conflates these; two axes keep apart wanting something and being able to get it.

## The four phases

| Phase | Purpose |
|---|---|
| **Sweep** | Discover listings and record what their sources show. Leave none out. |
| **Investigate** | Settle the rulings on each listing at its publisher's; research the listings still standing into a dossier. |
| **Fit** | Score each listing still standing against the applicant profile on two axes. |
| **Target** | Select the shortlist from the scores, and carry each selected listing to its response. |

## Rulings and the rule of work

A campaign's configuration makes two kinds of choice about listings. A **dimension** is something the applicant weighs: every listing has a score on it, and the scores rank the listings (the two axes, below). A **ruling** is a condition under which the applicant will not answer a listing at all, such as a figure below what the applicant would accept, or a rule on who may apply that the applicant does not meet. A ruling removes a listing whatever its scores.

The configuration says of each ruling what settles it. Some are settled by a value the registry records in a column of its own, compared with a figure or a list the ruling gives; a program settles those, with no reading. The others are settled by reading the listing, and whoever reads it settles them.

The rule of work follows from this. Every phase records each value it meets, in the registry, whether or not anything turns on it yet. A listing is worked on while a ruling on it is unsettled; once every ruling has passed, it is researched and scored. The first ruling that fails ends the work on the listing: the registry's `ruled_out_by` names that ruling, the values already found stay in their columns, and nothing further is sought, so the columns no ruling needed may stay empty. Rulings are taken in the order of the work each costs: first those a recorded value settles, then those the listing's own text settles, and research on the publisher only for a listing that stands after both.

What settles a ruling is what the listing's publisher states. Many sources republish listings that others published, and the copy's values (an amount in another currency, a date, a place, a mark that the listing has closed) are the copier's and may be wrong. A source is an original where whoever has the need, or someone acting for them, put the listing there; the configuration marks the sources that copy. Nothing a copy shows settles anything while an original can be found: neither the program nor Sweep's reading of `alive` acts on a copy's values, and Investigate takes the row to its original whatever the copy shows.

A ruling on a score, such as a floor on the likelihood, needs no mark in the registry: the score is the record, and the selection (below) applies the ruling to it.

Rulings change. When one does, the program is run again: a row whose recorded value now passes, or whose ruling the configuration no longer holds, loses its `ruled_out_by` and is taken up where its work stopped, and a row whose value now fails gains one, scored or not. A ruling that reading settles, when it is changed or added, is settled again from the listing descriptions the dossiers hold, for every row it could bear on, scored rows included. Nothing is swept again, since every listing found was recorded, and nothing is read again that no changed ruling bears on.

## Two-axis scoring framework

### Value-to-us (stars, 1.0–5.0)

The star rating is a composite score computed from the campaign's dimensions. A campaign uses 3–6 dimensions, each with a numerical scale and anchor descriptions. The formula is:

```
stars = clamp(sum-of-dimensions, 1.0, 5.0)
```

The dimensions are defined in the campaign configuration: what the applicant cares about, each with its scale and anchors. A domain document may offer examples. SIFT prescribes the framework: a composite score from defined dimensions, clamped to 1.0–5.0.

Example dimension families (not prescriptive — campaigns choose what applies):

- **Strategic value**: does the listing provide access, knowledge, network position, or influence that is scarce and transferable?
- **Economic value**: what is the financial return (compensation, funding amount, prize, contract value)?
- **Stepping-stone value**: does responding successfully open a category of future opportunities currently inaccessible?
- **Effort compatibility**: is the work within the applicant's available capacity?

A grant-seeking campaign might use research alignment, funding amount, institutional prestige and reporting burden. The methodology does not constrain which dimensions a campaign uses, only that they exist, are documented with anchors, and sum to a clamped star rating.

### Likelihood-of-success (percentage, 0–100)

The percentage estimates how likely the applicant is to be selected if they respond. It is computed in three steps:

1. **Base estimate** (`pct_base`, 0–100). Compare the listing's stated requirements against the applicant profile. Each hard gate (step 3) lowers the base, by how firmly the employer is likely to hold to it.

2. **Amplifiers**. The campaign defines tags for circumstances that raise the applicant's odds beyond what matching the stated requirements shows. A tag applies where the listing shows the circumstance and the applicant profile states that the applicant meets its side of it now, as for a requirement (step 3). Each tag that applies multiplies `pct_base` by the campaign's factor, and the tags compound: at a factor of 1.15, one tag turns 40 into 46 and two turn it into 53. The factor is a judgement of how much one such circumstance is worth, and the configuration states it; 1.15 is where a campaign with no outcomes to judge from starts. The result stops at 95, because the product can pass 100 and no response is certain to be chosen.

3. **Hard gates**. Requirements the listing states as required that the applicant does not meet (credentials, certifications, years of specific experience, and rules on who may apply, such as where an applicant lives or may work). A requirement is met where the facts in the applicant profile, read together, show that it is met now. Facts may be combined: dated roles doing the kind of work asked for add up to years of it, and a role at an employer in a regulated sector is work in a regulated setting. What the facts do not show stays unmet; a willingness, a plan, a route to meeting it, a lower level of it or a related experience does not show it, and Fit says what stands in its place. A requirement the listing only prefers is not a gate, and neither is one the configuration rules out as a gate for this applicant. Gates enter the score through `pct_base` and are listed so the applicant can see them before investing effort. A gate does not by itself remove a listing: it removes one only where a ruling of the configuration says so, and such a ruling is settled before Fit, like any other.

The amplifier tags are the campaign's own. A grant campaign might define `interdisciplinary`, `industry-partnership`, `emerging-market`. The methodology defines the amplifier mechanics; the campaign defines the tags.

### The two axes together

Stars answer: "Is this worth pursuing if we could get it?" Percentage answers: "Can we realistically get it?" They are kept apart in the registry so that the applicant can see which of the two a listing owes its place to, and so that a ruling can bear on one alone.

## Selection

Which listings the applicant answers is computed from the registry; no phase marks it on a row. The shortlist is the listings that are not known to be dead, are scored, and are removed by no ruling, ranked by stars and then by percentage, down to the number the configuration gives.

Several listings may be alternatives for one response: one publisher's call for the same work in several teams, say. The configuration names the columns whose values, where listings share them all, make the listings alternatives (`group_by`), and the shortlist takes the highest-ranked of each such group. A listing with no value in one of those columns stands by itself, and so does every listing in a campaign that names none. A group one of whose listings has been answered is answered.

Because the shortlist is computed when someone looks, it follows every change: a new score, a listing that closed, a ruling the applicant moved. The applicant changes what is selected by changing the configuration, not by marking rows.

## Listings and their identity

A listing is one published need, wherever it is seen. It is known by its publisher and the publisher's own identifier for it (a reference number, the address of its page at the publisher's) where any copy shows one, and otherwise by its publisher, title and place, compared as a reader would compare them and not letter by letter. The same listing at another address is not another listing, and one call published for several places under one identifier is one listing with several places. A listing the registry already holds gets no new row; its row gains the source that found it again, and any value that source newly shows. Where two rows are later found to hold one listing, the row entered first is kept, with the other's sources and any value it lacked, and the other row is taken out of the registry; no ruling is settled on a row that is to go.

## Campaign directory

SIFT works from a campaign directory in the applicant's own files: the configuration, the registry and the dossiers. `sift-campaign-directory.md` gives its layout and what the configuration holds. Every phase starts by reading the configuration.

Where there is no campaign directory yet, the first act is to set one up, and the applicant is asked for the choices the configuration holds. A choice that could not be put to the applicant, because the applicant is away or because it only came up in a later phase, is made by the phase that needs it and written into the configuration, marked as not yet confirmed by the applicant.

## Registry concept

The registry is a TSV file that accumulates data left-to-right as listings move through the pipeline. One row per listing. Columns are grouped by phase: Sweep's columns are filled first, then Fit's, then the columns that follow a response. How far a row has come is read from what it holds, and no column states it: a row with `ruled_out_by` filled was removed by that ruling and its work has stopped; a row with no dossier has not been read; a row with a dossier that holds source background and with no scores is waiting to be scored; a row with scores has been through Fit.

The registry has core columns (present in every campaign), then the columns of the campaign's kind of listing, then the campaign's own. The core schema is defined in `sift-registry-format.md`, a kind's columns in its domain document, and the campaign's own in the campaign configuration.

## Applicant profile

Each campaign has an applicant profile: a description of the entity responding to listings. For a job-seeking campaign, this is the record of a person's career and what they are looking for. For a grant campaign, it is an organisation capability statement. For a CFP campaign, it is a researcher or speaker profile.

The applicant profile is what Fit scores against. SIFT does not prescribe its format, only that it exists and that Fit reads it. The campaign configuration gives its path, or the paths of the files that make it up. SIFT reads from it what the applicant has done and what the applicant is looking for, and takes neither a preference nor a past fact for a present one, and writes nothing to it. The profile may be a file the applicant keeps for other uses too and may hold more; SIFT leaves the rest alone.

## Dossier concept

Each listing that Investigate opens gets a dossier file: a markdown document that captures the full listing description and, for a listing no ruling removed, background on the publishing organisation and (once Fit runs) the scoring rationale. A listing a ruling removed after it was opened keeps the description alone, which is the evidence for the ruling; one removed on a recorded value, unopened, has no dossier. The dossier is the permanent evidence base. When a listing goes dead — the URL returns 404, the posting is taken down — the dossier preserves everything that was known at the time of investigation.

Dossiers are stored in the campaign directory at `dossiers/{id}.md`, where `{id}` matches the registry's `id` column.

### Dossier format

```markdown
---
id: {id}
source_name: {who published the listing}
source_account: {the publisher's page or profile on the hosting platform, if any}
title: {listing title}
url: {primary URL}
fetched: {ISO date}
fetch_method: plain | browser | failed
scored_by: {model that scored, if applicable}
---

## Listing description

(Full posting converted from HTML to markdown.
 If fetch failed entirely, state "Fetch failed: [reason]"
 and reproduce whatever is known from sweep notes.
 Where a ruling removed the listing, or a value was
 estimated to settle one, a last line names the ruling
 and gives the words or the basis it rests on.)

## Source background

### Public
(What any reader could learn of the publisher: what it does,
 its size and standing, where it is based, how it is funded.
 Brief for well-known names; essential research for unknowns.)

### Researcher notes
(What the research found beyond that and bearing on this
 listing: recent news, signs of growth or trouble, who is
 behind it. Cite sources.)

## Fit

> Scored by {model} ({date}). Subject to audit.

| Dimension | Score | Rationale |
|---|---|---|
| {the campaign's dimensions} | ... | ... |
| **stars** | **{value}** | (formula result) |
| pct_base | {value} | (requirement-by-requirement) |
| pct_amplifier | {tags} | (which apply and why) |
| **pct** | **{value}** | (amplified result) |
| hard_gates | {gates or none} | ... |

### Notes
(Free-text rationale for the key judgments.)
```

## SOP 1: Sweep

### Purpose

Discover every listing the applicant might answer and record it with what its source shows. Sweep leaves no listing out: a listing whose shown values already fail a ruling is recorded like any other, with those values, because rulings change and a listing never recorded cannot be taken up again.

### Inputs

- Applicant profile and configuration (to understand what the applicant might answer)
- The campaign's sources, and what to search for at each

### Process

1. Read the applicant profile and the configuration to establish what the applicant might answer.
2. Search across the campaign's sources. The source mix varies by domain: job boards and company career pages for employment; grant databases and funder websites for funding; conference listings and academic networks for CFPs; procurement portals for tenders. Taken together, the sources, and what is searched for at each, are meant to reach every kind of listing the applicant would answer, in every location the applicant would take one, as the applicant profile and the configuration describe them. A kind or a location no source reaches is a gap, and Sweep fills it with a source of its own choosing, written into the configuration as unconfirmed. What is searched for at a source is no narrower than the configuration makes it: a narrowing Sweep adds for itself is a ruling the applicant never gave. Each search is read for as long as its results stay relevant, and one that returns as many results as the source will give is split into narrower searches until each returns fewer. Each source is searched back to the previous sweep (the latest `date_found` in the registry), or as far back as it keeps listings; a source that keeps listings for less time than that needs sweeping more often than the others.
3. For each listing found that the registry does not hold (Listings and their identity, above), write one row: an `id` in the campaign's format, and every column for which the source's results show a value. The listing is not opened for this. `alive` takes what the source shows, and `unverified` where it shows nothing.
4. A listing that reaches the applicant unsought, in the applicant's mail or passed on by a person, is entered the same way, with `source` saying how it came.
5. Where the same listing appears on several sources, keep the publisher's own address as `url` and record in `source` every source that found it.
6. Run the program that settles rulings from recorded values (`tools/`), so that rows a recorded value already removes are marked before anyone opens them.
7. Output: updated registry with new rows appended. Sweep tells the applicant how many listings each source found and how many of those the registry already held. A source most of whose finds are new shows that the registry holds a small part of what is published. Two sources searched independently of each other estimate how much is published: where they found A and B listings, C of them the same, about A × B ÷ C exist (capture–recapture)

### What Sweep does NOT do

- Does not leave a listing out for a ruling, a score or a guess at either.
- Does not open listings, score them or prepare responses.

## SOP 2: Investigate

### Purpose

Settle, for each listing no ruling has yet removed, whether one does, by reading it at its publisher's; and give each listing that stands the dossier Fit scores from. Without a dossier, ratings are orphaned judgments that cannot be audited or reproduced.

### Model allocation

Investigate is Sonnet-tier work: structured fetch, conversion, and factual research. Parallel Sonnet agents each process a batch of listings. An agent that investigates does not score.

### Process

For each row whose `ruled_out_by` is empty, whose `alive` is not `no`, and whose dossier has no source background:

1. **Open the listing at its publisher's.** Where the row's `url` is a republished copy, find the original, make it the row's `url`, and put the original's source first in `source`. Where a skill is installed for the site, read the listing through it: the skill carries the pace the site tolerates, which other sessions using it share. Otherwise try a plain fetch first, and where it is refused or comes back empty, fetch through a browser. Agents working in parallel take turns with the browser. Where none can be found, the copy is read as the listing and the dossier says so. A row that already has a listing description, its work resumed after a ruling changed, is read from the description, and opened again only for what the description lacks. A listing found closed gets `alive` = `no`, and its work stops.
2. **Record what it shows.** Every column the listing gives a value for is filled or, where a copy's value differs, corrected: amounts, places, dates, and where and how a response is submitted, in the columns the kind or the campaign gives for them. Convert the listing to markdown, stripped of navigation, footers and other boilerplate, and write it to `dossiers/{id}.md` as the listing description.
3. **Settle the rulings still open, the least work first.** Run the program on the row's recorded values. Then take the rulings that reading settles, on the listing's own text. A value a ruling needs that the listing leaves unstated is estimated as Fit estimates one (SOP 3, step 2), with its basis in the dossier, and the ruling is settled on the estimate. At the first ruling that fails, write its name in `ruled_out_by` and stop: the row and the listing description are the record.
4. **Research the source of a listing that stands.** On a platform hosting many publishers' listings, the publisher is the account the listing is posted under; the name it displays is text that account's owner chose, and may be another organisation's. Record the account in `source_account`, and research the organisation that holds it. Where the listing's own description of its publisher and the research describe different organisations, the research is about someone else: say so in "Source background" and keep that research out of the dossier. For publishers that are not household names, do a brief web search to establish: what the organisation does, its approximate size and standing, how it is funded, and any recent news relevant to the listing. Write findings into the "Source background" sections. Where the research changes a value a ruling turns on, who the publisher is among them, that ruling is settled again. Other open listings of the same publisher met on the way are entered as Sweep enters any listing.

### What Investigate does NOT do

- Does not score or rate. The Fit section in the dossier is written by SOP 3.
- Does not research a publisher before every ruling on its listing is settled.

### Output

For every row it took: `alive` = `no`, or a `ruled_out_by` with the listing description, or a full dossier waiting for Fit; and in each case the columns filled with what was found.

## SOP 3: Fit

### Purpose

Score every row that has a full dossier, no `ruled_out_by` and empty Fit columns, and is not known to be dead, using the dossier as primary evidence. A listing found dead before it was scored keeps its row and its dossier and stays unscored; one that dies after scoring keeps its scores. A dimension whose guidance or scale the applicant changes after rows were scored is treated as one added then: its scores in those rows are cleared. A dimension added to the configuration after rows were scored has no score in those rows; Fit adds its column to the registry where the column is missing. Fit goes back over those rows once the applicant has agreed to the dimension, which the configuration shows by the dimension's absence from `unconfirmed`. Going back reads every dossier again, so it is done once for every dimension agreed to by then, and a dimension the applicant is still settling stays under `unconfirmed` meanwhile: rows not yet scored are scored on it like any other, and rows already scored wait for it. On a row scored before, going back changes the new dimension's score, the stars, and their lines in the dossier's Fit section, and leaves the percentage as it was.

### Model allocation

Fit is Sonnet-tier work. When a scoring rubric does the intellectual heavy lifting — defines the dimensions, provides anchor examples, specifies the formula — Sonnet applies it reliably. Rubric-following is Sonnet-tier; rubric-generation and ambiguity resolution are Opus-tier.

Fit runs in a session that did not investigate the listings it scores, and works from the dossier, the applicant profile and the configuration alone. A scorer that also did the reading scores from what it remembers and did not write down; a scorer given only the dossier shows whether the dossier holds enough. Where one session scores several listings, they are drawn at random from all that wait and taken in random order, since each score leans on those just given and listings of one kind scored in a row lean together.

### Inputs

- Registry (with Sweep's and Investigate's columns filled)
- Dossier files (from Investigate)
- Applicant profile
- Scoring rubric: the dimensions in the campaign configuration, each with its guidance, scale and anchors

### Process

For each such row, and each row where the column of a dimension the applicant has agreed to is empty:

1. Read the dossier. The listing description and source background are the primary evidence for scoring. Where the dossier lacks what a score needs, say so in `notes_fit` and score from what it holds.
2. Score each of the campaign's dimensions the row has no score for, using the rubric's anchors. A row scored before is scored only on dimensions the applicant has agreed to. Where a listing leaves a dimension's value unstated (pay, size, hours), estimate it from comparable listings and what is known of the publisher, and mark it as an estimate with its basis. Whether a publisher states a value is its own habit, not a property of what it offers: scoring the unstated as zero, or setting it aside, ranks the few who publish above the many who do not.
3. Compute `stars = clamp(sum-of-dimensions, 1.0, 5.0)`, over the dimensions the row has a score for.
4. Assess `pct_base` by comparing each stated requirement against the applicant profile, counting a requirement met only where the profile's facts show it is met now (step 3 of the likelihood above). List any `hard_gates`.
5. Identify applicable amplifier tags from the campaign's amplifier list.
6. Compute `pct = round(pct_base × factor^(number of amplifiers))`, capped at 95.
7. Write `notes_fit` explaining the key judgments.
8. Write the Fit section into the dossier file, including the `scored_by` attribution.
9. Update the row in the registry.

Fit writes no verdict beyond the scores. A ruling on a score is applied by the selection.

### Output

Updated registry with Fit columns filled. Updated dossier files with the Fit section filled and model attribution recorded.

## SOP 4: Target

### Purpose

Select the shortlist and carry each listing on it to its response.

### Inputs

- Registry (with scores)
- The configuration's rulings, `group_by` and shortlist size

### Process

1. Compute the shortlist (Selection, above) with a query over the registry; `sift-registry-format.md` shows one. The shortlist is what the applicant reads.
2. For each listing on it with no response yet, the response is prepared by the method the campaign configuration names, where it names one. The listing's id, its row and its dossier are what SIFT offers that method. Where no method is named, note in `notes_target` what to emphasise from the applicant profile for this listing, and which of the applicant's existing response materials to start from (a proposal template for a grant call, an abstract variant for a CFP) where the configuration says, under `other`, where they are kept.
3. Each attempt to submit a response is recorded in the row when it ends, whichever method prepared the response: `attempted_at` and `attempt` as the registry format describes them, and `status`. The responses still to submit are the shortlist's rows whose `attempt` is empty or begins with `retry`.

### Output

The shortlist, and for each listing answered, the record of its submission and progress.

## Artefacts

| Artefact | Created by | Consumed by | Location |
|---|---|---|---|
| Registry (TSV) | Sweep (rows); Investigate (values, `ruled_out_by`); Fit (scores); whoever submits (attempts) | All phases | Campaign directory |
| Dossier files | Investigate (description; background for listings that stand); Fit (scoring section) | Fit, the response method, human review | `dossiers/{id}.md` |
| Applicant profile | Pre-campaign (by the applicant) | Investigate (rulings on who may apply), Fit (scoring against requirements) | Where the campaign configuration says |
| Campaign configuration | Set up with the applicant before the campaign; later gaps filled by the phase that meets them, marked unconfirmed | Sweep (sources), Investigate (rulings), Fit (dimensions, amplifiers), Target (rulings on scores, grouping, shortlist size, response method) | `campaign.yaml` in the campaign directory |
| Domain document | Kept with this methodology; not made per campaign | Sweep (columns, kinds of source), Target (hand-over) | `domains/` |

## Model assignment

| Phase | Model tier | Rationale |
|---|---|---|
| Sweep | Sonnet | High-volume search and data extraction. Pattern-following. |
| Investigate | Sonnet | Structured fetch, HTML-to-markdown conversion, factual research, and rulings the listing's text settles. |
| Fit | Sonnet | Rubric application. The rubric does the intellectual heavy lifting; Sonnet applies it. |
| Target | A query | The selection is computed. The response takes the tier of the method that prepares it. |

## Application areas

SIFT applies to any domain where an external party publishes a need and invites responses. The following are the domains where the structure holds cleanly — where the listing is a genuine published want, the applicant evaluates fit against a profile, and the response requires preparation.

**Job listings.** The publisher is an employer. The listing is a job posting. The applicant profile is the record of a person's career and what they are looking for. The response is a candidacy. The sources, columns and hand-over for this kind are in `domains/jobs.md`.

**Grant and funding calls.** The publisher is a funding body (government agency, foundation, research council). The listing is a call for proposals or expressions of interest. The applicant profile is an organisation capability statement or researcher CV. The response is a grant proposal. The star dimensions might measure research alignment, funding amount, institutional prestige, and reporting burden.

**Conference CFPs.** The publisher is a conference organising committee. The listing is a call for papers, talks, or workshops. The applicant profile is a speaker or researcher profile. The response is an abstract or paper submission. The star dimensions might measure audience relevance, venue prestige, travel burden, and topic alignment.

**Tenders and RFPs.** The publisher is a procurement authority (government, corporation, NGO). The listing is a request for proposals or request for quotations. The applicant profile is a company capability statement. The response is a tender submission. The star dimensions might measure contract value, strategic alignment, compliance burden, and competitive position.

**Programme admissions.** The publisher is an educational institution or professional body. The listing is an admission call (degree programme, fellowship, accelerator). The applicant profile is an applicant CV or portfolio. The response is an application. The star dimensions might measure programme prestige, career trajectory value, financial terms, and location compatibility.

**Partnership calls.** The publisher is an organisation seeking collaborators (research consortia, industry alliances, joint ventures). The listing is a call for partners. The applicant profile is an organisation capability statement. The response is a partnership proposal. The star dimensions might measure strategic alignment, resource commitment, network value, and governance compatibility.

**Bounties and open-source project calls.** The publisher is a project maintainer or sponsoring organisation. The listing is a bounty, a "help wanted" issue, or a call for contributors. The applicant profile is a developer portfolio or contribution history. The response is a proposal or direct contribution. The star dimensions might measure technical alignment, compensation, project visibility, and learning value.
