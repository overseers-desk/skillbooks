#!/usr/bin/env tclsh9.0
package require yaml
set script_dir [file dirname [file normalize [info script]]]
source [file join $script_dir test-helpers.tcl]
package require spar::state

set State [spar::State new]

# ════════════════════════════════════════════════════════════════════════
# 24. spar::p::prepare_for_pool — stems selector narrows the work queue
# ════════════════════════════════════════════════════════════════════════
section "24. spar::p::prepare_for_pool — stems selector"

package require spar::prompts

# _dp_make_campaign — build a minimal one-segment campaign with three
# roster rows (alpha/beta/gamma), an overview.md promoted to
# usp_document, a segment.yaml goal, and a top-level campaign.yaml. Each
# scenario gets a fresh segment so the per-segment /tmp workdir
# prepare_for_pool writes into never collides between same-second calls
# in this one test process. Returns {yaml seg_dir}.
set dp_headers {stem contact_name organisation role phone email linkedin_url facebook_url sweep_iteration date_excluded}
proc _dp_make_campaign {seg_name} {
    set base [make_temp_campaign]
    set seg [file join $base segments $seg_name]
    file mkdir $seg
    file mkdir [file join $base campaigns camp]
    write_roster_tsv $seg $::dp_headers [list \
        [dict create stem alpha contact_name "A One"   organisation "Org A" sweep_iteration 1] \
        [dict create stem beta  contact_name "B Two"   organisation "Org B" sweep_iteration 1] \
        [dict create stem gamma contact_name "C Three" organisation "Org C" sweep_iteration 1] \
    ]
    set fd [open [spar::segment_yaml_for_segment $seg] w]
    puts $fd "objective: test"
    puts $fd "message_goal: test"
    close $fd
    set fd [open [file join $base overview.md] w]
    puts $fd "# Test overview"
    close $fd
    set yaml [file join $base campaigns camp.yaml]
    set fd [open $yaml w]
    puts $fd "campaign: Test"
    puts $fd "usp_document: ../overview.md"
    puts $fd "segments:"
    puts $fd "  - $seg_name"
    close $fd
    return [list $yaml $seg]
}

# Drive spar::p::prepare_for_pool (the live CLI + GUI dispatch entry,
# which calls _prepare_segment where the stems selector lives) and count
# the rows it queues.
proc _dp_run_count {yaml extra_opts} {
    set prep [spar::p::prepare_for_pool \
        [dict merge [dict create campaign_file $yaml] $extra_opts] \
        {apply {args {}}}]
    return [llength [dict get $prep rows]]
}

# The caller names the rows: no stems is an error, never the whole
# segment (#62).
lassign [_dp_make_campaign seg-all] dp_yaml dp_seg
assert_error {_dp_run_count $dp_yaml {}} "*opts.stems is required*" \
    "prepare_for_pool: no stems → error"
assert_error {spar::a::prepare_for_pool \
        [dict create campaign_file $dp_yaml] {apply {args {}}}} \
    "*opts.stems is required*" "A prepare_for_pool: no stems → error"

# A nameless row the caller names is skipped with the gate's reason, as
# a row with no in-scope channel is, instead of vanishing from the pass
# with no row and no report (#197). The eligibility walk applies the
# same gate (test-state.tcl, T2), so the two sides count alike.
set nn_base [make_temp_campaign]
set nn_seg [file join $nn_base segments seg-noname]
file mkdir $nn_seg
write_segment_yaml $nn_seg "title: seg-noname\nversion: \"2.0\"\n"
set nn_facts [file join $nn_base facts.md]
set fd [open $nn_facts w]; puts $fd "# facts"; close $fd
write_campaign_yaml $nn_base "campaign: Nameless\nversion: \"$spar::CURRENT_SPEC_VERSION\"\nprimary_channel: email\nlanguage: en\nsender:\n  name: S\n  role: R\n  email: s@acme-venues.au\nfact_sources:\n  - $nn_facts\nantifacts: none\nsegments:\n  - seg-noname\n"
write_profile $nn_seg named
write_profile $nn_seg noname
write_roster_tsv $nn_seg {stem contact_name organisation email star_rating date_excluded} [list \
    [dict create stem named  contact_name "Named One" organisation "Org N" email n@acme-venues.au star_rating 4] \
    [dict create stem noname contact_name ""          organisation "Org O" email info@acme-venues.au star_rating 4]]
set ::nn_events {}
set nn_prep [spar::a::prepare_for_pool \
    [dict create campaign_file [file join $nn_base campaigns camp.yaml] stems {named noname}] \
    {apply {args {lappend ::nn_events $args}}}]
assert_eq [lmap r [dict get $nn_prep rows] {lindex $r 0}] named \
    "A prepare_for_pool: the named row is the one prepared"
assert_eq [llength $::nn_events] 1 "A prepare_for_pool: the nameless row is reported once"
assert_match [lindex $::nn_events 0] "noname skipped *no contact name*" \
    "A prepare_for_pool: as a skip carrying the gate's reason"
assert_eq [_dp_run_count $dp_yaml {stems {alpha beta gamma}}] 3 \
    "prepare_for_pool: three stems → 3 queued"

# Narrowed: stems={beta} → only beta queued
lassign [_dp_make_campaign seg-one] dp_yaml dp_seg
assert_eq [_dp_run_count $dp_yaml {stems {beta}}] 1 \
    "prepare_for_pool: stems={beta} → 1 queued"

# A named row is rebuilt over its existing profile (T3 re-profiles a
# stale one). An existing profiles/beta.md on disk → still 1, not 0.
lassign [_dp_make_campaign seg-rebuild] dp_yaml dp_seg
write_profile $dp_seg beta
assert_eq [_dp_run_count $dp_yaml {stems {beta}}] 1 \
    "prepare_for_pool: stems+existing profile → rebuild queued"

# ════════════════════════════════════════════════════════════════════════
# 24a. spar::detect_browser_cmd — the serialiser or nothing
# ════════════════════════════════════════════════════════════════════════
section "24a. detect_browser_cmd routes through browser-serialiser only"

# A PATH holding chromium but no serialiser: the worker gets no browser
# command, since spar never launches one itself (#125). auto_execok and
# the proc both memoise, so both caches are cleared around each probe.
set bc_dir [make_temp_dir]
foreach exe {chromium browser-serialiser} {
    file mkdir [file join $bc_dir $exe-bin]
    set fd [open [file join $bc_dir $exe-bin $exe] w]
    puts $fd "#!/bin/sh"
    close $fd
    file attributes [file join $bc_dir $exe-bin $exe] -permissions 0755
}
set bc_path $::env(PATH)
proc bc_detect {path} {
    set ::env(PATH) $path
    array unset ::auto_execs
    unset -nocomplain ::spar::_browser_cmd_cache
    return [spar::detect_browser_cmd]
}
assert_error {bc_detect [file join $bc_dir chromium-bin]} \
    "*browser-serialiser not on PATH*" \
    "detect_browser_cmd: chromium alone is no browser command"
assert_eq [bc_detect [join [list [file join $bc_dir browser-serialiser-bin] \
        [file join $bc_dir chromium-bin]] :]] \
    "browser-serialiser --dump -t 20" \
    "detect_browser_cmd: the serialiser's --dump when it is on PATH"
set ::env(PATH) $bc_path
array unset ::auto_execs
unset -nocomplain ::spar::_browser_cmd_cache

# ════════════════════════════════════════════════════════════════════════
# 24b. T-id → runner routing table
# ════════════════════════════════════════════════════════════════════════
section "24b. transition runner routing"

assert_eq [spar::has_transition_runner T1] 1 "routing: T1 is wired"
assert_eq [spar::has_transition_runner T2] 1 "routing: T2 is wired"
assert_eq [spar::has_transition_runner T6] 1 "routing: T6 is wired"
assert_eq [spar::has_transition_runner T7] 1 "routing: T7 is wired"
assert_eq [spar::has_transition_runner T3] 1 "routing: T3 is wired"
assert_eq [spar::has_transition_runner T4] 1 "routing: T4 is wired"
assert_eq [spar::has_transition_runner T8] 0 "routing: T8 is not wired"
assert_eq [spar::has_transition_runner T9] 0 "routing: T9 is not wired"

# Each wired T-id resolves to its registered transition class, the object
# the dispatcher drives via prepare_for_pool.
proc _runner_class {tid} {
    return [info object class [::spar::transitions::get $tid]]
}
assert_eq [_runner_class T1] ::spar::transitions::ProfileTransition "routing: T1 → ProfileTransition"
assert_eq [_runner_class T3] ::spar::transitions::ProfileTransition "routing: T3 → ProfileTransition"
assert_eq [_runner_class T2] ::spar::transitions::ApproachTransition "routing: T2 → ApproachTransition"
assert_eq [_runner_class T4] ::spar::transitions::ApproachTransition "routing: T4 → ApproachTransition"
assert_eq [_runner_class T6] ::spar::transitions::SendEmailTransition "routing: T6 → SendEmailTransition"
assert_eq [_runner_class T7] ::spar::transitions::CheckRepliesTransition "routing: T7 → CheckRepliesTransition"

# ════════════════════════════════════════════════════════════════════════
# 24c. spar::filter_approaches_by_stems — T7 cohort narrowing (issue #73)
# ════════════════════════════════════════════════════════════════════════
section "24c. spar::filter_approaches_by_stems — T7 cohort narrowing"

package require spar::email

set fas_inputs [list \
    [dict create approach_path /x/approach/alpha.yaml      to_email a@x fingerprints {}] \
    [dict create approach_path /x/approach/beta.yaml       to_email b@x fingerprints {}] \
    [dict create approach_path /x/approach/gamma.yaml      to_email c@x fingerprints {}]]

# Empty stems → no filter
set fas_all [spar::filter_approaches_by_stems $fas_inputs {}]
assert_eq [llength $fas_all] 3 "filter: empty stems → all 3 kept"

# Narrow to one stem
set fas_one [spar::filter_approaches_by_stems $fas_inputs {beta}]
assert_eq [llength $fas_one] 1 "filter: stems={beta} → 1 kept"
assert_eq [dict get [lindex $fas_one 0] to_email] b@x \
    "filter: stems={beta} → kept entry is beta"

# Multiple stems, mixed presence
set fas_two [spar::filter_approaches_by_stems $fas_inputs {alpha gamma unknown}]
assert_eq [llength $fas_two] 2 "filter: stems={alpha,gamma,unknown} → 2 kept (unknown ignored)"

# Shared inbox: two approaches with the same to_email, one in cohort.
set fas_shared [list \
    [dict create approach_path /x/approach/jane-duo.yaml   to_email shared@x fingerprints {}] \
    [dict create approach_path /x/approach/john-duo.yaml   to_email shared@x fingerprints {}]]
set fas_s1 [spar::filter_approaches_by_stems $fas_shared {jane-duo}]
assert_eq [llength $fas_s1] 1 "filter: shared inbox, one in cohort → that one kept"
assert_eq [dict get [lindex $fas_s1 0] approach_path] /x/approach/jane-duo.yaml \
    "filter: shared inbox → kept entry is jane-duo"

# No-match stems
set fas_none [spar::filter_approaches_by_stems $fas_inputs {nobody}]
assert_eq [llength $fas_none] 0 "filter: stems={nobody} → 0 kept"

# ════════════════════════════════════════════════════════════════════════
section "25. Campaign channel slots (issue #41)"
# ════════════════════════════════════════════════════════════════════════

# ── campaign_in_scope_channels: empty, single, multi, map form ──
assert_eq [spar::campaign_in_scope_channels [dict create]] {} \
    "in_scope_channels: empty dict → {}"
assert_eq [spar::campaign_in_scope_channels \
    [dict create primary_channel email]] {email} \
    "in_scope_channels: primary only (bare string)"
assert_eq [spar::campaign_in_scope_channels \
    [dict create primary_channel email \
                 secondary_channel [dict create channel phone wait_days 7 wait_condition no_reply]]] \
    {email phone} \
    "in_scope_channels: primary bare + secondary map"
assert_eq [spar::campaign_in_scope_channels \
    [dict create primary_channel email \
                 secondary_channel phone \
                 tertiary_channel linkedin]] \
    {email phone linkedin} \
    "in_scope_channels: all three slots"
# De-duplication — a slot repeating the same channel appears once
assert_eq [spar::campaign_in_scope_channels \
    [dict create primary_channel email \
                 secondary_channel email]] {email} \
    "in_scope_channels: duplicates collapsed"

# ── roster_row_has_in_scope_channel ──
set c41_row_email    [dict create email alice@example.com linkedin_url "" facebook_url "" phone ""]
set c41_row_phone    [dict create email "" linkedin_url "" facebook_url "" phone "0412 000 000"]
set c41_row_linkedin [dict create email "" linkedin_url "https://linkedin.com/in/x" facebook_url "" phone ""]
set c41_row_none     [dict create email "" linkedin_url "" facebook_url "" phone ""]

assert_eq [spar::roster_row_has_in_scope_channel $c41_row_email {email}] 1 \
    "row_has_in_scope: email row passes {email}"
assert_eq [spar::roster_row_has_in_scope_channel $c41_row_phone {email}] 0 \
    "row_has_in_scope: phone-only row fails {email}"
assert_eq [spar::roster_row_has_in_scope_channel $c41_row_phone {email phone}] 1 \
    "row_has_in_scope: phone-only row passes {email phone} (secondary wins)"
assert_eq [spar::roster_row_has_in_scope_channel $c41_row_linkedin {email phone}] 0 \
    "row_has_in_scope: linkedin-only row fails {email phone}"
assert_eq [spar::roster_row_has_in_scope_channel $c41_row_linkedin {linkedin}] 1 \
    "row_has_in_scope: linkedin-only row passes {linkedin}"
assert_eq [spar::roster_row_has_in_scope_channel $c41_row_none {email phone linkedin facebook}] 0 \
    "row_has_in_scope: all-blank row fails every channel"

# Empty channel list (campaign declares no slots) — everything passes
# (legacy fallback: absent an explicit constraint, do not block).
assert_eq [spar::roster_row_has_in_scope_channel $c41_row_none {}] 1 \
    "row_has_in_scope: empty channel list → row passes (legacy fallback)"

# ════════════════════════════════════════════════════════════════════════
section "26. T9 / T10 secondary / tertiary channel eligibility (issue #41)"
# ════════════════════════════════════════════════════════════════════════

# Approach-YAML helper for a final round with primary email (sent on $primary_date,
# optionally replied on $replied_date, or null) + a pending secondary phone
# message. Produces the shape specs/state-machine.md §States expects for T9.
proc t9_yaml_primary_email_sent_secondary_phone_pending {primary_date {replied_date null}} {
    return "decisions:
  channel: email
rounds:
- type: final
  number: 1
  messages:
  - channel: email
    to: test@acme-venues.au
    subject: Hello
    body: body
    actioned_date: $primary_date
    replied_date: $replied_date
  - channel: phone
    to: \"0412 000 000\"
    phone_note: |
        text: \"Hi…\"
    actioned_date: null
    replied_date: null
"
}

proc t9_yaml_primary_unsent {} {
    return {decisions:
  channel: email
rounds:
- type: final
  number: 1
  messages:
  - channel: email
    to: test@acme-venues.au
    subject: Hello
    body: body
    actioned_date: null
    replied_date: null
  - channel: phone
    to: "0412 000 000"
    phone_note: |
        text: "Hi…"
    actioned_date: null
    replied_date: null
}
}

# Campaign dict with primary=email, secondary=phone@7d no_reply
set t9_cdata [dict create \
    start_date 2026-04-01 \
    primary_channel email \
    secondary_channel [dict create channel phone wait_days 7 wait_condition no_reply]]

# Today for deterministic wait-day math.
set t9_today 2026-04-15

# ── T9 dispatchable: primary email sent 10d ago, no reply, secondary phone pending ──
set t9_seg [make_temp_segment]
write_profile $t9_seg "contact-1"
write_approach_yaml $t9_seg "contact-1" [t9_yaml_primary_email_sent_secondary_phone_pending 2026-04-05]
set t9_headers $::std_headers
set t9_rows [list \
    [make_base_row {contact_name "C1" star_rating 4 email "test@acme-venues.au" phone "0412 000 000" stem "contact-1"}] \
]
write_roster_tsv $t9_seg $t9_headers $t9_rows
set t9_contacts [$State classify_segment $t9_seg [approach_dir_of $t9_seg]]
set t9_contacts [$State refine_segment $t9_contacts]
set t9_dispatchable [$State transition_eligible $t9_contacts "T9" email $t9_cdata $t9_today]
assert_eq [llength $t9_dispatchable] 1 \
    "T9 dispatchable: primary sent 10d ago, no reply, phone pending → 1 task"
assert_eq [dict get [lindex $t9_dispatchable 0] task_state] "dispatchable" \
    "T9 dispatchable: task_state=dispatchable"

# ── T9 awaiting: primary sent 3d ago (< 7d wait) ──
set t9_seg2 [make_temp_segment]
write_profile $t9_seg2 "contact-2"
write_approach_yaml $t9_seg2 "contact-2" [t9_yaml_primary_email_sent_secondary_phone_pending 2026-04-12]
write_roster_tsv $t9_seg2 $t9_headers [list \
    [make_base_row {contact_name "C2" star_rating 4 email "test@acme-venues.au" phone "0412 000 000" stem "contact-2"}]]
set t9_contacts2 [$State classify_segment $t9_seg2 [approach_dir_of $t9_seg2]]
set t9_contacts2 [$State refine_segment $t9_contacts2]
set t9_await [$State transition_eligible $t9_contacts2 "T9" email $t9_cdata $t9_today]
assert_eq [llength $t9_await] 1 "T9 awaiting: primary sent 3d ago → 1 awaiting task"
assert_eq [dict get [lindex $t9_await 0] task_state] "awaiting" \
    "T9 awaiting: task_state=awaiting"
assert_match [dict get [lindex $t9_await 0] reason] "*waiting until day 7*" \
    "T9 awaiting reason names the wait threshold"

# ── T9 not visible: primary got a reply → state=REPLIED → T9 skips ──
# (REPLIED state already expresses that outreach succeeded; the wait_condition
# check is redundant with state gating for the primary-reply case.)
set t9_seg3 [make_temp_segment]
write_profile $t9_seg3 "contact-3"
write_approach_yaml $t9_seg3 "contact-3" [t9_yaml_primary_email_sent_secondary_phone_pending 2026-04-05 2026-04-06]
write_roster_tsv $t9_seg3 $t9_headers [list \
    [make_base_row {contact_name "C3" star_rating 4 email "test@acme-venues.au" phone "0412 000 000" stem "contact-3"}]]
set t9_contacts3 [$State classify_segment $t9_seg3 [approach_dir_of $t9_seg3]]
set t9_contacts3 [$State refine_segment $t9_contacts3]
set t9_blocked [$State transition_eligible $t9_contacts3 "T9" email $t9_cdata $t9_today]
assert_eq [llength $t9_blocked] 0 \
    "T9 state-gated: contact in REPLIED (primary replied) → no T9 row"

# ── T9 not visible: primary not sent yet (no preceding signal to wait on) ──
set t9_seg4 [make_temp_segment]
write_profile $t9_seg4 "contact-4"
write_approach_yaml $t9_seg4 "contact-4" [t9_yaml_primary_unsent]
write_roster_tsv $t9_seg4 $t9_headers [list \
    [make_base_row {contact_name "C4" star_rating 4 email "test@acme-venues.au" phone "0412 000 000" stem "contact-4"}]]
set t9_contacts4 [$State classify_segment $t9_seg4 [approach_dir_of $t9_seg4]]
set t9_contacts4 [$State refine_segment $t9_contacts4]
set t9_noop [$State transition_eligible $t9_contacts4 "T9" email $t9_cdata $t9_today]
assert_eq [llength $t9_noop] 0 \
    "T9 none: primary unsent → no T9 row (don't show 'preceding not yet sent' noise)"

# ── T9 zero without cdata ──
set t9_no_cdata [$State transition_eligible $t9_contacts "T9" email]
assert_eq [llength $t9_no_cdata] 0 \
    "T9 zero when cdata omitted (back-compat with pre-#41 callers)"

# ── T9 zero when campaign lacks secondary_channel ──
set t9_primary_only_cdata [dict create primary_channel email]
set t9_zero [$State transition_eligible $t9_contacts "T9" email $t9_primary_only_cdata $t9_today]
assert_eq [llength $t9_zero] 0 \
    "T9 zero when campaign has no secondary_channel slot"

# ── T10: tertiary, gated on secondary-channel message ──
# Campaign primary=email, secondary=phone@3d, tertiary=linkedin@5d.
# Final round: email actioned_date=2026-04-01, phone actioned_date=2026-04-05,
# linkedin pending. Today=2026-04-15. Phone was sent 10d ago, wait_days=5,
# no reply on phone → tertiary_ready=1.
set t10_cdata [dict create \
    start_date 2026-04-01 \
    primary_channel email \
    secondary_channel [dict create channel phone wait_days 3 wait_condition no_reply] \
    tertiary_channel  [dict create channel linkedin wait_days 5 wait_condition no_reply]]

proc t10_yaml_primary_sent_secondary_sent_tertiary_pending {primary_date secondary_date} {
    return "decisions:
  channel: email
rounds:
- type: final
  number: 1
  messages:
  - channel: email
    to: test@acme-venues.au
    subject: Hello
    body: body
    actioned_date: $primary_date
    replied_date: null
  - channel: phone
    to: \"0412 000 000\"
    phone_note: |
        text: \"Hi…\"
    actioned_date: $secondary_date
    replied_date: null
  - channel: linkedin
    body: Linkedin follow-up
    actioned_date: null
    replied_date: null
"
}

set t10_seg [make_temp_segment]
write_profile $t10_seg "contact-10"
write_approach_yaml $t10_seg "contact-10" [t10_yaml_primary_sent_secondary_sent_tertiary_pending 2026-04-01 2026-04-05]
write_roster_tsv $t10_seg $t9_headers [list \
    [make_base_row {contact_name "C10" star_rating 4 email "test@acme-venues.au" phone "0412 000 000" linkedin_url "https://linkedin.com/in/c10" stem "contact-10"}]]
set t10_contacts [$State classify_segment $t10_seg [approach_dir_of $t10_seg]]
set t10_contacts [$State refine_segment $t10_contacts]
set t10_dispatchable [$State transition_eligible $t10_contacts "T10" email $t10_cdata $t9_today]
assert_eq [llength $t10_dispatchable] 1 \
    "T10 dispatchable: secondary sent 10d ago, wait=5d, linkedin pending → 1 task"
assert_eq [dict get [lindex $t10_dispatchable 0] task_state] "dispatchable" \
    "T10 dispatchable: task_state=dispatchable"

# ── T10 awaiting: secondary sent 2d ago (< 5d wait) ──
set t10_seg2 [make_temp_segment]
write_profile $t10_seg2 "contact-11"
write_approach_yaml $t10_seg2 "contact-11" [t10_yaml_primary_sent_secondary_sent_tertiary_pending 2026-04-01 2026-04-13]
write_roster_tsv $t10_seg2 $t9_headers [list \
    [make_base_row {contact_name "C11" star_rating 4 email "test@acme-venues.au" phone "0412 000 000" linkedin_url "https://linkedin.com/in/c11" stem "contact-11"}]]
set t10_contacts2 [$State classify_segment $t10_seg2 [approach_dir_of $t10_seg2]]
set t10_contacts2 [$State refine_segment $t10_contacts2]
set t10_await [$State transition_eligible $t10_contacts2 "T10" email $t10_cdata $t9_today]
assert_eq [llength $t10_await] 1 "T10 awaiting: secondary sent 2d ago → 1 awaiting"
assert_match [dict get [lindex $t10_await 0] reason] "*waiting until day 5*" \
    "T10 awaiting names the wait threshold"

# ── T10 zero if tertiary slot absent ──
set t10_no_tert [$State transition_eligible $t10_contacts "T10" email $t9_cdata $t9_today]
assert_eq [llength $t10_no_tert] 0 \
    "T10 zero when campaign has no tertiary_channel slot"

# ════════════════════════════════════════════════════════════════════════
section "T6 / T7 behavioural eligibility (issue #84 audit gap)"
# ════════════════════════════════════════════════════════════════════════
#
# Routing tests cover that T6 → SendEmailTransition and T7 →
# CheckRepliesTransition resolve. These tests cover the per-T-id
# `eligible` method bodies — the ready / pending-with-no-email /
# already-sent / wrong-channel / invalid-yaml branches that the routing
# tests do not exercise.

# ── T6 ──────────────────────────────────────────────────────────────────

# T6-a: APPROACHED, has_email, primary_channel=email, email_sent=0 → dispatchable.
set t6a_seg [make_temp_segment]
write_profile $t6a_seg "t6a"
write_approach_yaml $t6a_seg "t6a" [approach_yaml_final_unsent]
write_roster_tsv $t6a_seg $::std_headers [list \
    [make_base_row {contact_name "T6A" stem "t6a" email "test@acme-venues.au" star_rating 4}] \
]
set t6a_c [$State classify_segment $t6a_seg [approach_dir_of $t6a_seg]]
set t6a_c [$State refine_segment $t6a_c]
set t6a_tasks [$State transition_eligible $t6a_c "T6" "email"]
assert_eq [llength $t6a_tasks] 1 "T6: APPROACHED+email+unsent → 1 task"
assert_eq [dict get [lindex $t6a_tasks 0] task_state] "dispatchable" \
    "T6: APPROACHED+email+unsent → task_state=dispatchable"

# T6-b: APPROACHED, has_email=0 → blocked with "No email address".
set t6b_seg [make_temp_segment]
write_profile $t6b_seg "t6b"
write_approach_yaml $t6b_seg "t6b" [approach_yaml_final_unsent]
write_roster_tsv $t6b_seg $::std_headers [list \
    [make_base_row {contact_name "T6B" stem "t6b" email "" \
        linkedin_url "https://linkedin.com/in/t6b" star_rating 4}] \
]
set t6b_c [$State classify_segment $t6b_seg [approach_dir_of $t6b_seg]]
set t6b_c [$State refine_segment $t6b_c]
set t6b_tasks [$State transition_eligible $t6b_c "T6" "email"]
assert_eq [llength $t6b_tasks] 1 "T6: APPROACHED+no-email → 1 task"
assert_eq [dict get [lindex $t6b_tasks 0] task_state] "blocked" \
    "T6: APPROACHED+no-email → task_state=blocked"
assert_eq [dict get [lindex $t6b_tasks 0] reason] "No email address" \
    "T6: APPROACHED+no-email → reason='No email address'"

# T6-c: APPROACHED but already-sent (email_sent=1) → no task (suppressed).
set t6c_seg [make_temp_segment]
write_profile $t6c_seg "t6c"
write_approach_yaml $t6c_seg "t6c" [approach_yaml_final_sent_email]
write_roster_tsv $t6c_seg $::std_headers [list \
    [make_base_row {contact_name "T6C" stem "t6c" email "test@acme-venues.au" star_rating 4}] \
]
set t6c_c [$State classify_segment $t6c_seg [approach_dir_of $t6c_seg]]
set t6c_c [$State refine_segment $t6c_c]
set t6c_tasks [$State transition_eligible $t6c_c "T6" "email"]
assert_eq [llength $t6c_tasks] 0 \
    "T6: APPROACHED+email+already-sent → 0 tasks (refine sees email_sent=1)"

# T6-d: linkedin contact (final leads with linkedin), has_linkedin,
# unsent → dispatchable. Routing is per contact from its own final
# round, so the campaign primary_channel passed here does not decide it.
set t6d_seg [make_temp_segment]
write_profile $t6d_seg "t6d"
write_approach_yaml $t6d_seg "t6d" [approach_yaml_final_unsent_linkedin]
write_roster_tsv $t6d_seg $::std_headers [list \
    [make_base_row {contact_name "T6D" stem "t6d" email "" \
        linkedin_url "https://linkedin.com/in/t6d" star_rating 4}] \
]
set t6d_c [$State classify_segment $t6d_seg [approach_dir_of $t6d_seg]]
set t6d_c [$State refine_segment $t6d_c]
set t6d_tasks [$State transition_eligible $t6d_c "T6" "linkedin"]
assert_eq [llength $t6d_tasks] 1 "T6: linkedin contact unsent → 1 task"
assert_eq [dict get [lindex $t6d_tasks 0] task_state] "dispatchable" \
    "T6: linkedin contact unsent → task_state=dispatchable"

# T6-d2: linkedin contact but no linkedin_url → blocked "No linkedin_url".
set t6d2_seg [make_temp_segment]
write_profile $t6d2_seg "t6d2"
write_approach_yaml $t6d2_seg "t6d2" [approach_yaml_final_unsent_linkedin]
write_roster_tsv $t6d2_seg $::std_headers [list \
    [make_base_row {contact_name "T6D2" stem "t6d2" email "test@acme-venues.au" star_rating 4}] \
]
set t6d2_c [$State classify_segment $t6d2_seg [approach_dir_of $t6d2_seg]]
set t6d2_c [$State refine_segment $t6d2_c]
set t6d2_tasks [$State transition_eligible $t6d2_c "T6" "linkedin"]
assert_eq [llength $t6d2_tasks] 1 "T6: linkedin contact no-url → 1 task"
assert_eq [dict get [lindex $t6d2_tasks 0] task_state] "blocked" \
    "T6: linkedin contact no-url → task_state=blocked"
assert_eq [dict get [lindex $t6d2_tasks 0] reason] "No linkedin_url" \
    "T6: linkedin contact no-url → reason='No linkedin_url'"

# T6-d3: linkedin contact, linkedin final already actioned → suppressed.
set t6d3_seg [make_temp_segment]
write_profile $t6d3_seg "t6d3"
write_approach_yaml $t6d3_seg "t6d3" [approach_yaml_final_sent_linkedin]
write_roster_tsv $t6d3_seg $::std_headers [list \
    [make_base_row {contact_name "T6D3" stem "t6d3" email "" \
        linkedin_url "https://linkedin.com/in/t6d3" star_rating 4}] \
]
set t6d3_c [$State classify_segment $t6d3_seg [approach_dir_of $t6d3_seg]]
set t6d3_c [$State refine_segment $t6d3_c]
set t6d3_tasks [$State transition_eligible $t6d3_c "T6" "linkedin"]
assert_eq [llength $t6d3_tasks] 0 \
    "T6: linkedin contact already-sent → 0 tasks (refine sees linkedin_sent=1)"

# T6-d4: contact whose final round leads with a non-auto channel
# (phone-only) → 0 tasks, whatever the campaign primary.
set t6d4_seg [make_temp_segment]
write_profile $t6d4_seg "t6d4"
write_approach_yaml $t6d4_seg "t6d4" [approach_yaml_final_phone_only]
write_roster_tsv $t6d4_seg $::std_headers [list \
    [make_base_row {contact_name "T6D4" stem "t6d4" email "test@acme-venues.au" \
        phone "+61 400 000 000" star_rating 4}] \
]
set t6d4_c [$State refine_segment [$State classify_segment $t6d4_seg [approach_dir_of $t6d4_seg]]]
set t6d4_tasks [$State transition_eligible $t6d4_c "T6" "email"]
assert_eq [llength $t6d4_tasks] 0 \
    "T6: phone-only final → 0 tasks (not a T6 send channel)"

# T6-d4b (#175): a final round led by a channel no send worker serves
# is a blocked row naming the missing send worker, never a silent drop;
# once that touch is actioned by hand, T6 has nothing left for it.
proc _t6_facebook_final {actioned} {
    return "decisions:
  channel: facebook
rounds:
- type: final
  number: 1
  messages:
  - channel: facebook
    text: Hi, I would like to connect
    actioned_date: $actioned
    replied_date: null
  - channel: email
    to: test@acme-venues.au
    subject: Following up
    body: Hello there
    actioned_date: null
    replied_date: null
"
}
assert_eq [spar::final_auto_send_channel [spar::yaml_parse [_t6_facebook_final null]]] \
    facebook "final_auto_send_channel: the primary touch, served or not"
assert_eq [spar::final_auto_send_channel [spar::yaml_parse [approach_yaml_final_phone_only]]] \
    "" "final_auto_send_channel: manual touches only → empty"
assert_eq [::spar::transitions::send_channels] \
    [dict keys [::spar::transitions::send_workers]] \
    "send_channels is the send_workers map's channels"

set t6fb_seg [make_temp_segment]
write_profile $t6fb_seg "t6fb"
write_approach_yaml $t6fb_seg "t6fb" [_t6_facebook_final null]
write_roster_tsv $t6fb_seg $::std_headers [list \
    [make_base_row {contact_name "T6FB" stem "t6fb" email "test@acme-venues.au" \
        facebook_url "https://facebook.com/t6fb" star_rating 4}] \
]
set t6fb_c [$State refine_segment [$State classify_segment $t6fb_seg [approach_dir_of $t6fb_seg]]]
set t6fb_tasks [$State transition_eligible $t6fb_c "T6" "email"]
assert_eq [llength $t6fb_tasks] 1 "T6: primary touch on an unserved channel → 1 task"
assert_eq [dict get [lindex $t6fb_tasks 0] task_state] blocked \
    "T6: primary touch on an unserved channel → blocked"
assert_eq [dict get [lindex $t6fb_tasks 0] reason] \
    "no send worker for channel 'facebook'" \
    "T6: reason names the channel with no send worker"
assert_eq [dict get [lindex $t6fb_tasks 0] channel] facebook \
    "T6: the blocked row carries its channel"

set t6fb2_seg [make_temp_segment]
write_profile $t6fb2_seg "t6fb2"
write_approach_yaml $t6fb2_seg "t6fb2" [_t6_facebook_final 2026-04-01]
write_roster_tsv $t6fb2_seg $::std_headers [list \
    [make_base_row {contact_name "T6FB2" stem "t6fb2" email "test@acme-venues.au" \
        facebook_url "https://facebook.com/t6fb2" star_rating 4}] \
]
set t6fb2_c [$State refine_segment [$State classify_segment $t6fb2_seg [approach_dir_of $t6fb2_seg]]]
assert_eq [llength [$State transition_eligible $t6fb2_c "T6" "email"]] 0 \
    "T6: unserved primary touch actioned by hand → 0 tasks"

# T6-d5 (regression, the bug): an email-only contact in a
# linkedin-primary campaign routes by its OWN channel (email) and
# dispatches, rather than being blocked 'No linkedin_url'.
set t6d5_seg [make_temp_segment]
write_profile $t6d5_seg "t6d5"
write_approach_yaml $t6d5_seg "t6d5" [approach_yaml_final_unsent]
write_roster_tsv $t6d5_seg $::std_headers [list \
    [make_base_row {contact_name "T6D5" stem "t6d5" email "test@acme-venues.au" star_rating 4}] \
]
set t6d5_c [$State refine_segment [$State classify_segment $t6d5_seg [approach_dir_of $t6d5_seg]]]
set t6d5_tasks [$State transition_eligible $t6d5_c "T6" "linkedin"]
assert_eq [llength $t6d5_tasks] 1 "T6: email-only in linkedin campaign → 1 task"
assert_eq [dict get [lindex $t6d5_tasks 0] task_state] "dispatchable" \
    "T6: email-only in linkedin campaign → dispatchable (not blocked)"

# T6-d6: a structurally broken approach (no final round at all)
# resolves no send channel either, but stays visible as blocked. Only
# a genuine other-channel final drops out of T6.
set t6d6_seg [make_temp_segment]
write_profile $t6d6_seg "t6d6"
write_approach_yaml $t6d6_seg "t6d6" [approach_yaml_no_final]
write_roster_tsv $t6d6_seg $::std_headers [list \
    [make_base_row {contact_name "T6D6" stem "t6d6" email "test@acme-venues.au" star_rating 4}] \
]
set t6d6_c [$State refine_segment [$State classify_segment $t6d6_seg [approach_dir_of $t6d6_seg]]]
set t6d6_tasks [$State transition_eligible $t6d6_c "T6" "email"]
assert_eq [llength $t6d6_tasks] 1 "T6: broken approach → 1 task"
assert_eq [dict get [lindex $t6d6_tasks 0] task_state] "blocked" \
    "T6: broken approach → task_state=blocked"
assert_match [dict get [lindex $t6d6_tasks 0] reason] "invalid_approach_yaml:*" \
    "T6: broken approach → reason names invalid_approach_yaml"

# T6-e: APPROACHED + invalid approach YAML (unknown root key) → blocked
# with reason starting "invalid_approach_yaml:".
set t6e_seg [make_temp_segment]
write_profile $t6e_seg "t6e"
write_approach_yaml $t6e_seg "t6e" {decisions:
  channel: email
rounds:
- type: final
  number: 1
  messages:
  - channel: email
    to: test@acme-venues.au
    subject: Hi
    body: Hello
    actioned_date: null
    replied_date: null
bogus_root_key: value
}
write_roster_tsv $t6e_seg $::std_headers [list \
    [make_base_row {contact_name "T6E" stem "t6e" email "test@acme-venues.au" star_rating 4}] \
]
set t6e_c [$State classify_segment $t6e_seg [approach_dir_of $t6e_seg]]
set t6e_c [$State refine_segment $t6e_c]
set t6e_tasks [$State transition_eligible $t6e_c "T6" "email"]
assert_eq [llength $t6e_tasks] 1 "T6: invalid YAML → 1 task"
assert_eq [dict get [lindex $t6e_tasks 0] task_state] "blocked" \
    "T6: invalid YAML → task_state=blocked"
assert_match [dict get [lindex $t6e_tasks 0] reason] "invalid_approach_yaml:*" \
    "T6: invalid YAML → reason starts 'invalid_approach_yaml:'"

# T6-f: prepare_for_pool assigns the worker per contact's own channel.
# One segment, one linkedin-primary campaign, two contacts: the
# email-only contact gets the default ses_send worker (no per-row
# override), the linkedin contact gets linkedin_send with its url.
set t6f_seg [make_temp_segment]
write_approach_yaml $t6f_seg "mailer" [approach_yaml_final_unsent]
write_approach_yaml $t6f_seg "connector" [approach_yaml_final_unsent_linkedin]
set t6f_campaign [campaign_yaml_of $t6f_seg]
set fd [open $t6f_campaign w]
puts -nonewline $fd {version: "2.0"
campaign: T6-f worker routing
primary_channel: linkedin
sender:
  name: Sender Name
  email: me@acme-venues.au
segments: {}
}
close $fd
write_roster_tsv $t6f_seg $::std_headers [list \
    [make_base_row {contact_name "Mailer" stem "mailer" email "m@acme-venues.au" star_rating 4}] \
    [make_base_row {contact_name "Connector" stem "connector" email "" \
        linkedin_url "https://linkedin.com/in/connector" star_rating 4}] \
]
set t6f_tasks [list \
    [spar::_task [dict create stem "mailer" _segment_dir $t6f_seg] dispatchable] \
    [spar::_task [dict create stem "connector" _segment_dir $t6f_seg] dispatchable]]

# A band with a linkedin row probes the overseer's /health at prep, so the
# test stands up a one-shot stand-in answering ok:true on a free port.
proc t6_health_accept {chan addr port} {
    chan configure $chan -translation crlf -blocking 0
    chan event $chan readable [list t6_health_read $chan]
}
proc t6_health_read {chan} {
    # Answer once the request's blank line has arrived; the client writes
    # from the same event loop, so the read must not block.
    while {[set n [gets $chan line]] > 0} {}
    if {$n < 0 && ![chan eof $chan]} return
    chan event $chan readable {}
    set body {{"ok": true, "jobCodes": {}, "holds": {}, "gates": {}}}
    puts $chan "HTTP/1.1 200 OK"
    puts $chan "Content-Type: application/json"
    puts $chan "Content-Length: [string length $body]"
    puts $chan "Connection: close"
    puts $chan ""
    chan configure $chan -translation binary
    puts -nonewline $chan $body
    close $chan
}
set t6_health_srv [socket -server t6_health_accept -myaddr 127.0.0.1 0]
set t6_health_url "http://127.0.0.1:[lindex [chan configure $t6_health_srv -sockname] 2]"
set t6_real_overseer $::spar::li::default_overseer
set ::spar::li::default_overseer $t6_health_url

set t6f_prep [[::spar::transitions::get T6] prepare_for_pool \
    [dict create campaign_file $t6f_campaign tasks $t6f_tasks] {}]
assert_eq [dict get $t6f_prep worker_proc] "ses_send" \
    "T6-f: batch default worker is ses_send"
foreach pair [dict get $t6f_prep rows] {
    lassign $pair stem row
    if {$stem eq "mailer"} {
        assert_eq [dict getdef $row worker_proc "ses_send"] "ses_send" \
            "T6-f: email-only contact routes to ses_send"
    } elseif {$stem eq "connector"} {
        assert_eq [dict getdef $row worker_proc ""] "linkedin_send" \
            "T6-f: linkedin contact routes to linkedin_send"
        assert_eq [dict getdef $row linkedin_url ""] \
            "https://linkedin.com/in/connector" \
            "T6-f: linkedin row carries the contact's url"
    }
}

# T6-g: with no overseer listening, a band holding a linkedin row fails
# at prep, once, naming the overseer; the rows are never built into a batch.
close $t6_health_srv
set ::spar::li::default_overseer $t6_health_url
assert_error {[::spar::transitions::get T6] prepare_for_pool \
    [dict create campaign_file $t6f_campaign tasks $t6f_tasks] {}} \
    "overseer not available at $t6_health_url*" \
    "T6-g: absent overseer fails the band at prep"

# An email-only band needs no overseer, and a dry run calls none.
set t6g_mail [list [lindex $t6f_tasks 0]]
assert_eq [llength [dict get [[::spar::transitions::get T6] prepare_for_pool \
    [dict create campaign_file $t6f_campaign tasks $t6g_mail] {}] rows]] 1 \
    "T6-g: an email-only band does not probe the overseer"
assert_eq [llength [dict get [[::spar::transitions::get T6] prepare_for_pool \
    [dict create campaign_file $t6f_campaign tasks $t6f_tasks dry_run 1] {}] rows]] 2 \
    "T6-g: a dry run does not probe the overseer"
set ::spar::li::default_overseer $t6_real_overseer

# T6-h (#175): a task whose primary touch is on a channel with no send worker builds no row
# and reports why, rather than falling to the batch default worker.
write_approach_yaml $t6f_seg "fbonly" [_t6_facebook_final null]
set ::t6g_events {}
set t6g_prep [[::spar::transitions::get T6] prepare_for_pool \
    [dict create campaign_file $t6f_campaign tasks [list \
        [spar::_task [dict create stem "fbonly" _segment_dir $t6f_seg] dispatchable]]] \
    {apply {args {lappend ::t6g_events $args}}}]
assert_eq [dict get $t6g_prep rows] {} "T6-h: no row for an unserved channel"
assert_eq $::t6g_events [list [list fbonly skipped "no send worker for channel 'facebook'"]] \
    "T6-h: the skip names the missing send worker"

# ── T7 ──────────────────────────────────────────────────────────────────
# T7 is the campaign's task, not a contact's: one search over the
# campaign's mailbox places replies for every sent contact, and a reply
# may come from an address no contact carries. So the per-contact walk
# contributes nothing, and campaign_tasks yields one task while a sent
# approach awaits a reply.

# T7-a: the per-contact walk yields no T7 task, sent or not.
set t7a_seg [make_temp_segment]
write_profile $t7a_seg "t7a"
write_approach_yaml $t7a_seg "t7a" [approach_yaml_final_sent_email]
write_roster_tsv $t7a_seg $::std_headers [list \
    [make_base_row {contact_name "T7A" stem "t7a" email "test@acme-venues.au" star_rating 4}] \
]
set t7a_c [$State classify_segment $t7a_seg [approach_dir_of $t7a_seg]]
set t7a_c [$State refine_segment $t7a_c]
assert_eq [llength [$State transition_eligible $t7a_c "T7"]] 0 \
    "T7: a sent contact is no per-contact task"

# T7-b: a campaign with a sent, unanswered approach has one reply-check
# task; its reason counts the sends awaiting a reply.
set t7b_campaign [campaign_yaml_of $t7a_seg]
set fd [open $t7b_campaign w]
puts -nonewline $fd "version: \"2.0\"\ncampaign: T7 reply check\nsender:\n  email: me@acme-venues.au\nsegments:\n  - [file tail $t7a_seg]\n"
close $fd
set t7b_tasks [[::spar::transitions::get T7] campaign_tasks {} $t7b_campaign \
    [list [list [file tail $t7a_seg] $t7a_seg]]]
assert_eq [llength $t7b_tasks] 1 "T7: one campaign-level task while a send awaits a reply"
assert_eq [dict get [lindex $t7b_tasks 0] task_state] "dispatchable" \
    "T7: the reply-check task is dispatchable"
assert_eq [dict get [lindex $t7b_tasks 0] stem] [spar::reply_check_stem] \
    "T7: the task runs under the reply-check stem"
assert_match [dict get [lindex $t7b_tasks 0] reason] "1 sent*" \
    "T7: the reason counts sends awaiting a reply"

# T7-c: every sent approach answered → no task.
set t7c_seg [make_temp_segment]
write_profile $t7c_seg "t7c"
write_approach_yaml $t7c_seg "t7c" [approach_yaml_final_replied]
set t7c_campaign [campaign_yaml_of $t7c_seg]
set fd [open $t7c_campaign w]
puts -nonewline $fd "version: \"2.0\"\ncampaign: T7 all replied\nsender:\n  email: me@acme-venues.au\nsegments:\n  - [file tail $t7c_seg]\n"
close $fd
assert_eq [llength [[::spar::transitions::get T7] campaign_tasks {} $t7c_campaign \
    [list [list [file tail $t7c_seg] $t7c_seg]]]] 0 \
    "T7: REPLIED → 0 tasks (already replied, no monitoring needed)"

# T7-d: nothing sent yet → no task.
set t7d_seg [make_temp_segment]
write_profile $t7d_seg "t7d"
write_approach_yaml $t7d_seg "t7d" [approach_yaml_final_unsent]
set t7d_campaign [campaign_yaml_of $t7d_seg]
set fd [open $t7d_campaign w]
puts -nonewline $fd "version: \"2.0\"\ncampaign: T7 unsent\nsender:\n  email: me@acme-venues.au\nsegments:\n  - [file tail $t7d_seg]\n"
close $fd
assert_eq [llength [[::spar::transitions::get T7] campaign_tasks {} $t7d_campaign \
    [list [list [file tail $t7d_seg] $t7d_seg]]]] 0 \
    "T7: APPROACHED+unsent → 0 tasks (no send yet)"

# T7-f: sent on LinkedIn only, roster email known → the roster address
# is watched, so the task exists.
set t7f_seg [make_temp_segment]
write_profile $t7f_seg "t7f"
write_approach_yaml $t7f_seg "t7f" [approach_yaml_final_sent_linkedin]
write_roster_tsv $t7f_seg $::std_headers [list \
    [make_base_row {contact_name "T7F" stem "t7f" email "t7f@acme-venues.au" \
        linkedin_url "https://www.linkedin.com/in/t7f" star_rating 4}] \
]
set t7f_campaign [campaign_yaml_of $t7f_seg]
set fd [open $t7f_campaign w]
puts -nonewline $fd "version: \"2.0\"\ncampaign: T7 linkedin\nsender:\n  email: me@acme-venues.au\nsegments:\n  - [file tail $t7f_seg]\n"
close $fd
assert_eq [llength [[::spar::transitions::get T7] campaign_tasks {} $t7f_campaign \
    [list [list [file tail $t7f_seg] $t7f_seg]]]] 1 \
    "T7: linkedin-sent + roster email → 1 task"

# ════════════════════════════════════════════════════════════════════════
# audit_skills_in_transcript (issue #76)
# ════════════════════════════════════════════════════════════════════════
puts "\n── audit_skills_in_transcript ─────────────────────────────────────"

set audit_root [file join $script_dir fixtures transcripts]

# Both skills present → no issues.
set au_both [spar::audit_skills_in_transcript "sess-both" {linkedin facebook} "Test Contact" $audit_root]
assert_eq [llength $au_both] 0 "audit: both skills present → 0 issues"

# Neither skill present → 2 issues with the right codes.
set au_none [spar::audit_skills_in_transcript "sess-none" {linkedin facebook} "Test Contact" $audit_root]
assert_eq [llength $au_none] 2 "audit: neither skill present → 2 issues"
set au_codes {}
foreach _i $au_none { lappend au_codes [dict get $_i code] }
set au_codes [lsort $au_codes]
assert_eq $au_codes {facebook_lookup_missing linkedin_lookup_missing} \
    "audit: codes are linkedin_lookup_missing and facebook_lookup_missing"
assert_eq [dict get [lindex $au_none 0] severity] "error" \
    "audit: missing-skill issues are severity=error"
assert_eq [dict get [lindex $au_none 0] contact_name] "Test Contact" \
    "audit: contact_name carried through"
assert_match [dict get [lindex $au_none 0] message] "*Skill calls seen: send-email*" \
    "audit: miss message lists the Skill ids the session did call"

# Plugin-namespaced ids (magazines:linkedin-com, skillbooks:facebook-com)
# satisfy the platform-token match — the deployed id is deployment
# detail, and an exact-id audit rejected real work (2026-07-31).
set au_ns [spar::audit_skills_in_transcript "sess-ns" {linkedin facebook} "Test Contact" $audit_root]
assert_eq [llength $au_ns] 0 "audit: namespaced skill ids → 0 issues"

# Gapped record, no skill calls → not_provable per skill, severity
# warning, so the fix loop's severity=error filter drops it.
set au_gap [spar::audit_skills_in_transcript "sess-gap" {linkedin facebook} "Test Contact" $audit_root]
assert_eq [llength $au_gap] 2 "audit: gapped record → 2 issues"
set au_gap_codes {}
foreach _i $au_gap { lappend au_gap_codes [dict get $_i code] }
assert_eq [lsort $au_gap_codes] {facebook_audit_not_provable linkedin_audit_not_provable} \
    "audit: gapped record → codes are <skill>_audit_not_provable"
assert_eq [dict get [lindex $au_gap 0] severity] "warning" \
    "audit: not_provable issues are severity=warning"

# Asymmetric: only linkedin required, sess-both has both — must yield 0.
set au_one [spar::audit_skills_in_transcript "sess-both" {linkedin} "Test Contact" $audit_root]
assert_eq [llength $au_one] 0 "audit: required={linkedin}, present={linkedin,facebook} → 0 issues"

# Missing transcript → single warning, not an error (so the harness's
# severity=error filter drops it; plumbing failure must not loop the agent).
set au_miss [spar::audit_skills_in_transcript "no-such-session" {linkedin facebook} "Test Contact" $audit_root]
assert_eq [llength $au_miss] 1 "audit: missing transcript → 1 issue"
assert_eq [dict get [lindex $au_miss 0] code] "transcript_not_found" \
    "audit: missing transcript → code=transcript_not_found"
assert_eq [dict get [lindex $au_miss 0] severity] "warning" \
    "audit: missing transcript → severity=warning"


# ════════════════════════════════════════════════════════════════════════
# spar::li::health_note: the overseer's /health read back as a row reason
# ════════════════════════════════════════════════════════════════════════
section "spar::li::health_note: what stands in a send's way"


# A healthy overseer with every host free: nothing to say.
set hn_clear {ok true version 0.1 pools {browser {cap 1 inUse 0}} \
    fault null jobCodes {} holds {} \
    siteLanes {linkedin.com {lane {state open} signin {state signedIn when 2026-07-19T21:04:02} accounts {}}} \
    gates {linkedin.com {opensIn_s 0 interval_s 900}}}
assert_eq [spar::li::health_note $hn_clear linkedin.com linkedin.com/send-invite] "" \
    "health_note: clear runner says nothing"

# A host whose rate gate has not freed yet.
set hn_gated {ok true fault null jobCodes {} holds {} \
    gates {linkedin.com {opensIn_s 40 interval_s 900}}}
assert_eq [spar::li::health_note $hn_gated linkedin.com linkedin.com/send-invite] \
    "linkedin.com gate 40s" "health_note: a closed gate names host and seconds"

# The gate belongs to the host asked about, not to any host in the document.
assert_eq [spar::li::health_note $hn_gated facebook.com facebook.com/send] "" \
    "health_note: another host's gate is not this send's business"

# An open breaker on this send's JobCode, and a hold on this send's host.
set hn_all {ok true fault null \
    jobCodes {linkedin.com/send-invite {since 2026-07-19T12:00:00 count 2 detail boom}} \
    holds {linkedin.com {jo@example.com {since 2026-07-19T12:00:00 checked p1}}} \
    gates {linkedin.com {opensIn_s 40 interval_s 900}}}
assert_eq [spar::li::health_note $hn_all linkedin.com linkedin.com/send-invite] \
    "linkedin.com gate 40s; linkedin.com/send-invite tripped after 2 failures; account not signed in: jo@example.com" \
    "health_note: gate, trip and hold read together in one phrase"

# A trip on a different JobCode leaves this one alone.
assert_eq [spar::li::health_note $hn_all linkedin.com linkedin.com/send-message] \
    "linkedin.com gate 40s; account not signed in: jo@example.com" \
    "health_note: another JobCode's trip is not this send's"

# The retired `lanes` key is not read: a document carrying
# only `lanes` reports no trip.
assert_eq [spar::li::health_note \
    {ok true lanes {linkedin.com/send-invite {count 2}}} \
    linkedin.com linkedin.com/send-invite] "" \
    "health_note: the retired lanes key is not the breaker field"

# The site's lane: a challenged lane and a signed-out sign-in are both
# named, on this host only.
set hn_lane {ok true fault null jobCodes {} holds {} \
    siteLanes {linkedin.com {lane {state challenged when 2026-07-19T20:00:00} \
                             signin {state signedOut when 2026-07-19T20:00:00}} \
               instagram.com {lane {state open} signin {state signedIn}}}}
assert_eq [spar::li::health_note $hn_lane linkedin.com linkedin.com/send-invite] \
    "linkedin.com lane challenged; linkedin.com signed out, /run will refuse" \
    "health_note: a challenged lane and a signed-out sign-in are named"
assert_eq [spar::li::health_note $hn_lane instagram.com instagram.com/send] "" \
    "health_note: another site's lane is not this send's"

# A lane with no sign-in field yet (no probe has landed) asserts nothing.
assert_eq [spar::li::health_note {ok true siteLanes {linkedin.com {lane {state open}}}} \
    linkedin.com linkedin.com/send-invite] "" \
    "health_note: an unprobed lane reads as clear"

# A document missing the keys entirely (an older runner) reads as clear
# rather than erroring.
assert_eq [spar::li::health_note {ok true} linkedin.com linkedin.com/send-invite] "" \
    "health_note: absent keys read as clear"

# _fault_suffix: fault is null when clear, an object when not.
assert_eq [spar::li::_fault_suffix {ok false fault null}] "" \
    "fault_suffix: a null fault adds nothing"
assert_eq [spar::li::_fault_suffix {ok false fault {when now detail {browser gone}}}] \
    ": browser gone" "fault_suffix: a real fault names its detail"

# ════════════════════════════════════════════════════════════════════════
section "--action scopes T6 rows by auto-send channel"
# ════════════════════════════════════════════════════════════════════════

# Two dispatchable T6 tasks, one whose final round routes to email and
# one to linkedin. actions={linkedin} builds only the linkedin row and
# reports the email row skipped; no actions builds both.
set act_seg [make_temp_segment]
set act_cpath [campaign_yaml_of $act_seg]
set fd [open $act_cpath w]
puts $fd "campaign: ActionTest"
close $fd
write_roster_tsv $act_seg {stem contact_name organisation linkedin_url} [list \
    [dict create stem mail-contact contact_name "Mail C" organisation X] \
    [dict create stem li-contact contact_name "Li C" organisation Y \
        linkedin_url https://www.linkedin.com/in/li-c/]]
write_approach_yaml $act_seg mail-contact {rounds:
- type: final
  number: 1
  messages:
  - channel: email
    to: mail@x.com
    subject: s
    body: b
    actioned_date: null
    replied_date: null
}
write_approach_yaml $act_seg li-contact {rounds:
- type: final
  number: 1
  messages:
  - channel: linkedin
    to: ""
    subject: s
    body: b
    actioned_date: null
    replied_date: null
}
set act_tasks [list \
    [dict create stem mail-contact _segment_dir $act_seg] \
    [dict create stem li-contact _segment_dir $act_seg]]
set act_cls [::spar::transitions::get T6]
set ::act_skips {}
proc act_progress {stem status msg} {
    lappend ::act_skips [list $stem $status $msg]
}
set act_prep [$act_cls prepare_for_pool [dict create \
    campaign_file $act_cpath dry_run 1 tasks $act_tasks \
    actions {linkedin}] act_progress]
set act_rows [dict get $act_prep rows]
assert_eq [llength $act_rows] 1 "--action=linkedin builds only the linkedin row"
assert_eq [lindex [lindex $act_rows 0] 0] li-contact \
    "the kept row is the linkedin contact"
assert_eq [llength $::act_skips] 1 "the email row reported one skip"
assert_match [lindex [lindex $::act_skips 0] 2] "*email*" \
    "the skip message names the excluded channel"

set act_prep_all [$act_cls prepare_for_pool [dict create \
    campaign_file $act_cpath dry_run 1 tasks $act_tasks] act_progress]
assert_eq [llength [dict get $act_prep_all rows]] 2 \
    "no --action: both channels build rows"

# ════════════════════════════════════════════════════════════════════════
# Launch gate: outgoing transitions blocked before start_date
# ════════════════════════════════════════════════════════════════════════
section "Launch gate (start_date) on outgoing transitions"

set lg_seg [make_temp_segment]
write_profile $lg_seg "lg-contact"
write_approach_yaml $lg_seg "lg-contact" [approach_yaml_final_unsent]
write_roster_tsv $lg_seg $::std_headers [list \
    [make_base_row {contact_name "LG C" stem "lg-contact" email "lg@acme-venues.au" star_rating 4}]]
set lg_contacts [$State refine_segment [$State classify_segment $lg_seg [approach_dir_of $lg_seg]]]

# No start_date → T6 dispatchable rewrites to blocked, reason names the gap.
set lg_none [dict create primary_channel email]
set lg_tasks [$State transition_eligible $lg_contacts "T6" email $lg_none 2026-07-22]
assert_eq [dict get [lindex $lg_tasks 0] task_state] "blocked" \
    "no start_date → outgoing task blocked"
assert_match [dict get [lindex $lg_tasks 0] reason] "*no start_date*" \
    "no start_date → reason says not launched"

# Future start_date → blocked with the date in the reason.
set lg_future [dict create primary_channel email start_date 2026-08-01]
set lg_tasks [$State transition_eligible $lg_contacts "T6" email $lg_future 2026-07-22]
assert_eq [dict get [lindex $lg_tasks 0] task_state] "blocked" \
    "future start_date → outgoing task blocked"
assert_match [dict get [lindex $lg_tasks 0] reason] "*2026-08-01*" \
    "future start_date → reason names the date"

# Past (or same-day) start_date → dispatchable.
set lg_past [dict create primary_channel email start_date 2026-07-20]
set lg_tasks [$State transition_eligible $lg_contacts "T6" email $lg_past 2026-07-22]
assert_eq [dict get [lindex $lg_tasks 0] task_state] "dispatchable" \
    "past start_date → outgoing task dispatchable"

# Drafting transitions are not outgoing: T2 stays eligible with no start_date.
set lg_t2_seg [make_temp_segment]
write_profile $lg_t2_seg "lg-draft" -contact_name "LG D" -organisation "" -role "" -date_excluded ""
write_roster_tsv $lg_t2_seg $::std_headers [list \
    [make_base_row {contact_name "LG D" stem "lg-draft" email "lgd@acme-venues.au" star_rating 4}]]
set lg_t2_contacts [$State classify_segment $lg_t2_seg [approach_dir_of $lg_t2_seg]]
set lg_t2_tasks [$State transition_eligible $lg_t2_contacts "T2" email $lg_none 2026-07-22]
assert_eq [dict get [lindex $lg_t2_tasks 0] task_state] "dispatchable" \
    "no start_date → drafting (T2) still dispatchable"

section "build_opts: stems come from the trimmed ready tasks"

# dispatch_ready trims each TID's ready tasks to --limit before
# build_opts. Per-stem tokens on the command line arrive as
# filter_stems; the runner must still receive only the trimmed stems.
set bo_tasks [list \
    [dict create stem alpha segment s1 _segment_dir /x/s1] \
    [dict create stem beta  segment s1 _segment_dir /x/s1]]
set bo_named {alpha beta gamma delta}
foreach bo_tid {T0 T1 T2} {
    set bo [[::spar::transitions::get $bo_tid] build_opts $bo_tasks {} $bo_named]
    assert_eq [dict get $bo stems] {alpha beta} \
        "$bo_tid: named stems do not widen the trimmed task list"
}

finish_tests
