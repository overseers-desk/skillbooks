# SIFTS — evaluating listings and submitting to them

## What SIFTS is

SIFTS is a pipeline in five phases for evaluating published listings, choosing which to submit to, and sending the submissions. The name is an acronym:

- **S** — Sweep. Discover listings from all available sources, record each with what its source shows, and read each one no condition has yet removed.
- **I** — Investigate. Research the publisher of each listing that still stands once it has been read.
- **F** — Fit. Judge each listing still standing on two axes: its value to the applicant and the applicant's chance of being chosen.
- **T** — Target. Shortlist the listings to submit to from what Fit recorded, and hand each to the preparing of its submission.
- **S** — Submit. Send each prepared submission to its publisher, and record what came of it.

A "listing" in SIFTS is a published statement of need: someone has declared that they want something and invited submissions. A job posting is a listing. A grant call is a listing. A conference's call for papers (CFP), a government tender, a programme admission, a partnership call, and an open-source bounty are all listings. The common structure is that the publisher has a need, has described it, and is waiting for candidates to present themselves.

SIFTS applies to any field where the universe of published listings exceeds the applicant's capacity to pursue all of them, and where each listing has both variable desirability and variable probability of success.

This document holds what is true of every listing. What is true of every listing of one kind (the columns a job posting or a grant call needs, where such listings are found, how the submission is prepared) is in that kind's domain document under `knowledge/`. What one applicant chose (the conditions, what the campaign weighs, the sources, the tags) is in the campaign configuration, in the campaign directory in the applicant's own files. A kind of listing with no domain document defines its columns in the campaign configuration too.

## The problem SIFTS solves

An applicant facing thousands of open listings cannot read all of them closely, and cannot rank what has not been read. Without structure, three failure modes emerge.

The first is premature filtering. The applicant skims titles, discards anything that does not immediately appeal, and pursues a handful of familiar-looking listings. This is comfortable but leaves high-value opportunities undiscovered, and a listing that was never recorded cannot be reconsidered when the applicant's standards change.

The second is orphaned judgement. The applicant scores a listing based on the listing's text alone, then the listing closes. The score cannot be audited because the evidence is gone. Three months later, a similar listing appears at the same organisation, and the applicant cannot remember why the first one scored well or poorly.

The third is uniform effort. Every listing is fetched, researched and scored alike, although for most of them one stated fact, an amount, a place, a rule on who may apply, already shows that the applicant will not submit to it. The work spent on those is taken from the listings that could be submitted to.

SIFTS addresses the first by recording every listing found, whatever it shows. It addresses the second by making every judgement traceable to a listing file. It addresses the third by its rule of work: a listing is worked on only for as long as something about it is unsettled, and what settles it is written down, so that nothing is settled twice.

The two-axis scoring framework addresses a subtler problem: the conflation of desire with feasibility. A listing worth a great deal to the applicant with a 10% chance of success is a different proposition from one of middling worth with an 85% chance. A single-axis ranking conflates these; two axes keep apart wanting something and being able to get it.

## The five phases

| Phase | Purpose |
|---|---|
| **Sweep** | Discover listings, record what their sources show, and read those no condition has removed. Leave none out. |
| **Investigate** | Research the publisher of each listing still standing, into the listing file Fit scores from. |
| **Fit** | Score each listing still standing against the applicant profile on two axes. |
| **Target** | Compute the shortlist from what Fit recorded, and hand each shortlisted listing to the preparing of its submission. |
| **Submit** | Send each prepared submission by the route the listing gives, and record the attempt. |

No phase waits for another to finish: a row is taken by the phase whose state it is in (Registry concept, below), so some listings are scored while others are still being read. The sources are worked side by side, each at the pace its site tolerates, and none waits for another. Submit is the exception: submissions are sent one at a time, since a form may need the browser window in front. The session running a phase keeps the plan, the applicant's choices, and what comes back as counts and file paths. Listings' texts, lists of rows and each batch's report stay with the agents doing the work: for each source one of them runs its batches and reports once, when the source is done.

## Conditions and the rule of work

A campaign's configuration makes two kinds of choice about listings. Some are what the applicant weighs in a listing, and what Fit judges of them ranks the listings (the two axes, below). A **condition** is something a listing has to meet for the applicant to submit to it at all, such as a figure no lower than the applicant would accept, or a rule on who may apply that the applicant meets. A listing that fails one is removed however it ranks, and the registry's `removed_by` holds that condition's `id`.

The configuration holds its conditions in three stages: `read`, what an opened listing has to meet before anyone reads it; `score`, what a listing has to meet to be researched and scored; and `shortlist`, what it has to meet on the figures the shortlist computes. A `read` condition is checked by a program on the listing's text as opened, the whole of it, the publisher's own sections included. Its `text_holds_one_of` lists words, and the listing is removed unread where its text holds none of them. A word matches where no letter or digit of a script that separates words by spaces adjoins it. One with a capital letter in it matches only as written, and one in lower case in any case. A space in a listed phrase also matches a hyphen. A listing a `read` condition removes keeps its listing description as the evidence, like any listing removed after opening.

Of each `score` condition, the configuration says what settles it. One with a `field` is settled by a value the registry records in that column, compared with a figure or a list the condition gives; a program settles it, with no reading. The others are settled by reading, and whoever does the reading settles them: on what the source's results state of the listing, where that already shows it fails, and otherwise on the listing itself.

The rule of work follows from this. Every phase records each value it meets, in the registry, whether or not anything turns on it yet. A listing is worked on while a condition on it is unsettled; once it meets every `read` and `score` condition, it is researched and scored. The first condition that fails ends the work on the listing: `removed_by` names it, the values already found stay in their columns, and nothing further is sought, so the columns no condition needed may stay empty. Conditions are taken in the order of the work each costs: first the `score` conditions the source's results settle, a recorded value by the program and a plainly stated fact by whoever is sweeping; then, once the listing is opened, the `read` conditions; then the `score` conditions the listing's own text settles; and research on the publisher only for a listing that stands after all of these. Before a listing is opened, a condition removes it only where the results state the fact the condition turns on and the listing plainly fails it. Where the results are silent, or leave room for doubt, the listing is opened and the condition is settled on its text. A configuration may say that one of its conditions also removes a listing whose results are silent on it; unless it does, silence opens. What the applicant weighs settles nothing at this point, so a listing that looks likely to rank low is opened like any other.

What settles a condition is what the listing's publisher states. Many sources republish listings that others published, and the copy's values (an amount in another currency, a date, a place, a mark that the listing has closed) are the copier's and may be wrong. A source is an original where whoever has the need, or someone acting for them, put the listing there; the configuration marks the sources that copy. A copy's title and text are read as the listing's own, but neither the program nor anyone reading acts on a copy's values: a condition that turns on one stays open until the original is found. The original is looked for once the copy has been read and still stands, while its publisher is researched. A copy whose original cannot be found or opened is neither closed nor removed for that; it stands as a copy, and its listing file says so.

A `shortlist` condition, on a computed figure (`stars` or `chance`), needs no mark in the registry: the shortlist (below) computes the figure and applies the condition to it. Its floor may itself follow from the other figure, so that a listing worth more to the applicant is kept at a lower chance.

Conditions change. When one does, the program is run again: a row whose recorded value now passes, or whose condition the configuration no longer holds, loses its `removed_by` and is taken up where its work stopped, and a row whose value now fails gains one, scored or not. A `read` condition, or a `score` condition that reading settles, when it is changed or added, is settled again for every row it could bear on, scored rows included: from the listing description where the listing file holds one, and, for a `score` condition, from the row's own columns where the row was removed unopened. Nothing is swept again, since every listing found was recorded, and nothing is read again that no changed condition bears on.

## What is recorded and what is computed

The registry records what was found and what was judged: what a listing states, and what Fit made of it. Whatever follows from those by a rule of the configuration is computed when someone looks, and is stored nowhere: a listing's stars, its chance, an amount converted to the unit a condition compares, the shortlist. An amount is recorded as the listing states it, in its own currency and per whatever unit it is stated for, and the program that settles conditions converts it by the configuration's rates. So when the applicant changes a rule, the answer changes and no reading is done again. One mark is kept although it follows from recorded values: `removed_by`, where a recorded value settles the condition, because it is what stops work on a row; the program rewrites it when the condition, a rate or a unit changes. Only a change to what is judged, something new to weigh or a scale or its guidance redrawn, costs a reading.

## The two axes

### Value

Value is what a listing is worth to the applicant if it could be had. The configuration lists what the applicant weighs (`value`), each thing with the figures it can take and what each figure means. Fit judges a listing on each, and the registry's `value` field holds the judgements, separated by commas, in the configuration's order. The order is the field's only key, so the list is added to at its end and never reordered; something the applicant stops weighing keeps its place, and later rows leave that place empty.

A listing's **stars** are computed from its `value` by the configuration's formula, and by plain addition where the configuration states none. The formula is the applicant's: one applicant adds, another lets one judgement scale another, a third rescales the result to a range that reads well. The configuration may say what an empty place counts as, so that a listing judged before the list grew still ranks; a listing with an empty place the formula needs and no such figure has no stars. A retired place is left out of plain addition, and a formula stops naming it. Each listing file's Fit table pairs every figure with its name, so a list reordered by mistake is put right from the listing files.

Example families of things weighed (not prescriptive):

- **Strategic value**: does the listing provide access, knowledge, network position, or influence that is scarce and transferable?
- **Economic value**: what is the financial return (compensation, funding amount, prize, contract value)?
- **Stepping-stone value**: does submitting successfully open a category of future opportunities currently inaccessible?
- **Effort compatibility**: is the work within the applicant's available capacity?

### Chance

Chance is how likely the applicant is to be chosen if they submit, as a percentage. Fit records two things, and the chance is computed from them.

**The base** (`chance_base`, 0–100) compares the listing's stated requirements against the applicant profile. Each unmet requirement lowers it, by how firmly the publisher is likely to hold to the requirement.

**The tags** (`chance_tags`). The campaign defines tags for circumstances that raise the applicant's odds beyond what matching the stated requirements shows. A tag applies where the listing shows the circumstance and the applicant profile states that the applicant meets its side of it now, as for a requirement.

The chance is the base multiplied by the configuration's factor once for each tag, rounded to a whole number with a half going up, and it stops at 95, because the product can pass 100 and no submission is certain to be chosen. The factor is a judgement of how much one such circumstance is worth; 1.15 is where a campaign with no outcomes to judge from starts.

**Unmet requirements.** Requirements the listing states as required that the applicant does not meet (credentials, registrations, a length of specific experience, and rules on who may apply). A requirement is met where a reader at the publisher would conclude it is met now from the applicant profile's facts, read together. Facts may be combined: dated engagements doing the kind of work asked for add up to a length of it, and work done within a setting is experience of that setting. A willingness, a plan, a route or a lower level does not meet it; Fit says what stands in its place. A requirement the facts are silent on is open: not listed as unmet, and a smaller cut to `chance_base`. A requirement the listing only prefers is not one, and neither is one the configuration excludes as such for this applicant. Unmet requirements enter the chance through `chance_base` and are listed so the applicant can see them before investing effort. An unmet requirement does not by itself remove a listing: it removes one only where a condition of the configuration says so, and such a condition is settled before Fit, like any other.

### The two axes together

Stars answer: "Is this worth pursuing if we could get it?" Chance answers: "Can we realistically get it?" They are kept apart so that the applicant can see which of the two a listing owes its place to, and so that a `shortlist` condition can bear on one alone.

## Shortlist

Which listings the applicant submits to is computed from the registry; no phase marks it on a row. The shortlist is the listings that are not known to be closed, have been through Fit and have stars, are removed by no condition and meet every `shortlist` condition, ranked by stars and then by chance, down to the number `shortlist` gives as its `size`, or all of them where it gives none.

Several listings may be alternatives for one submission: one publisher's call for the same work under several headings, say. The configuration names the columns whose values, where listings share them all, make the listings alternatives (`shortlist`'s `group_by`), and the shortlist takes the highest-ranked of each such group. A listing with no value in one of those columns stands by itself, and so does every listing in a campaign that names none. A listing is submitted to once an attempt to submit to it has gone through, and a group one of whose listings has been submitted to is submitted to, whatever has become of that listing since.

Some publishers limit how many submissions one applicant may send them in a period. A kind whose publishers do this keeps the limits in a file its domain document names, one row per limit. The shortlist counts the submissions sent to that party within the period, from `attempt` and `attempted_at`, and takes no more of its listings than the limit leaves, the highest-ranked first.

Because the shortlist is computed when someone looks, it follows every change: a new judgement, a listing that closed, a condition or a formula the applicant moved. The applicant changes what is shortlisted by changing the configuration, not by marking rows.

## Listings and their identity

A listing is one published need, wherever it is seen. It is known by its publisher and the publisher's own identifier for it (a reference number, the address of its page at the publisher's) where any copy shows one, and otherwise by its publisher, title and place, compared as a reader would compare them and not letter by letter. The same listing at another address is not another listing, and one call published for several places under one identifier is one listing with several places. A listing the registry already holds gets no new row; its row gains the source that found it again, and any value that source newly shows. Where two rows are later found to hold one listing, the row entered first is kept, with the other's sources and any value it lacked, and the other row is taken out of the registry; no condition is settled on a row that is to go.

## Campaign directory

SIFTS works from a campaign directory in the applicant's own files: the configuration, the registry and the listing files. `specs/working-folder.md` gives its layout and what the configuration holds. Every phase starts by reading the configuration.

Where there is no campaign directory yet, the first act is to set one up, and the applicant is asked for the choices the configuration holds. A choice that could not be put to the applicant, because the applicant is away or because it only came up in a later phase, is made by the phase that needs it and written into the configuration, marked as not yet confirmed by the applicant.

## Registry concept

The registry is a TSV file that accumulates data left-to-right as listings move through the pipeline. One row per listing. How far a row has come is read from what it holds, and no column states it:

| State | The row holds | Taken by |
|---|---|---|
| Removed | `removed_by` | nobody, unless the condition changes |
| Closed | `alive` = `no` | nobody |
| Found | no listing file | Sweep, to read it |
| Read | a listing file with the listing description alone | Investigate |
| Researched | a listing file with source background, and an empty `chance_base` | Fit |
| Judged | `chance_base` | the shortlist, then Target and Submit |

Removed and Closed are looked for first. What puts a row in its next state (the listing description, the source background, `chance_base`) is written last, so no row shows a state whose work is unfinished. Whoever works a phase takes waiting rows in random order, so that two seldom meet on one row, and looks at a row's state again just before starting on it. Every change to the registry is made by its program (`specs/registry.md`, "Programmatic access"), with the state the row had to be in as part of the statement: a change that reaches no row means someone else has done the work, and what was prepared for that row is dropped.

The registry has core columns (present in every campaign), then the columns of the campaign's kind of listing, so that every campaign of a kind has a registry of the same shape. The core schema is defined in `specs/registry.md` and a kind's columns in its domain document; a kind with no domain document defines its columns in the configuration.

## Applicant profile

Each campaign has an applicant profile: a description of the entity submitting to listings. For a job-seeking campaign, this is the record of a person's career and what they are looking for. For a grant campaign, it is an organisation capability statement. For a CFP campaign, it is a researcher or speaker profile.

The applicant profile is what Fit scores against, and what Submit answers from where a form asks about the applicant. SIFTS does not prescribe its format, only that it exists and that both read it. The campaign configuration gives its path, or the paths of the files that make it up. SIFTS reads from it what the applicant has done and what the applicant is looking for, and takes neither a preference nor a past fact for a present one, and writes nothing to it. The profile may be a file the applicant keeps for other uses too and may hold more; SIFTS leaves the rest alone.

## Listing file

Each listing that is read gets a listing file: a markdown document that captures the full listing description and, for a listing no condition removed, background on the publishing organisation and (once Fit runs) the scoring rationale. A listing a condition removed after it was opened keeps the description alone, which is the evidence for the condition; one removed unopened, on what its source's results showed, has no listing file. The listing file is the permanent evidence base. When a listing closes — the URL returns 404, the listing is taken down — the listing file preserves everything that was known when the listing was read.

Listing files are stored in the campaign directory at `listings/{id}.md`, where `{id}` matches the registry's `id` column.

### Listing file format

```markdown
---
id: {id}
source_name: {who published the listing}
source_account: {the publisher's page or profile on the hosting platform, if any}
title: {listing title}
url: {primary URL}
fetched: {ISO date}
fetch_method: plain | browser | results | failed
scored_by: {model that scored, if applicable}
---

## Listing description

(The full listing converted from HTML to markdown.
 If fetch failed entirely, state "Fetch failed: [reason]"
 and reproduce whatever is known from sweep notes.
 Where a condition removed the listing, or a value
 was estimated to settle one, a last line names the
 condition and gives the words or the basis it rests on.)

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

| Judged | Figure | Rationale |
|---|---|---|
| {each thing the campaign weighs} | ... | ... |
| chance_base | {value} | (requirement-by-requirement) |
| chance_tags | {tags} | (which apply and why) |
| unmet_requirements | {unmet requirements or none} | ... |

### Notes
(Free-text rationale for the key judgements.)
```

## Sweep

### Purpose

Discover every listing the applicant might submit to, record it with what its source shows, and read each one no condition has yet removed, so that every listing found comes to be either removed by a condition the registry names or read and still standing. Sweep leaves no listing out: a listing whose shown values already fail a condition is recorded like any other, with those values, because conditions change and a listing never recorded cannot be taken up again.

### Inputs

- Applicant profile and configuration (to understand what the applicant might submit to)
- The campaign's sources, and what to search for at each

### Process

Steps 2 to 7 are taken for each source. Where a source is searched the way a visitor would search it, they are taken search by search, so that what one search found is read before the next search is made: a site that sees search after search with nothing opened may limit the visitor.

1. Read the applicant profile and the configuration to establish what the applicant might submit to.
2. Search across the campaign's sources. The source mix varies by domain: job boards and company career pages for employment; grant databases and funder websites for funding; conference listings and academic networks for CFPs; procurement portals for tenders. Taken together, the sources, and what is searched for at each, are meant to reach every kind of listing the applicant would submit to, in every location the applicant would submit to one, as the applicant profile and the configuration describe them. A kind or a location no source reaches is a gap, and Sweep fills it with a source of its own choosing, written into the configuration as unconfirmed. What is searched for at a source is no narrower than the configuration makes it: a narrowing Sweep adds for itself is a condition the applicant never gave. How each source is searched is planned once and kept in the configuration, as the source's `searches`, so that every sweep makes the same searches: the fewest that reach what the configuration asks for there, each taking as much as the source accepts in one search (several terms or kinds of listing together, a region in place of its countries) where a test has shown the wider search finds what the narrower ones would. A sweep makes the searches the configuration lists; where it lists none, or where the sweep's report shows a search bringing little that an earlier one had not, the sweep writes a better plan into the configuration, unconfirmed. Each search is read for as long as its results stay relevant. A sweep after the first goes over the same ground as the one before it, and what it adds is whatever the registry does not yet hold, whenever it was posted, since an earlier sweep may have missed it. The listings posted since the sweep before are searched for and read first, from every source. The older listings it adds, the rows earlier sweeps left unread, and the rows a changed condition is to be settled again on wait until those are read, however long the slowest source takes. A source that keeps listings for a shorter time than the sweeps are apart needs sweeping more often than the others.
3. For each listing found that the registry does not hold (Listings and their identity, above), write one row: an empty `id`, which is numbered in the campaign's format as the row is written, and every column for which the source's results show a value. `alive` takes what the source shows, and `unverified` where it shows nothing.
4. A listing that reaches the applicant unsought, in the applicant's mail or passed on by a person, is entered the same way, with `source` saying how it came.
5. Where the same listing appears on several sources, keep the publisher's own address as `url` and record in `source` every source that found it.
6. Settle what the results already settle (Conditions and the rule of work, above). Run the program that settles `score` conditions from recorded values (`bin/`), then take those that reading settles, on what the results state of each new row. A row a condition removes here has the condition's `id` in `removed_by` and is not opened; its columns are the record.
7. Read every row in the state Found (Reading a listing, below).
8. Output: the registry with its new rows, each one removed by a named condition, found closed, or read and still standing with its listing description. Sweep tells the applicant, for each source, how many searches it made and how many of their finds an earlier search of the same sweep had already brought, how many listings it found, how many of those the registry already held, how many a condition removed unopened, how many a `read` condition removed unread, how many were read, and how many of those still stand. A source few of whose listings stand after reading is being searched for the wrong thing, and Sweep says so, with what its listings fell on. A later sweep that finds several times as many listings as the registry held shows that the search has changed or that listings already held are going unrecognised; Sweep finds out which, and tells the applicant, before it reads what it found. A source most of whose finds are new shows that the registry holds a small part of what is published. Two sources searched independently of each other estimate how much is published: where they found A and B listings, C of them the same, about A × B ÷ C exist (capture–recapture)

### Reading a listing

1. **Open the listing at its publisher's.** Where the publisher's own results already carried the listing's whole text, that text is the listing and nothing is fetched. Where a skill is installed for the site, read the listing through it: the skill carries the pace the site tolerates, which other sessions using it share. Otherwise try a plain fetch first, a request to the site's own interface for programs being one, and where it is refused or comes back empty, fetch through a browser. A listing that none of these opens is neither closed nor removed for that: it stands unread with `alive` as it was, and `notes_sweep` says what was tried. A refusal shows what one means of opening could not do, so the listing is tried again when another means is to hand. Agents working in parallel take turns with the browser. A republished copy is read as it stands, and the listing file says it is a copy. A row that already has a listing description, its work resumed after a condition changed, is read from the description, and opened again only for what the description lacks. A listing found closed gets `alive` = `no`, and its work stops.
2. **Check the `read` conditions.** A program checks the listing's text as opened against them (Conditions and the rule of work, above). A listing that fails one gets that condition's `id` in `removed_by` and its listing description (step 6), and goes no further.
3. **First reading, where the campaign does.** Where `score`'s `pre_reading` names a model, that model reads the listing first and removes it where steps 4 and 5, taken without estimating anything, show a condition failing: it writes the listing description (step 6), and Sweep's own reader does not read the listing. Any other listing goes to Sweep's own reader, who takes steps 4 to 6 as if no one had read it before.
4. **Record what it shows.** Every column the listing gives a value for is filled or, where a copy's value differs, corrected: who published it and whose need it states (`source_name`, `on_behalf_of`), amounts, places, dates, and where and how a submission is made, in the columns the kind or the campaign gives for them, and a limit on submissions in the limits file (Shortlist, above).
5. **Settle the conditions still open, the least work first.** Run the program on the row's recorded values. Then take the `score` conditions that reading settles, on the listing's own text. A value a condition needs that the listing leaves unstated is estimated as Fit estimates one (Fit, step 2), with its basis in the listing file, and the condition is settled on the estimate. At the first condition that fails, write its `id` in `removed_by` and settle no more.
6. **Write the listing description.** Convert the listing to markdown, stripped of navigation, footers and other boilerplate, and write it to `listings/{id}.md`, whether the listing stands or a condition removed it: the row and the listing description are the record.

### What Sweep does NOT do

- Does not leave a listing out for a condition, a ranking or a guess at either.
- Does not hold a listing back from being read for how it is likely to rank.
- Does not research publishers, score listings or prepare submissions.

## Investigate

### Purpose

Give each listing that still stands once it has been read the background Fit scores from: who its publisher is and what is known of it. Without a listing file, ratings are orphaned judgements that cannot be audited or reproduced.

### Model allocation

Investigate is Sonnet-tier work: factual research. Parallel Sonnet agents each process a batch of listings. An agent that investigates does not score.

### Process

For each row in the state Read (Registry concept), research its publisher. Where the row is a republished copy, find the original first: make it the row's `url`, put the original's source first in `source`, correct what the copy had wrong, and settle the conditions left open. On a platform hosting many publishers' listings, the publisher is the account the listing is posted under; the name it displays is text that account's owner chose, and may be another organisation's. Record the account in `source_account`, and research the organisation that holds it. Where the listing's own description of its publisher and the research describe different organisations, the research is about someone else: say so in "Source background" and keep that research out of the listing file. For publishers that are not household names, do a brief web search to establish: what the organisation does, its approximate size and standing, how it is funded, and any recent news relevant to the listing. Write findings into the "Source background" sections. Where the research changes a value a condition turns on, who the publisher is among them, that condition is settled again. Other open listings of the same publisher met on the way are entered as Sweep enters any listing.

### What Investigate does NOT do

- Does not score or rate. The Fit section in the listing file is written by Fit.
- Does not research a publisher before its listing has met every `read` and `score` condition.

### Output

For every row it took: `alive` = `no`, or a `removed_by` with the listing description, or a full listing file waiting for Fit; and in each case the columns filled with what was found.

## Fit

### Purpose

Judge every row in the state Researched (Registry concept), using the listing file as primary evidence. A listing found closed before Fit keeps its row and its listing file and stays unjudged; one that closes after keeps what Fit recorded.

When the applicant adds something to weigh, or redraws the scale or guidance of something already weighed, the rows judged before have an empty or an outdated place in `value`; a redrawn one is emptied in every row when the applicant agrees to the change. Fit goes back to fill it once the applicant has agreed to the change, which the configuration shows by its absence from `unconfirmed`, and only for rows that could still be shortlisted: alive, removed by no condition, and with a chance that meets every `shortlist` condition on it. Going back reads the listing file again, so it is done once for everything agreed by then. A changed formula, factor or condition needs no going back.

### Model allocation

Fit is Sonnet-tier work. When a scoring rubric does the intellectual heavy lifting — defines what is weighed and provides anchor examples — Sonnet applies it reliably. Rubric-following is Sonnet-tier; rubric-generation and ambiguity resolution are Opus-tier.

Fit runs in a session that neither read nor investigated the listings it scores, and works from the listing file, the applicant profile and the configuration alone. A scorer that also did the reading scores from what it remembers and did not write down; a scorer given only the listing file shows whether it holds enough. Where one session scores several listings, they are drawn at random from all that wait and taken in random order, since each score leans on those just given and listings of one kind scored in a row lean together.

### Inputs

- Registry
- Listing files (from Sweep and Investigate)
- Applicant profile
- Scoring rubric: what the configuration lists under `value`, each with its guidance, scale and anchors

### Process

For each such row, and each row it goes back to:

1. Read the listing file. The listing description and source background are the primary evidence. Where the listing file lacks what a judgement needs, say so in `notes_fit` and judge from what it holds.
2. Judge the listing on each thing the configuration weighs that the row has no figure for, using the rubric's anchors, and write the figures into `value` in the configuration's order. Where a listing leaves unstated what a judgement turns on (an amount, a size, a duration), estimate it from comparable listings and what is known of the publisher, and mark it as an estimate with its basis. Whether a publisher states a value is its own habit, not a property of what it offers: treating the unstated as zero, or setting it aside, ranks the few who publish above the many who do not.
3. Assess `chance_base` by comparing each stated requirement against the applicant profile, as **Unmet requirements** above says. List any `unmet_requirements`, and each open requirement in `notes_fit`.
4. Record in `chance_tags` the campaign's tags that apply.
5. Write `notes_fit` explaining the key judgements.
6. Write the Fit section into the listing file, including the `scored_by` attribution.
7. Update the row in the registry.

Fit records judgements and computes nothing from them: stars, chance and the `shortlist` conditions on them belong to the shortlist.

### Output

Updated registry with `value`, `chance_base` and `chance_tags` filled. Updated listing files with the Fit section filled and model attribution recorded.

## Target

### Purpose

Compute the shortlist and hand each listing on it to the preparing of its submission.

### Inputs

- Registry (the rows Fit has judged)
- The configuration's formula, factor and `shortlist`

### Process

1. Compute the shortlist (Shortlist, above) with `bin/shortlist.py`, which reads the registry and the configuration. The shortlist is what the applicant reads.
2. A listing is handed on when its submission is to be begun, not before, and is opened at its `url` then. One found closed gets `alive` = `no`, and the shortlist, computed again, gives its place to the next. For each listing on it with no submission yet, the submission is prepared by what the campaign configuration's `submission_prepared_by` names, where it names something. The listing's id, its row and its listing file are what SIFTS offers it. Where it names nothing, note in `notes_target` what to emphasise from the applicant profile for this listing, and which of the applicant's existing submission materials to start from (a proposal template for a grant call, an abstract variant for a CFP) where the configuration says, under `other`, where they are kept.

### Output

The shortlist, and for each listing on it, a submission prepared or being prepared.

## Submit

### Purpose

Send each prepared submission to its publisher by the route the listing gives, and record what came of it.

### Inputs

- The shortlist's rows whose `attempt` is empty or begins with `retry`, and whose submission what `submission_prepared_by` names, or the applicant where it names nothing, has said is ready to send
- The rows already submitted, for what their publishers have said since
- `submission_route` and `submission_notes`, as they were recorded when the listing was read
- The submission, as what prepared it left it
- The applicant profile, the registry and the configuration's `sending` choices

### Process

Every row the inputs name is sent. Three things stop one, and nothing else holds it back: the listing has closed (step 1), a question goes to the applicant (step 4), or the route needs an act the sender cannot do (step 5). The number of submissions already sent to a publisher is the shortlist's to count, and another agent's caution is no reason.

1. Open the listing at the route recorded. A listing found closed gets `alive` = `no`, and the attempt is recorded as `failed`.
2. Send the submission as it was prepared. Where what prepared it keeps several versions, the one it names as the one to send is sent.
3. Answer what the form asks beyond the submission from three places: the applicant profile, for what it asks of the applicant; the registry, for what it asks of this listing and of earlier submissions to the same publisher; the configuration's `sending` choices, for the rest. What the form asks again of the submission's own content is entered as the submission states it.
4. A question these do not answer outright is answered, or put to the applicant, as "Questions the form asks" below says. An answer Submit derived or forced is recorded with the attempt as the one or the other. A question put to the applicant stops the attempt as `retry`, with the question and the path that put it there in `notes_target`.
5. Where the route needs something the agent sending cannot do, such as an act only a person may perform, the configuration's `sending` choices say who does it, and the attempt is a `retry` until then.
6. Record the attempt in the row when it ends, whatever prepared the submission: `attempted_at` and `attempt` as the registry format describes them, and `status`. It is `submitted` only where the publisher confirmed it, and the confirmation is quoted in the note; a form that closed with no confirmation is a `retry`. A limit the form states, or refuses under, is recorded in the limits file.
7. What the publisher says afterwards updates `status` in the same row.

### Questions the form asks

Every question put to the applicant holds a submission back and takes the applicant's attention; every answer given without the applicant goes out in the applicant's name. The configuration says where the line between the two falls, in two `sending` choices, and Submit works to that line: it holds back no more than they say.

**Opinion or fact.** A question of opinion asks what the applicant thinks, wants or is willing to do; a question of fact asks what is or was so. A question asking for new prose is one or the other by what it asks, and its answer keeps with the submission it goes with.

**A question of opinion.** `sending.opinions` says what becomes of one. Under `derived`, Submit answers it as an applicant answers to stay in consideration, within the limits the profile gives; a preference there is not a limit. Under `asked`, it goes to the applicant.

**A derived answer.** Whatever in the three places bears on a question of fact is read together, as a reader at the publisher would read it, and the question is answered from it: a place the applicant has been answers a question about the region it lies in, and work done under another title answers a question about years of that work. That the record does not use the form's words, that two of its entries differ, or that the applicant was never asked, does not make the record silent. A derived answer is given in every campaign, within what the profile says may be said of the applicant: a question that only a fact the applicant withholds would answer goes to the applicant, unless the profile says when that fact is given.

**A forced answer.** On a question of fact about which the record is silent, the only answer Submit can give is forced: its best estimate from everything it knows. `sending.forced_answers` names the level of forced answer the applicant accepts, and each level includes the one before it.

| Level | Submit forces an answer |
|---|---|
| `none` | Never |
| `inconsequential` | Where a wrong answer would change neither how the submission is judged nor anything outside it |
| `correctable` | Also where a wrong answer would matter but can be put right at a later stage of the publisher's process, or the answer can be worded so that it can. Of the answers open to it, Submit gives the one that leaves correction possible |

A question of fact that the campaign's level leaves unanswered goes to the applicant.

**The path of a question put to the applicant.** A question reaches the applicant with each judgement that sent it there, so that one wrongly put shows which judgement was wrong: the form's words; whether Submit took it for opinion or fact; for a question of fact, the entries of the three places nearest to it and why none bears on it, or the entry that withholds the answer; the `sending` choice it was put under, with its value; and, where a forced answer was refused, the answer it would have been, what a wrong one would cost, and why it could not be put right later.

### What Submit does NOT do

- Does not alter the submission it sends.
- Does not choose which listings are submitted to; the shortlist does.

### Output

For each submission taken: a row whose `attempt` says what happened, with the publisher's confirmation quoted where it went through.

## Artefacts

| Artefact | Created by | Consumed by | Location |
|---|---|---|---|
| Registry (TSV) | Sweep (rows, values, `removed_by`); Investigate (what research corrects); Fit (judgements); Submit (attempts) | All phases | Campaign directory |
| Limits file | Sweep, Submit | The shortlist | Campaign directory, named by the domain document |
| Listing files | Sweep (description); Investigate (background for listings that stand); Fit (scoring section) | Fit, what prepares the submission, human review | `listings/{id}.md` |
| Applicant profile | Pre-campaign (by the applicant) | Sweep (conditions on who may apply), Fit (scoring against requirements), Submit (what a form asks of the applicant) | Where the campaign configuration says |
| Campaign configuration | Set up with the applicant before the campaign; later gaps filled by the phase that meets them, marked unconfirmed | Sweep (sources, `read`, `score`), Fit (what is weighed, tags), Target (formula, factor, `shortlist`, `submission_prepared_by`), Submit (`sending`) | `campaign.yaml` in the campaign directory |
| Domain document | Kept with the pipeline; not made per campaign | Sweep (columns, kinds of source), Target (hand-over), Submit (routes, stages of progress) | `knowledge/` |

## Model assignment

| Phase | Model tier | Rationale |
|---|---|---|
| Sweep | Sonnet; Opus for the conditions settled before a listing is opened | Search, data extraction, reading each listing, and the conditions its text settles. A condition settled before opening rests on a line or two, and a listing it removes is never read, so that judgement takes the stronger model; it costs little, since there is little to read. |
| Sweep, first reading | The model `score`'s `pre_reading` names, where it names one | The first reading of an opened listing (Reading a listing, step 3). It works on opened listings only, never on the results before opening. Whether to read first is the campaign's choice, since it pays only where the share of listings it removes is larger than its cost as a share of Sweep's reader's. |
| Investigate | Sonnet | Factual research on publishers. |
| Fit | Sonnet | Rubric application. The rubric does the intellectual heavy lifting; Sonnet applies it. |
| Target | A program | The shortlist is computed, and each listing is opened as it is handed on. The submission takes the tier of what prepares it. |
| Submit | Sonnet | Filling a form as the applicant would and recording the outcome. |

## Application areas

SIFTS applies to any domain where an external party publishes a need and invites submissions. The following are the domains where the structure holds cleanly — where the listing is a genuine published want, the applicant evaluates fit against a profile, and the submission requires preparation.

**Job listings.** The publisher is an employer. The listing is a job posting. The applicant profile is the record of a person's career and what they are looking for. The submission is a CV and the written answers that travel with it. The sources, columns and hand-over for this kind are in `knowledge/jobs.md`.

**Grant and funding calls.** The publisher is a funding body (government agency, foundation, research council). The listing is a call for proposals or expressions of interest. The applicant profile is an organisation capability statement or researcher CV. The submission is a grant proposal. What is weighed might be research alignment, funding amount, institutional prestige, and reporting burden.

**Conference CFPs.** The publisher is a conference organising committee. The listing is a call for papers, talks, or workshops. The applicant profile is a speaker or researcher profile. The submission is an abstract or a paper. What is weighed might be audience relevance, venue prestige, travel burden, and topic alignment.

**Tenders and RFPs.** The publisher is a procurement authority (government, corporation, NGO). The listing is a request for proposals or request for quotations. The applicant profile is a company capability statement. The submission is a tender. What is weighed might be contract value, strategic alignment, compliance burden, and competitive position.

**Programme admissions.** The publisher is an educational institution or professional body. The listing is an admission call (degree programme, fellowship, accelerator). The applicant profile is an applicant CV or portfolio. The submission is an application. What is weighed might be programme prestige, career trajectory value, financial terms, and location compatibility.

**Partnership calls.** The publisher is an organisation seeking collaborators (research consortia, industry alliances, joint ventures). The listing is a call for partners. The applicant profile is an organisation capability statement. The submission is a partnership proposal. What is weighed might be strategic alignment, resource commitment, network value, and governance compatibility.

**Bounties and open-source project calls.** The publisher is a project maintainer or sponsoring organisation. The listing is a bounty, a "help wanted" issue, or a call for contributors. The applicant profile is a developer portfolio or contribution history. The submission is a proposal or direct contribution. What is weighed might be technical alignment, compensation, project visibility, and learning value.
