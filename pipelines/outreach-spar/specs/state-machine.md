# SPAR Campaign State Machine

This document defines the file-based state machine that backs the SPAR Manager GUI. Both the **progress table** and the **transition manager** are derived views of the same underlying state — they are not separate scanning systems.

The implementation target is `lib/spar/state-1.0.tm`, a pure read-only library loaded by both `wish` (GUI) and `tclsh` (CLI).

## Architecture: two separate concerns

**State extraction** — reads filesystem and TSV, returns the current state of a contact. Pure, side-effect free. Called once per contact to build the campaign snapshot.

**Transition registry** — a data table mapping each state to the set of valid transitions. Consulted to enumerate eligible contacts per transition type, and to decide which dispatch action to invoke.

**Dispatch** — the proc or batch script that executes a transition. Called by the GUI when the user triggers a transition. Not part of `lib/spar/state-1.0.tm`.

### Design principle: independent deployability

Each state classification and each transition dispatch is independently deployable. Undefined parts produce zero results, not errors — they do not propagate failures to the rest of the system.

**State machine:** classifies contacts from whatever information is present in the filesystem and TSV. If a state's classification condition is not yet defined (e.g., PROFILE_STALE), the state machine never assigns that state — contacts that would have been in it remain in the previous defined state instead. T3/T4 then see zero tasks. That is correct behavior: the rest of the state machine continues working.

**Transition dispatch:** independently incomplete. A contact can be eligible (state machine says "dispatchable") while the dispatch for that transition is a stub returning an error or is not yet written. These are distinct reasons a transition cannot proceed:

- **Not eligible** — contact not in the required state. State machine decides this; contact does not appear as "dispatchable".
- **State undefined** — the state exists in the registry but its classification condition is not yet implemented. No contacts reach that state; the transition sees zero tasks.
- **Dispatch unavailable** — contact is eligible, but the dispatch is missing or incomplete. The transition manager shows the contact as dispatchable; the play button is disabled with a reason.

The transition table carries a `dispatch_status` per transition type. The state machine never reads this field.

---

## Design by Contract: pre/post validation around AI calls

Every AI invocation is wrapped in a **pre/post validation pair**, like a car-rental damage check: document the state before handing the keys over, document the state on return, attribute any new damage to the renter.

### The principle

Before dispatch launches a Claude session that mutates project state (roster TSV, profile files, approach files), the orchestration code runs the relevant validation. If validation fails, the AI call does not happen — the inputs were already broken, so no agent can be blamed and none should be charged tokens to work on bad data.

After the AI session returns, the *same* validation runs again. Any new failure is the agent's fault. The orchestrator can then resume the agent (`claude --resume`) with a specific message: "you broke X, fix it" — the agent cannot deny responsibility because the pre-check passed.

This is a pre/post-condition contract in the Design by Contract sense (Meyer, Eiffel). The contract holds an invariant: project state remains valid across each AI invocation. The orchestration layer enforces the contract; the validation library (`lib/spar/state-1.0.tm`) defines what "valid" means.

### Coding standard: `DbC-Pre` / `DbC-Post` markers

Every AI invocation site in the orchestration code carries a paired comment marker:

```tcl
# DbC-Pre: validate roster integrity before P-phase dispatch
set issues [spar::validate_roster $contacts]
if {[llength $issues] > 0} { ... refuse to dispatch ... }

# ... build prompt, launch claude session ...

# DbC-Post: re-validate after agent returns; agent-introduced issues blame the agent
set issues [spar::validate_roster [spar::classify_segment $segment_dir]]
if {[llength $issues] > 0} { ... resume agent with the diff ... }
```

**Rules:**

1. `DbC-Pre` and `DbC-Post` always appear in pairs. A `DbC-Pre` without a matching `DbC-Post` (or vice versa) is a defect — `grep -c DbC-Pre` and `grep -c DbC-Post` should return equal counts in the orchestration code.
2. The pair count equals the number of AI invocation sites, **not** the number of validation checks. A single `validate_campaign` call may run 10+ checks; that is one pre/post pair, not ten.
3. Markers live in **orchestration logic** (dispatch scripts, harness scripts), not in validation procs. The validation library does not know whether it is being called pre or post.
4. The two halves of a pair must call equivalent validation. Adding a check to the pre side without adding it to the post side breaks the contract — agent regressions slip through silently.
5. Failure handling differs: pre-failure refuses to start; post-failure resumes the agent with the diff for correction (see `spar::Harness` subclasses' `validate_and_correct` method, implemented by `spar::ApproachHarness` and `spar::ProfileHarness` in `lib/spar/harness-1.0.tm`).

### Where pairs live

| AI call | Orchestration site | Pre-check | Post-check |
|---|---|---|---|
| P-phase profile generation | `ProfileHarness` (`lib/spar/harness-1.0.tm`) | roster row well-formed (dispatcher-enforced) | `sanitise_roster_email` + `ProfileHarness::validate_and_correct` (`validate_profile` + resume-to-fix) |
| A-phase author draft | `ApproachHarness` author section | meta.env + roster row complete | draft markers extractable |
| A-phase challenger spar | `ApproachHarness` spar loop | profile + draft accessible | verdict marker extractable |
| A-phase author revision | `ApproachHarness` rev loop | challenger feedback present | draft + rationale markers extractable |
| A-phase assembly | `ApproachHarness` assembly | all logs present | `ApproachHarness::validate_and_correct` (`validate_approach` + resume-to-fix) |

Missing or unpaired markers should be tracked as data-integrity issues under #4.

---

## States

A contact's state is inferred from the presence and content of files in the segment directory and from fields in its roster TSV row. States are mutually exclusive and ordered.

| State | Condition |
|-------|-----------|
| `EXCLUDED` | Roster: `date_excluded` non-empty |
| `DISCOVERED` | Valid (not excluded), neither `segments/{segment}/{stem}.md` nor `campaigns/{campaign}/{stem}.yaml` exists. Blank `contact_name` is permitted — P §4.1 resolves it before the rest of profiling |
| `PROFILED` | Valid, file `segments/{segment}/{stem}.md` exists, not stale |
| `PROFILE_STALE` | Valid, profile is missing-but-needed (an `campaigns/{campaign}/{stem}.yaml` references it) OR profile exists with snapshot diverging from the roster — see §Staleness |
| `APPROACHED` | Profiled (fresh), file `campaigns/{campaign}/{stem}.yaml` exists, no final-round message with `actioned_date` set, profile_hash either matches or is absent |
| `APPROACH_STALE` | Profiled (fresh), `campaigns/{campaign}/{stem}.yaml` exists with a `profile_hash` that diverges from the current profile bytes (#63). T4 re-runs A. Routed to APPROACHED-equivalent only — SENT/REPLIED supersede so engaged contacts are never re-approached on hash mismatch alone |
| `SENT` | `campaigns/{campaign}/{stem}.yaml` exists, final round has at least one message with `actioned_date` non-null |
| `REPLIED` | `SENT`, and final round has a message with `replied_date` non-null, or a reply with `direction: received` |

Evaluation order: `EXCLUDED` is checked first. A contact that is `EXCLUDED` is never checked for any other state. States 2–7 are evaluated in order; the first match wins.

### Reassignment is a file move

Because the filesystem is the sole state — no index, no database, no `segment` field inside any roster row, profile, or approach file — a contact is reassigned between segments by moving its population files: the roster row and `segments/{segment}/{stem}.md` relocated to the destination segment. The approach file is campaign-keyed, so it does not move. The contact's pipeline state is re-derived from which files now exist, so a DISCOVERED contact moves one file (the roster row) and a profiled contact moves two; only the files that exist need to move.

The one constraint: a stem is unique within a segment, not globally, so a move checks that the destination does not already hold that stem (`classify_segment`'s `roster_duplicate_stem` is the post-move guard).

### Secondary properties

These are orthogonal to primary state. They filter eligibility for specific transitions and drive the channel-level columns in the progress table.

| Property | Condition |
|----------|-----------|
| `star≥3` | Roster: `star_rating` field parses to ≥ 3 |
| `has_email` | Roster: `email` field contains `@` |
| `has_linkedin` | Roster: `linkedin_url` non-empty |
| `has_facebook` | Roster: `facebook_url` non-empty |
| `has_phone_only` | Roster: `phone` non-empty AND no email, LinkedIn, or Facebook |
| `in_scope` | Roster contains a non-empty field for at least one channel named in the campaign's `primary_channel` / `secondary_channel` / `tertiary_channel` slots |
| `secondary_ready` | Campaign has `secondary_channel`; the approach file's final round contains a sent message for `primary_channel` (`actioned_date` non-null) with `actioned_date` ≥ `secondary_channel.wait_days` days ago; the `wait_condition` holds (e.g. `no_reply` requires `replied_date` null); the final round contains a pending message for `secondary_channel.channel` (`actioned_date` null) |
| `tertiary_ready` | Same as `secondary_ready`, one slot further along — gated on the secondary message rather than the primary |

### Channel properties of the approach (for APPROACHED/SENT contacts)

The approach YAML's final round can contain multiple messages across channels (e.g., one LinkedIn, one email, one phone), but **at most one `channel: email` message** — enforced by `validate_approach` (`too_many_final_emails`). Sequential email follow-ups belong in subsequent rounds; additional recipients belong in `cc`/`bcc`. These messages determine T6 and T8 eligibility.

| Property | Condition |
|----------|-----------|
| `email_sent` | Final round: message with `channel: email` and `actioned_date` non-null |
| `linkedin_sent` | Final round: message with `channel: linkedin` and `actioned_date` non-null |
| `any_sent` | Final round: any message with `actioned_date` non-null, any channel |
| `any_replied` | Final round: any message with `replied_date` non-null, or any reply with `direction: received`, whatever the channel |

### Staleness

`PROFILE_STALE` is raised in two situations:

1. **Snapshot divergence.** The profile's front-matter `dependent_data` snapshot diverges from the current roster row. The profile document captures, at generation time, the roster fields whose subsequent change should invalidate P's assessment; comparing the snapshot against the live roster row is the staleness test.
2. **Approach references a missing profile.** A `campaigns/{campaign}/{stem}.yaml` exists but the corresponding `segments/{segment}/{stem}.md` has been deleted. This is the missing-profile half of #63: re-profile is required (T3) before the approach can be re-considered. After T3 writes a fresh profile, the approach's stored `profile_hash` will mismatch the new bytes and the contact lands in `APPROACH_STALE` for T4.

**Snapshotted fields and divergence rules** (full spec in `confinement/profiler/procedure.md` §5.3):

- `contact_name`, `organisation`, `role` — any difference is staleness.
- `date_excluded` — **asymmetric**. Stale iff snapshot holds a date and current value is empty (contact was re-validated after exclusion). The reverse (empty → date) is not staleness — EXCLUDED state supersedes.

A profile missing its front matter, or with unparseable front matter, is classified as `PROFILED` at the file-existence level but `validate_profile` emits an error; it is not marked `PROFILE_STALE`. Staleness is about roster-vs-snapshot divergence (or missing-profile-with-approach), not file integrity. File integrity is T2/T4's `P(profile_path)` gate instead: such a contact shows as a blocked `invalid_profile` row until the profile is repaired.

`APPROACH_STALE` is raised when the approach's stored `profile_hash` diverges from the current profile file's sha256 (#63). The hash is recorded by the A harness at generation time and verified by `classify_contact`. Approaches without `profile_hash` (legacy or manually authored) are classified `APPROACHED` and never raise `APPROACH_STALE` — without a stored hash, the state machine cannot prove staleness. Once such an approach is re-run through A, the new file carries a hash and re-enters the staleness loop.

---

## Schema validation

`classify_segment` validates the roster schema before classifying any contacts. If the loaded roster lacks a `stem` column, `classify_segment` returns an error and halts — it does not silently produce wrong results.

```
Error: roster missing required column 'stem' — run schema migration before using spar::state
```

This is a hard failure, not a warning. Contact state is determined by file presence on disk (`segments/{segment}/{stem}.md`, `campaigns/{campaign}/{stem}.yaml`); without `stem` those paths cannot be constructed.

---

## Core function signature

Classification lives on `spar::State`, a TclOO class whose lifetime matches a unit of work. Each top-level entry point (CampaignModel, the CLI scripts, the harnesses) constructs one and threads it through to consumers. Per-instance method calls (rather than free procs) host the per-instance approach-summary cache that issue #84 lands.

```tcl
# classify_contact -- classify one contact's state.
#
# roster_row   dict with TSV fields (stem, contact_name, date_excluded,
#              star_rating, email, linkedin_url, facebook_url, phone, ...)
#              stem is required; classify_segment validates its presence
#              before calling this method.
# segment_dir  absolute path to the segment directory
#
# Returns a dict:
#   state         one of: EXCLUDED DISCOVERED PROFILED PROFILE_STALE
#                         APPROACHED APPROACH_STALE SENT REPLIED
#   profile_path  path to profile file, or empty string
#   approach_path path to approach YAML, or empty string
#   star          integer (0 if blank/unparseable)
#   has_email     bool
#   has_linkedin  bool
#   has_facebook  bool
#   has_phone_only bool
#   any_sent      bool  (meaningful only when state is APPROACHED/SENT/REPLIED)
#   email_sent    bool
#   linkedin_sent bool
#   any_replied   bool
#
oo::define spar::State method classify_contact {roster_row segment_dir} { ... }
```

A second method aggregates across all contacts in a segment:

```tcl
# classify_segment -- load roster and classify all contacts.
#
# Returns a list of dicts, one per roster row, each being the result of
# classify_contact plus the original roster_row.
#
oo::define spar::State method classify_segment {segment_dir} { ... }
```

---

## Progress table derivation

The progress counts (`spar::progress_counts`) are projections of `classify_segment` output, refined, across all active segments. There is no separate scanning step.

| Count | What it counts |
|-------|----------------|
| valid | not EXCLUDED |
| profiled | PROFILED or above |
| star3 | Valid and star≥3 |
| approachable | star≥3 holding a channel the campaign names |
| approached_star3 | APPROACHED or above, star≥3 |
| has_email, has_linkedin, has_facebook, has_phone_only | star≥3 with that channel property |
| sent | state SENT or REPLIED |
| replied | state REPLIED |
| channels | per channel the campaign names (every channel when none is named): `could` star≥3 holding it, `drafted` a final-round message on it, `sent` that message actioned, `replied` it drew a reply |

`spar-progress` prints the population counts and the per-channel funnel; the GUI's progress table prints the flat counts. The three channel lists behind the funnel (`drafted_channels`, `sent_channels`, `replied_channels`) are set by `refine_contact` from the final round's messages.

### Duplicate warnings

Derived from the same classified contacts:
- **Duplicate To:** same email address appears in two or more approach files' final-round email messages
- **Duplicate name:** same normalised name appears in two or more segments
- **Duplicate email:** same `email` roster field in two or more segments
- **Identical subject:** same subject line in two or more unsent approach files

---

## Transition manager derivation

The transition manager filters `classify_segment` output by eligibility condition.

T1–T4 are the cheap (no-parse) transitions; T5 is reserved for a future cheap addition; T6–T8 require an approach-YAML parse to evaluate eligibility. The split is exploited by the GUI loader (#82) to surface cheap rows before the parse pass completes.

| # | Label | Eligible contacts | Dispatch | Dispatch status |
|---|-------|-------------------|----------|-----------------|
| T0 | Seed → Sweep | not a contact row: one task per census source in `segments/<seg>.sweep.yaml` whose status base token is neither `exhausted` nor `unreachable`. No roster need exist | `spar-transition <campaign.yaml|segments/<name>> T0` (one discovery worker per source; the harness applies the returned rows to the roster, updates the source status, and merges the round record) | available |
| T1 | Sweep → Profile | state = DISCOVERED | `spar-transition <campaign.yaml|segments/<name>> T1` (runs §4.1 first if `contact_name` is blank, else §4.2+) | available |
| T2 | Profile → Approach | state = PROFILED, star≥3 | `spar-transition <campaign.yaml> T2` | available |
| T3 | Stale → Re-profile | state = PROFILE_STALE | `spar-transition <campaign.yaml|segments/<name>> T3` | available |
| T4 | Re-profile → Re-approach | state = APPROACH_STALE (profile_hash mismatch, #63) | `spar-transition <campaign.yaml> T4` | available |
| T6 | Approach → Send | state = APPROACHED or SENT; routed by the contact's own send channel (`final_auto_send_channel`, its final round's first message that is not a manual touch): email → has_email, not email_sent; linkedin → has_linkedin, not linkedin_sent; a channel with no send worker → blocked | `spar-transition <campaign.yaml> T6` (email: AWS SES, serial with --delay; linkedin: overseer POST /run, serial, overseer-paced) | available |
| T7 | Send → Reply | campaign-level: any sent approach without a reply on file | `spar-transition <campaign.yaml> T7` (one courier search of the campaign's reply folder; each inbound not from our own domains is placed by the address written to, then by the send's `message_id` in its References; placed replies are appended to the approach YAML, the rest reported for hand attribution) | available |
| T8 | LinkedIn → Email follow-up | linkedin_sent, not email_sent | LinkedIn checker | not-implemented |
| T9 | Secondary follow-up | `secondary_ready` | render script + manual marker | manual |
| T10 | Tertiary follow-up | `tertiary_ready` | render script + manual marker | manual |

Dispatch statuses:
- **available** — dispatch implemented and operational
- **manual** — the dispatch is not automated by design. The UI renders the script or content and exposes a "mark actioned" button that writes `actioned_date` on the message. Distinct from `not-implemented` (which means "should be automated but isn't yet")
- **not-implemented** — dispatch not yet written; UI shows the task list but disables the play button with a tooltip explaining why
- **blocked** — dispatch exists in principle but depends on a feature (e.g., PROFILE_STALE detection) that is not yet defined; treated as not-implemented until unblocked
- **n/a** — monitoring transition; no dispatch action exists by design

**T4 note:** Resolved as of #63. The approach records `profile_hash: sha256:<hex>` at generation time; `classify_contact` re-hashes the profile file and assigns `APPROACH_STALE` on mismatch. T4 picks those up and re-runs A. SENT/REPLIED supersede `APPROACH_STALE` so already-engaged contacts are never re-approached on hash mismatch alone.

### Task states per contact in the transition manager

T6 tasks carry the send channel that routed them (the `channel` key on the task dict from `spar::_task`); the GUI groups a mixed-channel band under one node per channel so a cohort dispatches with one click. Each contact in a transition has one of:
- `dispatchable` — all preconditions met, can be dispatched now
- `awaiting` — a self-resolving external dependency is outstanding (a clock or a third party); becomes `dispatchable` on its own, with a human-readable reason
- `blocked` — a data defect stops the row; an operator must fix it before it can move, with a human-readable reason
- `done` — transition already completed (shown when "Show completed" is enabled)

`blocked` reasons name a defect the operator must repair:
- T6 (contact's send channel is email): no email address → "No email address"
- T6 (contact's send channel is linkedin): no linkedin_url on the roster → "No linkedin_url"
- T6 (contact's send channel has no send worker, e.g. facebook): "no send worker for channel 'facebook'"
- any parse-TID: approach YAML fails structural validation → "invalid_approach_yaml: …"
- T2/T4: the profile A would draft from fails `validate_profile` with an error → "invalid_profile: …"

`awaiting` reasons name the dependency that will clear itself:
- T8: LinkedIn message sent, email not yet sent → "LinkedIn sent, awaiting acceptance before email follow-up". The reason carries no day count and nothing times the wait: every T8 row is awaiting until the email goes out, or blocked when its approach YAML fails validation

---

## State diagram

```
  seed pair (segments/<seg>.yaml + <seg>.sweep.yaml)
       │
      T0  one worker per unexhausted census source; rows land on the roster
       ▼
  DISCOVERED ──T1──▶ PROFILED ──T2──▶ APPROACHED ──T6──▶ SENT ──T7──▶ REPLIED
                         │                  │
                         ▼                  ▼
                   PROFILE_STALE       APPROACH_STALE ──T4──▶ APPROACHED (re-approached, #63)
                       │
                       ▼
                   T3 ──▶ PROFILED (re-written; downstream APPROACH_STALE follows
                                    via profile_hash mismatch on the next sweep)

  EXCLUDED — terminal; reached as an in-process outcome of S (sweep), P (profile),
             or A (approach) writing `date_excluded` on the roster row, per the rules
             in confinement/sweeper/procedure.md, confinement/profiler/procedure.md §§4.1/4.2/4.13/4.15, and
             confinement/author/procedure.md §4.0 step 2. There is no operator-initiated arrow.
             T7, T8, detect_duplicates skip EXCLUDED. T2 cannot reach EXCLUDED
             because its gate requires PROFILED.

  T0, T7 — the campaign-level transitions. Both front ends collect their tasks through
       the transition class's campaign_tasks (transitions/base.tcl) beside the per-contact
       eligible walk. T0's tasks are census sources, not contacts, so it is the only edge
       with no entry state. T7's task is the campaign's mailbox: one search places replies
       for every sent contact, and a reply may come from an address no contact carries.

  T8 — LinkedIn→Email cross-message transition within APPROACHED/SENT (same primary state).
  T9, T10 — secondary/tertiary follow-ups within APPROACHED/SENT. Readiness is wired:
       their transition class reports each contact dispatchable, awaiting or blocked
       from channel_readiness, and spar-transition's report lists them. Dispatch
       status is manual and ui_tree_row is 0, so neither front end runs them: the send
       path, and the render-script and mark-actioned surface in the inspector, are #174.
```

---

## Warnings catalog and cross-check with transition gates

The state machine has two classes of "something is wrong" signal: **transition gates** that block a T from firing until a precondition holds, and **warnings/errors** from validator procs that surface on every `spar-progress` run. The two classes should be aligned: anything severe enough to be a warning should either (a) correspond to a gate that prevents the trouble, or (b) be flagging a condition a gate cannot reach.

This section inventories both, and cross-checks them so misalignments surface.

### Transition gates (formal)

Each T has a state predicate plus zero or more secondary predicates that must all hold for `task_state: dispatchable`. Where the code takes a different branch (`task_state: awaiting` for a self-resolving dependency, `task_state: blocked` for a defect, each carrying a reason), that branch is noted. `A(path)` = `_approach_validation_error(path) == ""` (approach YAML validates). `P(path)` = the State's `profile_validation_error(contact) == ""` (no error-severity `validate_profile` issue; cached per path, re-validated when the file's mtime or size moves).

| T   | State                | Secondary predicates (all, for dispatchable)            | Awaiting / blocked branch                                      | Source            |
|-----|----------------------|---------------------------------------------------------|----------------------------------------------------------------|-------------------|
| T0  | (no contact state)   | sweep.yaml source status base token ∉ {exhausted, unreachable} | sweep.yaml unparseable → blocked, "sweep.yaml does not parse". Segment with no sweep.yaml → no rows (not seeded) | transitions/sweep.tcl |
| T1  | DISCOVERED           | —                                                       | —                                                              | lib/spar/state-1.0.tm |
| T2  | PROFILED             | approach-dispatch gate (contact_name, min_star, in_scope_channel, skip_excluded — `spar::_approach_dispatch_gate`, SSOT with T4; #56, #197) ∧ P(profile_path) | gate fails: row omitted. ¬P: blocked, "invalid_profile: …" | transitions/approach.tcl |
| T3  | PROFILE_STALE        | —                                                       | —                                                              | transitions/profile.tcl |
| T4  | APPROACH_STALE       | approach-dispatch gate (contact_name, min_star, in_scope_channel, skip_excluded — SSOT with T2) ∧ P(profile_path) | same as T2 | transitions/approach.tcl |
| T6  | APPROACHED ∨ SENT    | channel = `final_auto_send_channel`(contact): email → has_email ∧ ¬email_sent ∧ A(approach_path); linkedin → has_linkedin ∧ ¬linkedin_sent ∧ A(approach_path) [†] | ¬has_email: "No email address". ¬has_linkedin: "No linkedin_url". ¬A: "invalid_approach_yaml". channel not in `send_workers` and its message unactioned: blocked, "no send worker for channel '<channel>'". No channel (final round of manual touches only, e.g. phone-only, or no final message): row is omitted entirely | lib/spar/state-1.0.tm |
| T7  | campaign-level       | ∃ sent approach with no reply on file                    | One task under the `reply-check` stem; no per-contact row. An approach that fails validation is left unwritten by append_reply_to_yaml and named on stderr | transitions/check_replies.tcl |
| T8  | any ≠ EXCLUDED       | linkedin_sent ∧ ¬email_sent ∧ A(approach_path)          | ¬A: blocked, "invalid_approach_yaml: …". Otherwise always awaiting, "LinkedIn sent, awaiting acceptance before email follow-up" | transitions/linkedin_followup.tcl |
| T9  | APPROACHED ∨ SENT    | `secondary_ready` ∧ A(approach_path)                    | ¬A: blocked, "invalid_approach_yaml: …". Awaiting carries the `secondary_reason` from `channel_readiness`: "waiting until day N (currently day M since preceding send)", "preceding channel received a reply (no_reply condition failed)", "no '<ch>' message drafted in final round", "own '<ch>' message already sent", "preceding actioned_date unparseable". Primary unsent, no final round, no secondary slot, or no campaign dict → row omitted | transitions/manual_followup.tcl (readiness: `channel_readiness`, lib/spar/state-1.0.tm) |
| T10 | APPROACHED ∨ SENT    | `tertiary_ready` ∧ A(approach_path)                     | same shape as T9 on `tertiary_reason`, gated on the secondary message's actioned_date | transitions/manual_followup.tcl |

[†] T6 sends each contact's own primary touch: `final_auto_send_channel` reads the contact's final round and returns the channel of its first message that is not a manual touch (`spar::manual_touch_channels`: phone), so routing is per contact, not per campaign — an email-only contact in a linkedin-primary campaign dispatches by email (ses_send), a linkedin contact by linkedin_send. The channel → worker pairs are one map, `::spar::transitions::send_workers` (transitions/send_email.tcl), read by T6's eligibility and its row builder; a primary touch on a channel the map lacks blocks the contact rather than dropping it. The contact's secondary and tertiary channels belong to T9/T10 with wait_days/wait_condition (issue #174); T6 sends only the first.

T7's coverage is bounded by its two keys. A candidate is any message in the campaign's reply folder dated from the earliest final-round `actioned_date` whose sender is not on the sender's or the mailbox's domain. It is placed by the address the approach wrote to (the final round's email `to:`, or the roster email when the send went out on another channel), else by the `message_id` the send stored, looked for in the candidate's In-Reply-To and References (so a colleague answering an internal forward is placed). A candidate neither key places, such as a member writing in fresh, is reported on the run's log with its read command; the reader records it by editing the approach YAML (`replied_date` on the message, or a `replies` entry with `direction: received`), which resolves REPLIED on the next classification. A reply on another channel is recorded the same way. Sends stamped before the id was stored carry no `message_id`, and the orchestration log's DONE line holds the id to backfill.

**Conditions no T-gate checks** (relevant for the cross-check below):

- `contact_name` quality — T1 has no placeholder check, by design: P §4.1 accepts placeholder rows as input and resolves the name, so a DISCOVERED row with `contact_name="Unknown"` dispatching P is the intended path and `roster_placeholder_name` is an audit signal, not a missed gate.

### Warnings catalog

Grouped by validator proc; all live in `lib/spar/state-1.0.tm`.

#### `validate_roster` (per-segment roster quality)

| Code                            | Sev     | Trigger                                               | Skipped states      |
|---------------------------------|---------|-------------------------------------------------------|---------------------|
| roster_empty_stem               | error   | `stem == ""`                                          | —                   |
| roster_duplicate_stem           | error   | stem repeats within segment                           | —                   |
| roster_extra_fields             | warning | TSV row has extra columns                             | —                   |
| roster_placeholder_name         | warning | contact_name empty or in {unknown,n/a,tbd,placeholder}| EXCLUDED            |
| roster_duplicate_name_org       | error   | (name,org) pair repeats in segment (case_1, issue #5) | EXCLUDED            |
| roster_shared_inbox_collision   | error   | same email at same org, different names (case_2)      | EXCLUDED            |
| roster_personal_email_reused    | warning | same email, same name, different orgs (case_3)        | EXCLUDED            |
| roster_no_channel               | warning | ¬has_email ∧ ¬has_linkedin ∧ ¬has_facebook ∧ phone="" | EXCLUDED            |
| roster_no_sweep_iteration       | warning | sweep_iteration empty                                 | EXCLUDED            |
| roster_zero_star_no_invalid     | warning | star=0 ∧ date_excluded empty                          | EXCLUDED            |

#### `validate_campaign` (cross-file campaign checks)

| Code                    | Sev     | Trigger                                    | Skipped states      |
|-------------------------|---------|--------------------------------------------|---------------------|
| merged_contact_name     | warning | contact_name contains ` & `                | EXCLUDED            |
| masked_email            | error   | roster email contains `*`                  | EXCLUDED            |
| orphan_profile          | warning | profile file stem not in roster            | —                   |
| orphan_approach         | warning | approach file stem not in roster           | —                   |

#### `validate_approach` (per approach YAML, only when file exists)

Codes: `invalid_yaml`, `unknown_key_<level>`, `wrong_level`, `missing_decisions`, `missing_rounds`, `no_final_round`, `draft_missing_number`, `review_missing_number`, `email_missing_content`, `placeholder_to`, `email_desync`, `profile_hash_mismatch`, `profile_hash_misplaced`. All errors except the `*_missing_number`, `email_missing_content`, `email_desync` warnings. `profile_hash_mismatch` (issue #63) fires when the approach's stored hash differs from the current profile file's sha256 — the profile was rebuilt or edited after the approach was drafted and the approach must be regenerated. `profile_hash_misplaced` fires when `profile_hash` is set but is not the first line of the file; the position discipline reserves a fast-classify path that can read just line 1 to detect staleness without parsing the YAML.

#### `validate_profile` (per profile file, only when file exists)

Codes: `invalid_front_matter`, `unknown_key_<level>`, `wrong_level`, `missing_<key>` (×4 required root keys), `invalid_yield`, `invalid_star_rating`, `engagement_leak` (a warmth line, a prior-correspondence heading, a "no prior contact" claim, or angle content in the profile, none of which a campaign-independent profile may hold; the contact's dated conduct is not a leak), `profile_unreachable_without_exclusion`, `stale_<field>` (×3 warnings), `stale_date_excluded` (warning).

#### `detect_duplicates` (cross-segment; skips EXCLUDED)

| Code              | Sev     | Trigger                                                          |
|-------------------|---------|------------------------------------------------------------------|
| duplicate_to      | warning | same to-address in ≥2 approach files                             |
| duplicate_name    | warning | same normalised name in ≥2 segments                              |
| duplicate_email   | warning | same roster email in ≥2 segments                                 |
| identical_subject | warning | same subject line in ≥2 unsent approach files                    |

### Cross-check: warnings vs downstream gates

Categories (applied in the rightmost column):

- **REAL** — catches a lifecycle violation no T-gate catches. Keep.
- **MISALIGNED** — fires in states where the condition is pending work, not trouble. Either narrow the skip list, or move the check into a downstream T-gate.
- **OBSOLETE** — superseded by later spec changes. Delete.
- **GAP** — condition is genuine but the check belongs in a T-gate, not a post-hoc warning. Move.
- **AUDIT / WORK-HYGIENE / SCHEMA-DRIFT** — operator-signal, not transition-trouble. Keep at warning severity.
- **TROUBLE** — would cause a bad outgoing action if ignored. Keep or turn into a T-gate block.
- **HARD** — error severity; halts.
- **REDUNDANT** — another gate catches the same condition. Safe to delete but harmless.

| Code                            | States where it currently fires         | Catching T-gate                 | Category         |
|---------------------------------|-----------------------------------------|---------------------------------|------------------|
| roster_empty_stem               | all                                     | schema pre-check (column-level) | HARD             |
| roster_duplicate_stem           | all                                     | —                               | HARD             |
| roster_extra_fields             | all                                     | —                               | SCHEMA-DRIFT     |
| roster_placeholder_name         | DISCOVERED → REPLIED                    | none; T1 dispatches P §4.1 name resolution by design | AUDIT |
| roster_duplicate_name_org       | DISCOVERED → REPLIED                    | P-harness validate_and_correct  | TROUBLE (case_1) |
| roster_shared_inbox_collision   | DISCOVERED → REPLIED                    | P-harness validate_and_correct  | TROUBLE (case_2) |
| roster_personal_email_reused    | DISCOVERED → REPLIED                    | —                               | AUDIT (case_3)   |
| roster_no_channel               | DISCOVERED → REPLIED                    | T2/T4 in_scope_channel (#56); P §4.15 keeps such a row, unprofiled; fires until a channel is found | AUDIT |
| roster_no_sweep_iteration       | DISCOVERED → REPLIED                    | —                               | AUDIT            |
| roster_zero_star_no_invalid     | DISCOVERED → REPLIED                    | —                               | REAL (enforces `specs/roster.md` checklist 6: star 0 requires date_excluded) |
| merged_contact_name             | DISCOVERED → REPLIED                    | —                               | WORK-HYGIENE     |
| masked_email                    | DISCOVERED → REPLIED                    | T6: has_email excludes masked   | REDUNDANT        |
| orphan_profile                  | n/a (file-scan)                         | —                               | AUDIT            |
| orphan_approach                 | n/a (file-scan)                         | —                               | AUDIT            |
| duplicate_to                    | APPROACHED, SENT                        | —                               | TROUBLE          |
| duplicate_email / duplicate_name| all non-EXCLUDED                        | —                               | TROUBLE or AUDIT |
| identical_subject               | APPROACHED (unsent)                     | —                               | WORK-HYGIENE     |

---

## Testing

Tests live in `bin/test/`, one file per module (`test-state.tcl`, `test-validate-approach.tcl`, …). `test/run.tcl` dispatches them in parallel via tpool; `SPAR_TEST_JOBS=1` forces serial. Unit tests build minimal fixtures, call `classify_contact` with a synthetic roster row and a temporary directory, and assert the returned dict; filesystem-touching cases use `file tempfile` or the committed minimal files under `test/fixtures/`. Coverage spans primary state classification, approach-state derivation from the YAML's final round, secondary properties, progress-table aggregation (`classify_segment`), transition eligibility including the `awaiting`/`blocked` branches, and cross-segment duplicate detection.
