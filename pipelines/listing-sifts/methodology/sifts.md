# SIFTS — evaluating listings and submitting to them

Version 0.1.1

This text is for whoever runs SIFTS: the jobs, the order of the work, and the rules the runner applies. The agents who do its jobs do not read it: each works from the input in its own folder under `confinement/`, and is given that and nothing else of the pipeline. Paths are from the pipeline's folder.

## What SIFTS is

SIFTS is a pipeline in five phases for evaluating published listings, choosing which to submit to, and sending the submissions. The name is an acronym:

- **S** — Sweep. Find listings at every source, record each with what its source shows, and read each one no condition has yet removed.
- **I** — Investigate. Research the publisher of each scorable listing: one that has been read and that no condition removed.
- **F** — Fit. Judge each scorable listing on two axes: its value to the applicant, and how well the applicant fits it.
- **T** — Target. Shortlist the listings to submit to from what Fit recorded, and hand each to the preparing of its submission.
- **S** — Submit. Send each prepared submission to its publisher, and record what came of it.

A listing is a published statement of need: someone has declared that they want something and invited submissions. A job posting, a grant call, a conference's call for papers, a government tender, a programme admission, a partnership call and an open-source bounty are all listings. SIFTS applies wherever more listings are published than the applicant can pursue, and each varies both in what it is worth to the applicant and in how well the applicant fits it.

This text holds what is true of every listing. What is true of every listing of one kind is in that kind's files: `knowledge/{kind}.md` describes such listings and where they are published, and `specs/{kind}.md` gives the columns a campaign of the kind adds to the registry and the values its core columns take. A kind with no spec of its own defines its columns in the campaign's configuration. What one applicant chose (the conditions, what is weighed, the sources) is in that configuration, in the campaign directory in the applicant's own files.

## The problem SIFTS solves

An applicant facing thousands of open listings cannot read all of them closely, and cannot rank what has not been read. Without structure, three failures follow. Premature filtering: the applicant skims titles and pursues a handful of familiar-looking listings, and a listing never recorded cannot be reconsidered when the applicant's standards change. Orphaned judgement: a listing is scored from its text, the listing closes, and the score can no longer be audited, or compared with the next listing from the same publisher. Uniform effort: every listing is fetched, researched and scored alike, although for most of them one stated fact (an amount, a place, a rule on who may apply) already shows that the applicant will not submit to it, and the work spent on those is taken from the listings that could be submitted to.

SIFTS answers the first by recording every listing found, whatever it shows; the second by making every judgement traceable to a listing file; and the third by its rule of work: a listing is worked on only while something about it is unsettled, and what settles it is written down, so that nothing is settled twice. Its two axes keep apart what a listing is worth to the applicant and how well the applicant fits it: one worth a great deal that asks for what the applicant does not have is a different proposition from one of middling worth that the applicant fits, and a single figure hides which is which.

## The jobs

| Job | Input | Model | Hands back |
|---|---|---|---|
| The search planner, for one source | `confinement/search-planner/` | Opus | the source's `searches`, written into the configuration as unconfirmed, and why each is there |
| The condition checker, in batches: on new finds' result lines; on listing descriptions, after a condition changed | `confinement/condition-checker/` | Opus on result lines; Sonnet on descriptions | a line for each listing: the condition that removes it, with the words it rests on, or none |
| The reader, in batches | `confinement/reader/` | Sonnet | a line for each listing: what the page is, what the listing shows, the condition its text settles, and which of the page's lines are the listing |
| The researcher, a listing or a few at a time | `confinement/researcher/` | Sonnet | a line for each listing: who its publisher is, what is known of it, and what that corrects |
| The scorer, a few listings at a time | `confinement/scorer/` | Sonnet | a line for each listing: a figure for each thing asked, with its reason |
| The fit judge, in batches | `confinement/fit-judge/` | Sonnet | a line for each listing: how far its subject is one the applicant has worked in and how well the applicant could carry out its role, each from 0 to 100, with the reason |
| The submitter, one listing at a time | `confinement/submitter/` | Sonnet | the attempt, recorded in the row, and an account of the form and of every answer given |

Each folder's `handed.md` lists what the job is given. Build the agent's input from that list, so that the agent reaches what is on it and nothing else of the pipeline or of the applicant's files. `bin/batches.py prepare` writes the input of every job but the search planner's (`specs/batches.md`): give the agent that file's path and nothing more. The scorer and the fit judge need no tool but reading and writing files, which is what the agent type `sifts-judge` has, where the session offers it. Each of these but the submitter writes a result file, and `bin/batches.py apply` writes the registry and the listing files from it. Every agent is a fresh one, of its job's model. A prompt's last line names the file the agent writes its result to: for a batch, the result file `prepare` names beside the input; for the planner, a path the runner gives under `data/`; for the submitter, its account of the listing's submission (Submit, below).

The models follow from the work. A condition settled before opening rests on a line or two, and a listing it removes is never read, so that judgement takes the stronger model; it costs little, since there is little to read. The scorer applies a rubric the configuration supplies with its anchors, which Sonnet does reliably; drawing a rubric up, or settling what it leaves ambiguous, is the applicant's work with the runner, not the scorer's. A search plan is made seldom, and decides what every later sweep can find.

In running the jobs:

- **Rows are drawn at random**, from all that wait or from those the runner names, but for the submitter's (Submit, below), so that two runs seldom meet on one row; work prepared for a row that changed meanwhile is dropped. A scorer judges its listings in the order drawn, since each score leans on those just given, and listings of one kind scored in a row lean together.
- **The scorer did not read.** Fit is never done by an agent that read or researched the listings it scores: one that did scores from what it remembers and did not write down, and one given only the listing file shows whether the file holds enough. The fit judge is a different agent again, and is not shown the stars.
- **A batch that does not come back** leaves its rows as they were, to be drawn again. A result file short of lines is applied for the lines it has; a batch that comes back short a second time is reported to the applicant.
- **The runner keeps** the plan, the applicant's choices, and what comes back as counts and file paths. Listings' texts, lists of rows and each batch's report stay with the agents and in files. Counts are taken from the registry once results are written back, not from the agents' replies.
- **No phase waits for another to finish:** a row is taken by the phase whose state it is in, so some listings are scored while others are still being read. The sources are worked side by side, each at the pace its site tolerates. Submit is the exception: submissions are sent one at a time, since a form may need the browser window in front.

## The programs

Each runs on Python with PyYAML, with the campaign directory as its first argument.

- `bin/registry.py` reads and changes the registry with SQL, and is the one way it is written. Each change restates the state the row had to be in, so a change that reaches no row means someone else has done the work, and what was prepared for that row is dropped.
- `bin/fetch.py search` makes a source's searches as the configuration lists them, and writes what each returned, with the search's report, under `data/`.
- `bin/enter.py match` matches what a search returned against the registry, and `bin/enter.py enter` enters the new finds (Sweep, below).
- `bin/fetch.py open` opens the rows waiting to be read, by the routes `resources/fetch/` gives for their sites, and saves each page, with the date it was saved, under `data/pages/`.
- `bin/batches.py prepare <job>` writes a job's input files, and `bin/batches.py apply <job> <result file>...` writes back what came of them (`specs/batches.md`).
- `bin/conditions.py` settles the conditions a recorded value decides, writing or clearing `removed_by`. Run it whenever values have been recorded and whenever a condition has changed.
- `bin/registry-check.py` checks the registry against the configuration and the registry format. Run it after every phase that writes to the registry; a new finding stops that phase's writing until it is understood.
- `bin/shortlist.py` prints the shortlist.
- `bin/transition.py` prints how many listings are in each state and how much of each state's work is ready: where a session that takes up a campaign begins. Given `readable` or `scorable`, it does that state's work: it opens the pages with `bin/fetch.py`, prepares each job's batches with `bin/batches.py`, calls an agent on each, and writes back what returns. Given `shortlisted`, it has the submissions written by the command the configuration gives. Given `submittable`, it lists what may be sent. Given `search`, which is no state and runs only when it is named, it takes Sweep's steps 1 to 4 for every source, or for the one `--source` names: it makes the searches, matches what they returned, has the condition checker check the result lines and enters the new finds, and lists the pairs matching could not settle for the runner to decide; it matches no searches file but those its own run wrote, so a file left by another run is matched by hand. A source searched the way a visitor would search it is still taken search by search, by hand. Given `report`, it counts the listings by what became of them and names them: the sent, the held by what kind of thing they wait for, the tried, the closed, and the ruled out with the condition or the row they repeat, from a time on with `--since`; for one id it prints the row's columns by name. With `--auto` it works every state the campaign lets run unattended, and with `--every` it goes on looking until it is stopped, so that a campaign's work needs no session. Its `--help` gives the rest.
- `bin/submission.py` records what happened to a listing's submission: sent, held, tried or closed, and what followed a sending; for a submission sent, it also writes the record of the sending at the head of the submitter's account. It adds a limit a form states to the limits file. Its `--help` gives the calls.

## The campaign directory

SIFTS works from a campaign directory in the applicant's own files, holding the configuration, the registry, the listing files and the limits file. `specs/working-folder.md` gives its layout and what the configuration holds, and `specs/campaign-schema.yaml` the configuration's keys. Every phase starts by reading the configuration.

Some of the configuration's entries bear on how the work is run and not on what is judged. `at_once` gives, for `readable`, `scorable` and `shortlisted`, how many agents work the state's listings at once (for `shortlisted`, how many submissions the command writes at once), and for `search` how many condition checkers check the new finds at once; `bin/transition.py` takes the number from there alone and reads it again on every pass, so that 0, or no entry, stops a state's work, or the search, for every session, with what is running left to finish. `repository`, where the campaign directory is kept in git, has `bin/transition.py` commit and push the record after each write-back, and `bin/submission.py` the row after each call, each commit opening with its `commit_prefix`. `submissions.written` says which file shows that a listing's submission is written, and `submissions.command` what writes one.

Where there is no campaign directory yet, the first act is to set one up, and the applicant is asked for the choices the configuration holds. A choice that could not be put to the applicant, because the applicant is away or because it only came up later, is made by whoever needs it, the runner or a job reporting it, and is written into the configuration and named under `unconfirmed`; until the applicant agrees or corrects it, every phase acts on it as on any other choice.

### The applicant profile

Each campaign has an applicant profile: a description of whoever submits, such as the record of a person's career and what they are looking for, an organisation's capability statement, or a researcher's or a speaker's profile. The conditions on the applicant are settled against it, Fit judges against it, and Submit answers from it where a form asks about the applicant. SIFTS does not prescribe its form. The configuration's `applicant_profile` gives its path, or the paths of the files that make it up. SIFTS reads from it what the applicant has done and what the applicant is looking for, takes neither a preference nor a past fact for a present one, and writes nothing to it.

Before writing a profile, look for a description of the applicant that already exists: reference data about the applicant that the runner's own instructions point to, a description the applicant already keeps, a record kept of the applicant for other work, or a profile that serves several campaigns. Each is named by its path and stays where it is, outside the campaign directory, and what it lacks is asked of the applicant rather than written into a second profile. Only where none exists is a profile written for this campaign alone, as `applicant-profile.md` in the campaign directory. One file may serve as the profile and as a record kept for other work; SIFTS leaves the rest of it alone.

## The registry and the states of a row

The registry, `registry.tsv`, has one row per listing: the core columns `specs/registry.md` gives, then the columns of the campaign's kind, so that every campaign of a kind has a registry of the same shape. How far a row has come is read from what it and its listing file hold, and no column states it:

| State | The listing | What is done with it next |
|---|---|---|
| Readable | no AI has read it | Sweep opens its page and reads it |
| Scorable | read, no condition removed it, and Fit is not through with it: it has no stars yet, or stars that meet the shortlist's conditions and no fit | Fit scores it, once Investigate has researched its publisher, and then judges its fit |
| Shortlisted | scored, its fit judged, and on the shortlist | its submission is written |
| Held | on the shortlist, and `submission` is `held` | what it waits for is settled, and its submission is written where it is not yet |
| Submittable | shortlisted, and its submission is written: the file the configuration's `submissions.written` names is there | its submission is sent |
| Submitted | `submission` is `sent` | nothing; the publisher's answer goes in `status` |
| Dismissed | `removed_by` is filled, and no AI has read it | nothing, unless the condition changes: then it is readable |
| Discarded | `removed_by` is filled, and it was read | nothing, unless the condition changes: then it is scorable, or, scored already, shortlisted or shelved |
| Shelved | scored, and not on the shortlist, its fit judged or its stars too low for that | nothing, unless the shortlist changes, which is computed anew each time |
| Closed | `submission` is `closed` | nothing |

Every listing is in one state: where two of these hold, `submission` `sent` is looked at first, then `removed_by`, then `submission` `closed`, then `held`. `lib/states.py` holds the predicate of each, `bin/transition.py` counts them, and `methodology/states.html` draws the ways between them. `route`, which the reader fills for every listing and nothing fills before, shows that an AI has read it.

A state is what is to be done with a listing next. A step inside that work is no state, though it leaves a file: a saved page, the research on a publisher. Work cut off inside a state is taken up from the start of that state, using the files that are there. What puts a row in its next state (`route`, `value`, `fit`) is written once the work is done, so that no row shows a state whose work is unfinished. Whoever takes a row looks at its state again just before starting on it.

## Listings and their identity

A listing is one published need, wherever it is seen. It is known by its publisher and the publisher's own identifier for it (a reference number, the address of its page at the publisher's) where any copy shows one, and otherwise by its publisher, title and place, compared as a reader would compare them and not letter by letter. The same listing at another address is not another listing, and one call published for several places under one identifier is one listing with several places. A listing the registry already holds gets no new row: its row gains the source that found it again, and any value that source newly shows, and where several sources found it, the publisher's own address is its `url`. `bin/enter.py` applies these rules where a program can (an address, a platform's identifier, a publisher with its title and place), and lists the pairs it cannot settle for the runner to decide by them.

Where two rows are later found to hold one listing, one of them stands and the other is a repeat of it, whose `removed_by` holds `same_listing`: a word of SIFTS's own, in no campaign's conditions, which no changed condition clears. The row whose submission was sent stands; where neither was sent, the one that is held; then the one whose submission is written; and otherwise the row entered first. The row that stands gains the repeat's sources and any value it lacks, as a listing the registry holds gains what a search finds of it. A row whose submission was sent is never removed, and a row that is closed or that a condition removed makes no other row a repeat. `bin/batches.py apply reader` rules so on each row as it is read, where the identifier its address, its `route` or the `Apply:` line of its page carries is another row's too, so that a repeat is found before it is scored; the repeat's notes and its listing file name the row that stands. `bin/registry-check.py` names the repeats already in the registry, and the runner removes each with `bin/submission.py … ruled` and `same_listing`, the note naming the row that stands, which gains the same way.

A page with no need behind it is not a listing; the kind's knowledge file says what such pages look like. It is not entered, and a row entered for one is taken out of the registry with any listing file it has.

## Conditions and the rule of work

A campaign's configuration makes two kinds of choice about listings. Some are what the applicant weighs in a listing, and what Fit judges of them ranks the listings (The two axes, below). A **condition** is something a listing has to meet for the applicant to submit to it at all, such as a figure no lower than the applicant would accept, or a rule on who may apply that the applicant meets. A listing that fails one is removed however it ranks, and the registry's `removed_by` holds that condition's `id`.

The configuration holds its conditions in three stages: `read`, what an opened listing has to meet before anyone reads it; `score`, what a listing has to meet to be researched and scored; and `shortlist`, what its stars and its fit have to meet. A `read` condition is checked by a program on the listing's text as opened, the whole of it, the publisher's own sections included. Its `text_holds_one_of` lists words, and the listing is removed unread where its text holds none of them. A word matches where no letter or digit of a script that separates words by spaces adjoins it. One with a capital letter in it matches only as written, and one in lower case in any case. A space in a listed phrase also matches a hyphen. A listing a `read` condition removes keeps its page as its listing description, the evidence for the condition.

Of each `score` condition, the configuration says what settles it. One with a `field` is settled by `bin/conditions.py` on the value the registry records in that column, compared with a figure or a list the condition gives, with no reading. The others are settled by reading: by the condition checker on what a source's results state, where that already shows the listing fails, and otherwise on the listing itself, by the reader.

The rule of work follows from this. Every phase records each value it meets, whether or not anything turns on it yet. A listing is worked on while a condition on it is unsettled; once it meets every `read` and `score` condition, it is researched and scored. The first condition that fails ends the work on the listing: `removed_by` names it, the values already found stay in their columns, and nothing further is sought, so the columns no condition needed may stay empty. Conditions are taken in the order of the work each costs: first the `score` conditions the source's results settle, by the program on a recorded value and by the condition checker on a plainly stated fact; then, once the listing is opened, the `read` conditions; then the `score` conditions the listing's own text settles; and research on the publisher only for a listing that stands after all of these. Before a listing is opened, a condition removes it only where the results state the fact the condition turns on and the listing plainly fails it. Where the results are silent, or leave room for doubt, the listing is opened and the condition settled on its text. A configuration may say that one of its conditions also removes a listing whose results are silent on it; unless it does, silence opens. What the applicant weighs settles nothing at this point, so a listing that looks likely to rank low is opened like any other. A value a condition needs that the listing leaves unstated is estimated by whoever reads it, with its basis in the listing file, and the condition is settled on the estimate.

What settles a condition is what the listing's publisher states. Many sources republish listings that others published, and a date, a place or a mark that the listing has closed which a copy sets beside the text is the copier's and may be wrong. A source is an original where whoever has the need, or someone acting for them, put the listing there; the configuration marks the sources that copy (`republishes`). A copy's title and text are read as the listing's own, and an amount it gives counts as the listing's, but a condition that turns on one of those other values stays open until the original is found. The original is looked for once the copy has been read and still stands, while its publisher is researched. A copy whose original cannot be found or opened is neither closed nor removed for that; it stands as a copy, and its listing file says so.

A `shortlist` condition, on a listing's `stars` or its `fit`, needs no mark in the registry: it is applied when the shortlist is computed. Its floor may itself follow from the other figure, so that a listing worth more to the applicant is kept at a lower fit.

Conditions change. When one does, `bin/conditions.py` is run again: a row whose recorded value now passes, or whose condition the configuration no longer holds, loses its `removed_by` and is taken up where its work stopped, and a row whose value now fails gains one, scored or not. A `read` condition, or a `score` condition that reading settles, when it is changed or added, is settled again for every row it could bear on, scored rows included (`bin/batches.py prepare condition-checker --again`): from the listing description where the listing file holds one, and, for a `score` condition, from the row's own columns where the row was removed unopened. Nothing is swept again, since every listing found was recorded, and nothing is read again that no changed condition bears on.

## What is recorded and what is computed

The registry records what was found and what was judged: what a listing states, and what Fit made of it. Whatever follows from those by a rule of the configuration is computed when someone looks, and is stored nowhere: a listing's stars, an amount converted to the unit it is compared in, the shortlist. An amount is recorded as the listing states it, in its own currency and per whatever unit it is stated for, and the programs convert it by the configuration's rates. So when the applicant changes a rule, the answer changes and no reading is done again. One mark is kept although it follows from recorded values: `removed_by`, where a recorded value settles the condition, because it is what stops work on a row; the program rewrites it when the condition, a rate or a unit changes. Only a change to what is judged, or to how, costs a reading.

## The two axes

### Value

Value is what a listing is worth to the applicant if it could be had. The configuration lists what the applicant weighs (`value.weighs`), each thing with the figures it can take and what each figure means; its schema says how that list may change. Fit judges a listing on each, and the registry's `value` field holds the judgements, separated by commas, in the configuration's order. Where the amount in a column decides the figure, the configuration names the column (`field`) and the least amount for each figure (`from`): nobody judges it, and it is computed whenever the stars are, so that a corrected amount moves the stars with no reading.

A listing's **stars** are computed from its `value` by the configuration's formula, and by plain addition where it states none. The formula is the applicant's: one applicant adds, another lets one judgement scale another, a third rescales the result to a range that reads well. The configuration may say what an empty place, or a column that holds no amount, counts as (`unscored`), so that a listing judged before the list grew still ranks; a listing that lacks a figure the formula needs has no stars. A retired place is left out of plain addition, and a formula stops naming it. Each listing file's Fit table pairs every figure with its name, so a list put out of order by mistake is put right from the listing files.

Families of things an applicant may weigh, for example: strategic value (access, knowledge, network position or influence that is scarce and transferable); economic value (pay, funding, a prize, a contract's worth); stepping-stone value (whether success opens a category of later opportunities now out of reach); effort compatibility (whether the work fits the applicant's capacity).

### The applicant's fit

Fit is how well the applicant fits a listing. It is judged in two figures from 0 to 100, on the listing's description against the applicant profile: `subject`, how far the listing's subject matter is something the applicant has worked in, and `role`, how well the applicant could carry out what the role has to do. The registry's `fit` field holds the two, separated by a comma, and the listing file their reason. What the record does not mention is judged by whether it is likely, or can reasonably be expected, of a person with such a profile.

A listing's fit is computed from the two: the square root of `subject` multiplied by `role`, so that neither makes up for the want of the other. They are asked for apart because a single figure marks a listing down as far for a title the applicant has not held as for a subject the applicant does not know.

A requirement the applicant does not meet lowers the fit and does not by itself remove the listing. It removes one only where a condition says so, and such a condition is settled before Fit, like any other.

### The two axes together

Stars answer "what is this worth to the applicant?", and fit "does the applicant know its subject, and could the applicant do its work?". The shortlist ranks by the one multiplied by the other, so that neither carries a listing that falls short on the other. They are kept apart so that the applicant can see which of the two a listing owes its place to, and so that a `shortlist` condition can bear on one alone.

## Shortlist

Which listings the applicant may submit to is computed from the registry; no phase marks it on a row. The shortlist is the listings that are not known to be closed, have stars and a fit, are removed by no condition and meet every `shortlist` condition, ranked by stars multiplied by fit, down to the number `shortlist` gives as its `size`, or all of them where it gives none.

What bears only on sending takes no listing off the shortlist: a hold, how many submissions a publisher accepts, or that one publisher has several listings on it. A kind whose publishers limit how many submissions one applicant may send them in a period keeps the limits in a file its spec names, one row per limit. The shortlist prints beside each listing how many submissions its party has been sent and how many more the limit takes now, for the applicant to choose by.

Because the shortlist is computed when someone looks, it follows every change: a new judgement, a listing that closed, a condition or a formula the applicant moved. The applicant changes what is shortlisted by changing the configuration, not by marking rows.

## The listing file

Each listing that is read gets a listing file, `listings/{id}.md` (`specs/listing-file.md`): the listing description, written when the listing is read; for a listing no condition removed, the source background, written by Investigate; and, once Fit runs, its judgements with their reasons. A listing a condition removed after it was opened keeps the description alone, which is the evidence for the condition; one removed unopened, on what its source's results showed, has no listing file. The listing description is the page as it was opened, cut to the lines that are the listing's own text, and the file's `fetched` date is the day that page was saved.

The listing file is the permanent evidence base. When a listing closes (its address answers 404, it is taken down), the listing file keeps everything that was known when the listing was read, so listing files are kept after their listings close.

## Sweep

Sweep finds every listing the applicant might submit to, records it with what its source shows, and reads each one no condition has yet removed, so that every listing found comes to be removed by a condition the registry names, found closed, or read and scorable. It leaves no listing out: a listing whose shown values already fail a condition is recorded like any other, with those values, because conditions change and a listing never recorded cannot be taken up again. It holds no listing back from being read for how it is likely to rank, and it does not research publishers, score listings or prepare submissions.

### The sources and their searches

The campaign's sources, and what is searched for at each, are meant together to reach every listing of the campaign's kind that the applicant would submit to, in every place the applicant would submit to one, as the applicant profile and the configuration describe them; the kind's knowledge file says where such listings are published. A kind of listing or a place no source reaches is a gap, and the runner fills it with a source of its own choosing, written into the configuration as unconfirmed. What is searched for at a source is no narrower than the configuration makes it: a narrowing added for convenience is a condition the applicant never gave.

How a source is searched is planned once and kept in the configuration as the source's `searches`, each search the parameters the source's search takes, so that every sweep makes the same searches. The search planner writes the plan where a source has none, and again where the last sweep's report shows a search cut short at its ceiling or bringing little that an earlier one had not.

Each search's report gives its parameters, how many listings it returned, how many of them the registry did not hold, how many an earlier search of the same sweep had already brought, and why it stopped: at the end of its list, at its page budget, past its window of dates, on a page that brought nothing new, at a failed fetch, or at the platform's ceiling. A search that stopped at the ceiling is reported as truncated, never as complete, and a list that ended by itself may still have missed listings.

### The order of a sweep

A sweep after the first goes over the same ground as the one before, and what it adds is whatever the registry does not yet hold, whenever it was posted, since an earlier sweep may have missed it. The listings posted since the sweep before are searched for and read first, from every source; the older listings it adds, the rows earlier sweeps left unread, and the rows a changed condition is to be settled again on wait until those are read, however long the slowest source takes. A source that keeps listings for a shorter time than the sweeps are apart needs sweeping more often than the others.

For each source:

1. **Search.** `bin/fetch.py search` makes the source's searches; before starting a run, look in `data/fetch.log` for one still alive (the program's docstring says how to tell), and name a run left going unattended, with how to stop it, in the last message of the session that started it. Where a source is searched the way a visitor would search it, steps 1 to 5 are taken search by search, so that what one search found is opened before the next search is made: a site that sees search after search with nothing opened may limit the visitor.
2. **Match.** `bin/enter.py match` matches what each search returned against the registry (Listings and their identity). A listing the registry holds gains the source and any value newly shown; the rest are new finds. The runner decides the pairs it could not settle.
3. **Check the result lines.** Where the configuration has `score` conditions that reading settles, the condition checker settles them on the new finds' result lines: `bin/batches.py prepare condition-checker --finds`, then a checker for each batch.
4. **Enter.** `bin/enter.py enter` enters each new find as a row, in one write with the `removed_by` the checker's line gives: an empty `id`, numbered in the campaign's format as the row is written, and every column the source's results show a value for. A find whose batch did not come back is not entered, and matching again finds it new; entering only after the check keeps a row the check removes from ever looking unread. A listing that reaches the applicant unsought, in the applicant's mail or passed on by a person, is entered the same way, with `source` saying how it came. Then `bin/conditions.py` settles the conditions the results' values decide.
5. **Open.** `bin/fetch.py open` opens each row waiting to be read at its publisher's address; before starting a run, look in `data/fetch.log` for one still alive, and name a run left going unattended, with how to stop it, in the last message of the session that started it. Where the source's results carried a listing's whole text, `bin/enter.py enter` saved that text as the row's page, and nothing is fetched. A listing a route shows closed gets `submission` = `closed`, with the time and the words. One no route opens is neither closed nor removed for that: it stands unread, with `notes_sweep` saying what was tried, and is tried again when another means of opening is to hand.
6. **Read.** `bin/batches.py prepare` settles the `read` conditions on each saved page by program. The reader reads the listings that pass (`prepare reader`, then `apply`). Then `bin/conditions.py` settles what the recorded values and estimates decide, and `bin/registry-check.py` checks the registry.

A row that already has a listing description, its work resumed after a condition changed, is settled from the description, and opened again only for what the description lacks.

### What a sweep reports

For each source: the searches made, each with its report; how many listings it found, how many of those the registry already held, how many a condition removed unopened, how many a `read` condition removed unread, how many were read, and how many of those are scorable; and the rows left unread, with the reason. A source few of whose listings stand after reading is being searched for the wrong thing, and the report says so, with what its listings fell on. A later sweep that finds several times as many listings as the registry held shows that the search has changed or that listings already held are going unrecognised; the runner finds out which, and tells the applicant, before what was found is read. A source most of whose finds are new shows that the registry holds a small part of what is published. Two sources searched independently of each other estimate how much is published: where they found A and B listings, C of them the same, about A × B ÷ C exist (capture–recapture).

## Investigate

Investigate gives each scorable listing the background Fit judges from: who its publisher is and what is known of it. Without it, a judgement cannot be audited or reproduced. A researcher takes each batch: it finds a copy's original first, researches the publisher, corrects the row, and settles again any condition a corrected value turns on. A publisher is not researched before its listing has met every `read` and `score` condition, and Investigate judges nothing.

A publisher is researched once and the research kept in `publishers.jsonl`. `prepare researcher`, run again as results come in, writes it into the file of each later listing of the same name and account. A copy, a listing of a publisher that acts for others and one on a new account go to a researcher, with what is held.

When the results are written back, run `bin/registry-check.py`. Other open listings of the same publisher that a researcher met are entered as Sweep enters any listing, and of two rows `apply` finds holding one listing, the runner removes the repeat as "Listings and their identity" says.

## Fit

Fit judges the two axes in two turns, each a pass over the rows by its own job, so that one can be judged again and the other left as it stands.

1. **Stars.** The scorer takes the rows not scored yet whose publisher has been researched (`prepare scorer`), and judges each from its listing file, the applicant profile and the configuration alone. Each batch goes to a fresh scorer that neither read nor researched its listings. A scorer gives a figure and a reason for each thing it is asked and computes nothing from them, since the stars and the `shortlist` conditions belong to the shortlist.
2. **Fit.** The fit judge takes the scored rows with no fit whose stars meet every `shortlist` condition that rests on them alone (`prepare fit-judge`), and judges each from its description and the applicant profile, without its stars. A row whose stars fall short is shelved with no fit, since none could put it on the shortlist. `--stars-from` draws from another number of stars for one run, such as a lower one while the stars are being judged again.

A listing found closed before Fit keeps its row and its listing file and stays unjudged; one that closes after keeps what Fit recorded. When the results are written back, run `bin/registry-check.py`.

A judgement stands while the scale, the guidance and the prompt it was made under stand. Something the applicant adds to weigh is an empty place in the `value` of every row judged before. Fit goes back to fill it (`prepare scorer --fill`) once the applicant has agreed, which the configuration shows by its absence from `unconfirmed`, and only for rows that could still be shortlisted on the judgements that stand. Going back reads the listing file again, so it is done once for everything agreed by then.

Where a scale, its guidance or a prompt is redrawn, the turn it belongs to is judged again once the applicant agrees to the change: `prepare` with `--redo` draws the rows judged already too, and `apply` with `--redo` puts the new judgements in place of the old. Its result files are given to one `apply`, so that the registry changes from the old figures to the new in one write and the shortlist never ranks some of each. A fit the redo did not reach is emptied through `bin/registry.py`. New stars do not call for a new fit: the rows they bring up to the `shortlist` conditions have none yet, and the next `prepare fit-judge` draws them. A changed formula, `from` or condition needs no going back.

## Target

Target computes the shortlist with `bin/shortlist.py`, which reads the registry and the configuration, and hands each listing on it to the preparing of its submission. The shortlist is what the applicant reads.

The first act of writing a submission is to open its listing again, with `bin/fetch.py check <id>`, and nobody opens it for that purpose earlier: what is handed on is the shortlist as it stands. The check fetches the page though one is saved, since a listing read from a page saved some time ago may have closed since. One found closed gets `submission` = `closed`, and the shortlist, computed again, gives its place to the next. Every listing on the shortlist that is open and has no submission yet is handed on, in the shortlist's order, and no other reason keeps one back. Its submission is prepared by the command the configuration gives as `submissions.command`, where it gives one: `bin/transition.py <campaign-directory> shortlisted` starts it, hands it the queue of those listings and the number to write at once, and keeps both current while it runs (`specs/working-folder.md`). Where the configuration gives none, note in `notes_target` what to emphasise from the applicant profile for this listing, and which of the applicant's existing materials to start from (a proposal template, an abstract) where the configuration says, under `other`, where they are kept.

A campaign directory may sit beside the files of what prepares the submissions, in one parent directory. SIFTS's files stay inside the campaign directory, and nothing kept for other work belongs there. What SIFTS offers to anything outside the directory, and what it takes, is this:

- **The applicant profile.** One file may serve as SIFTS's applicant profile and as a record kept of the applicant for other work; SIFTS reads from it and writes nothing to it.
- **The listing file** may be read from outside. Its listing description and source background are what was published and what research found. Its Fit section is SIFTS's own judgement of the listing against the applicant, and is not a source on the publisher. Only SIFTS writes the listing file.
- **The listing's id** is how anything outside the campaign directory refers to a listing.
- **The shortlist.** Anything outside the directory that needs to know which listings are to be submitted to runs `bin/shortlist.py`, and takes a listing from it as this section says.
- **Progress.** The registry row is the one record of a listing's progress. Submit records each attempt, and later progress, in that row.

## Submit

Submit sends each prepared submission to its publisher by the route the listing gives, and records what came of it. It takes the shortlist's rows whose `submission` is empty or `tried`, and whose submission is written; and the rows already submitted, for what their publishers have said since. A submitter is given one listing at a time. Every row taken is sent unless the listing has closed, a question goes to the applicant, the route needs an act the submitter cannot do, or the form asks for a piece of the submission that was not written. Submit does not alter the submission it sends, and does not choose which listings are submitted to.

`bin/batches.py prepare submitter --device <id>` draws the next listing to send and writes its submitter's input; the runner gives a submitter that file, and draws the one after it once the outcome is recorded. The device is the browser the submission is sent from, which the runner confirms beforehand. The draw takes the shortlist's order and passes over:

- a listing that is held;
- one whose party's limit takes no more now;
- one whose party the applicant sends to by hand (the configuration's `sending.by_hand`);
- one whose party has several ready, until the applicant has chosen among them, unless `sending.several_ready` says they are sent in order. The runner puts the choice with the shortlist's figures beside each, and records those not chosen as held for the applicant, since the draw would otherwise come to them next;
- one that repeats a listing another row holds, and one that looks like a listing sent, held or drawn already, by party, title and place where no identifier tells the two apart. The draw names those that look like another, for the runner to rule on;
- one with no file to attach;
- one that was `tried`, until the time its note opens with; one whose note gives no time comes after every other listing.

It says how many it passed over for each reason, and names them with `--passed`. `--ids` names the listing to send, whatever the order and the applicant's choice among a party's listings, and also where it looks like another. A hold, a limit, a party sent to by hand, and another row of the same listing already sent, held or drawn still keep it back. The listing's page is opened again as the input is written, and what it showed goes into the input. A listing that looks closed is drawn like any other, since the submitter settles that on the publisher's own page.

The input file is the mark that a listing was drawn, until an outcome is recorded. A listing drawn earlier with none is named at every draw, is not drawn again, and counts under its party's limit as if it was sent. The runner finds out whether it went, and records `sent` where it did and `released` where it did not.

Every question put to the applicant holds a submission back and takes the applicant's attention, and every answer given without the applicant goes out in the applicant's name. Where the line between the two falls is the applicant's choice, in the configuration's `sending.opinions` and `sending.forced_answers`, and the submitter holds back no more than they say. A question that goes to the applicant leaves the submission `held`, with the question and the judgements that sent it there, and the runner puts it to the applicant. Where the route needs something the submitter cannot do, the `sending` choices say who does it, and the submission is `held` until then. Anyone else who learns that a submission has to wait records the hold in the same way, before it is written or after. A hold says what kind of thing it waits for (`--for`), and its note opens with that kind: an account, a figure, the applicant, the browser, or something else. Whoever settles what it waited for releases it (`bin/submission.py … released`). A hold stops the sending alone: the listing keeps its place on the shortlist.

The submitter records each attempt with `bin/submission.py` as it ends: `sent` only where the publisher confirmed it, with the confirmation quoted, and `tried` where it did not go through and waits on nobody. Its account of the form, each question with the answer given and how it was reached, each agreement accepted and the publisher's confirmation, is the record of what went out in the applicant's name. It writes it where the configuration's `sending.records` says in the applicant's own files, and in `submissions/{id}/account.md` in the campaign directory where it says nothing; the registry's `notes_submission` keeps the confirmation quoted. The submitter writes the account before it records the attempt. `bin/submission.py` finds the file sent, the account and the `status` by itself: once the row is written, it puts at the head of the account the record of the sending, with the sha256 of the file sent and the last commit of the file `submissions.written` finds for the listing, the text the file sent is made from (`specs/working-folder.md`). A submission sent sets an empty `status` to the first stage of the kind's list, as the kind's spec names it. A limit on submissions that the form states, or refuses under, goes into the limits file (`bin/submission.py … limit`). What the publisher or the applicant does afterwards, a withdrawal included, updates `status` in the same row (`bin/submission.py … status`); the row stays `sent` with its time, so the sending still counts under the limit.

Where the configuration names a `repository`, each of these calls commits what it wrote, pushes it, and then says whether the remote holds it, since another session's commit may have carried it. After `sent` and `held` the program also names the rows that repeat the listing or look like it, for the runner to rule on before one of them is sent as well.
