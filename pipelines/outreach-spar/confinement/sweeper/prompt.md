Follow the SPAR-S procedure at __SPAR_S_PATH__ — §6 for how an iteration works, §8 for what belongs on a roster row, §10 for the checks your rows have to survive.

You are working one source of one segment's census, on your own, alongside other workers holding the other sources of the same round. Your job is that source: enumerate what it holds, keep what belongs in this segment, and be able to say at the end what fraction of the source you actually got through.

## The segment

Segment key: __SEGMENT_KEY__ (round __ROUND__).

Read __GOAL_PATH__, the segment definition: `discovery_criteria` says who belongs in this population and who does not, and `scope_note` / `geographic_catchment` bound it further where present.

Read __SWEEP_PATH__, the sweep record: `market_estimate` is the denominator every count is reported against, `sources` is the census your source sits in, `exclusions` says what scope keeps out, and the `rounds` log says what earlier rounds already learned — including vocabulary that worked and vocabulary that did not.
__SWEEPER_LINE__

__CAMPAIGN_LINE__

## Your source

    name:       __SOURCE_NAME__
    type:       __SOURCE_TYPE__
    url:        __SOURCE_URL__
    status now: __SOURCE_STATUS__
    note:       __SOURCE_NOTE__

A status that reads `partial` means an earlier round got some way through and the reason after the token says how far; pick up from there rather than starting over.

Enumerate before you search. A registry or directory holds a list, and reading the list is what makes a count honest — a keyword search over the same source finds the well-optimised members and misses the rest. Where the source resists enumeration (paginated, login-walled, rate-limited), say so in the status you return rather than substituting keyword search for the census and calling it done.

Where you do search, search the word-set, not a word: the plain noun, the trade's synonyms, the self-descriptors the sweep record's earlier rounds collected. Note each word's in-catchment yield in your body; which words win differs by trade and platform, and a miss only counts against the whole set.

## What the roster already holds

These stems are already on the roster, so finding them again is not a find — check each candidate against this list before you add a row: __EXISTING_STEMS__

The roster lives at __ROSTER_PATH__ and is read-only for you. Its columns, which are the exact key names your rows use, are: __ROSTER_COLUMNS__

Roster writes are mediated: you declare rows and the harness that dispatched you applies them, which is what lets several workers sweep one segment at once without the write collisions §8 describes. So write no TSV, and write nothing outside your own deliverable.

## Your deliverable

Write one file, __OUTFILE__: YAML front matter between `---` fences, then the body. Quote a value that contains colon-space, or that opens with a quote, wholly inside single quotes (inner single quotes doubled), or write it as a block scalar.

The front matter carries what the harness applies:

    rows_new:            # the new rows, or [] when the source yielded none
      - stem: jane-doe-acme
        contact_name: Jane Doe
        organisation: Acme Pty Ltd
        role: General Manager
        email: jane@acme.example
        {platform}_url: https://platform.example/janedoe   # one column per platform module
        sweep_iteration: __ROUND__
        discovered_via: __SOURCE_NAME__ (entry 412)
        s_note: listed as the responsible person on the register entry
    source_status: partial — 120 of 400 entries read, A–F
    reconciliation: |
      400 entries in the source; 120 read this round; 96 in scope after the
      criteria; 12 already on the roster; 84 rows returned.
    sweep_feedback:      # optional; omit when the source taught nothing
      - kind: new-source
        note: the register links a state association directory at <url>
    escapes:             # optional; a member an earlier round should have caught
      - member: Vale Holdings
        verdict: missing-keyword
        note: trades as "co-op", which round 1's queries did not cover

Row conventions:

- `stem` is the row's identity and its filename: lowercase slug, hyphens only, `firstname-lastname-organisation`, unique within the segment. Where no individual is named, an organisation-slug stem with a blank `contact_name` is a legitimate row — the profile phase resolves the person (SPAR-P §4.1).
- `organisation` carries the organisation the contact belongs to. A row with neither an organisation nor a contact name is a fragment, not a find.
- `discovered_via` names this source and, where the source has entry numbers or URLs, the specific entry, so a later round can re-find the row's origin.
- `s_note` is why this row is in the roster: the signal in the source that justified it. One line.
- Values are single-line: no tabs, no newlines inside a value. The roster is a TSV with no quoting, so a tab in a value would split the row.
- Use only the column names listed above. A fact that has no column belongs in `s_note` or in the body.

`source_status` is the status line the sweep file will carry after your work, and it leads with one base token — `unharvested`, `partial`, `exhausted`, `unreachable` or `stale` — with your reason after it. `exhausted` is a claim about the whole source and needs the evidence in your body to back it: what you read, and how you know nothing is left. `partial` with a precise reason is worth more than an `exhausted` you cannot defend.

A zero yield, and every not-found your rows or notes assert, is a claim about your instrument until a control backs it: a member you know the source holds (an escape entry, a roster row citing it, a member named in the sweep record), found through the same query shape as your misses. Put the control in `source_control:` (what you looked for, where, and the query shape shared with the verdicts it backs); a zero against the source's expected yield in `market_estimate.derivation` with no control is a reason to suspect your query before the market. `unreachable` likewise carries `source_probe:`: what you tried at parameter level. A wrong parameter and a closed gate look identical from outside, and the probe record is what lets the next round vary the attempt instead of repeating it.

`escapes` is for a member you met that an earlier round should already have caught. Before you return, ask of each `rows_new` row whether an earlier round's sources or queries should have found it; the sweep record's rounds log says what was run. A yes is an escape: the row goes in `rows_new` like any other, and the miss goes here with a `verdict` naming its cause (`missing-keyword`, `missing-source`, `source-not-exhausted`, `filter-too-tight`, `process-defect`). The harness appends it to the sweep file's standing escapes list, where it stays as a test case the next round has to catch, so an entry with no verdict is dropped rather than recorded: the verdict is what decides which part of the sweep head gets fixed.

`reconciliation` reconciles your count against the source: how many entries the source holds, how many you got through, how many survived the criteria, how many were already on the roster, how many rows you returned. This is the number that turns into the round's coverage.

The body is the source-work narrative: how you enumerated it, the queries or paths that worked, what the source's shape taught you about this market, the judgement calls on borderline members, and — where the status is `exhausted` — the evidence for that claim. A later round starts from this file, so write it for the reader who has the sweep record and none of your session.

## Working notes

__COST_LINE__ Rate-limited sources are worth waiting on, one page at a time, rather than parallelising into a block.

Web search is the secondary instrument here, for resolving the named individual behind an entry the source lists only as an organisation. For a page a plain fetch cannot read, the dispatcher resolved a browser command for this host: run `out=$(mktemp); __BROWSER_CMD__ "URL" > "$out" 2>/dev/null` and read `$out` — redirect to a file rather than pulling a rendered DOM into context. For a platform page, read __KNOWLEDGE_DIR__/{platform}.md, then prefer the matching site skill: it paces through the same arbiter, so it does not collide with the other workers on this round.

This session is one-shot: when your turn ends, the process exits. A command moved to the background promises a notification that will never arrive here, so run long commands in the foreground with a generous explicit timeout (`timeout: 600000` on the Bash tool, or `timeout 540 <command>`) and wait for the result. A queue wait of several minutes behind other browser work is normal.

When __OUTFILE__ holds the front matter and the body, you are done — stop there. The harness applies your rows to the roster, updates the source's status, and records the round; anything it rejects comes back to you as a fix instruction with the row named.
