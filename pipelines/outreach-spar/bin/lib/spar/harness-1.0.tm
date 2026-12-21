# spar::harness — TclOO base class plus Approach and Profile subclasses
# for harnessed Claude CLI sessions.
#
# A "harness" wraps a single claude session with the machinery the DbC
# contract requires: JSON invocation, credit-limit retry, session-resume
# for fix loops, per-stage cost ledger. The spar::ApproachHarness and
# spar::ProfileHarness subclasses supply the phase-specific
# validate_and_correct loop and orchestration.
#
package require spar::state
package require json
package require json::write
package require TclOO
package require logger
# vendor/ carries the modules this app depends on: a checkout runs as-is,
# and an upstream bump lands as a reviewable diff. deadman's home, man
# page, and full test suite live in the teatotal repository.
package require deadman
# coachman carries the generic claude-session harness base; spar::Harness
# below subclasses it. Authored and published in the questlog repository,
# which spar is the only consumer of so far, so a bump comes from there.
package require coachman


namespace eval spar {
    # Logger service for harness runtime output. Per-row context
    # (slug, phase) goes in the message body; logger adds the
    # timestamp, service tag, and level.
    variable harness_log [logger::init spar::harness]
}

package require spar::courier
package require spar::dealings

oo::class create spar::Harness {
    superclass coachman::Harness

    # spar::Harness is a thin subclass of the vendored coachman harness. coachman
    # owns the generic claude-session machinery (invoke/resume, credit-limit
    # recovery, stall-kill, cost cap, the fix-loop skeleton); spar supplies the
    # host-specific pieces coachman leaves injectable, plus its one domain method.

    # coachman's injected reach-ins, pointed at spar's own services. The
    # cost meter stays coachman's default: tallyman and anthropic-rates.tcl
    # sit beside the vendored module, so the cap is metered as shipped.
    method log_service {}         { return $::spar::harness_log }
    method claude_bin {}          { return [spar::find_tool claude] }

    # load_prompt - read confinement/<job>/<name>.md and apply __KEY__ →
    # value substitutions from subs. Replaces coachman's lookup, which
    # reads <prompt_root>/prompts/<name>.txt; the template is returned as
    # read, trailing newline included, as coachman returns it.
    method load_prompt {name subs} {
        set fd [open [file join [file dirname $::spar::root] confinement $name.md] r]
        set tmpl [read $fd]
        close $fd
        set map {}
        dict for {k v} $subs {
            lappend map "__${k}__" $v
        }
        return [string map $map $tmpl]
    }

    constructor {prompt_dir log_dir} {
        next $prompt_dir $log_dir
        my bounds_from_env $prompt_dir
    }

    # The process environment carries the cost cap and the stall timeout
    # for a caller that knows its own dispatch before meta.env exists (the
    # harness generates that directory itself, so nothing else can reach
    # the constructor first). meta.env is the more specific statement and
    # wins when it sets the key, which coachman's constructor has already
    # applied, so only a key meta.env lacks is read here; a value that is
    # not a number keeps the bound in force and says so, as coachman does
    # with meta.env's own.
    method bounds_from_env {prompt_dir} {
        set meta [dict create]
        if {[file exists [file join $prompt_dir meta.env]]} { set meta [my load_meta] }
        if {![dict exists $meta WORKER_COST_CAP_USD] && [info exists ::env(WORKER_COST_CAP_USD)]} {
            set cap $::env(WORKER_COST_CAP_USD)
            if {[string is double -strict $cap]} {
                my set_worker_cost_cap $cap
            } else {
                [my log_service]::warn \
                    "\[[my slug]\] WORKER_COST_CAP_USD='$cap' is not a number; keeping \$[my cost_cap]"
            }
        }
        if {![dict exists $meta STALL_TIMEOUT_SECS] && [info exists ::env(STALL_TIMEOUT_SECS)]} {
            set secs $::env(STALL_TIMEOUT_SECS)
            if {[string is double -strict $secs]} {
                my set_stall_timeout $secs
            } else {
                [my log_service]::warn \
                    "\[[my slug]\] STALL_TIMEOUT_SECS='$secs' is not a number; keeping [my stall_timeout]s"
            }
        }
    }

    # inject_courier: one courier cascade per contact fills both prompts,
    # __COURIER_SECTION__ in the author's brief (accounts header plus the
    # correspondence cascade) and __PRIOR_CORRESPONDENCE__ in the challenger
    # template. Runs in the harness so the slow `courier -A search` exec
    # parallelises across contacts instead of serialising in the dispatcher's
    # prepare loop, and so the lookup is as fresh as the draft it feeds.
    # When courier cannot run, both sections say so; an empty one reads as
    # no history (#102). This is spar's own concern and stays out of coachman.
    method inject_courier {prompt_path challenger_path name org email} {
        set hdr [spar::courier::accounts_block]
        if {$hdr eq ""} {
            set reason [spar::courier::not_run_reason]
            set blocks [spar::courier::not_run_blocks $reason]
            set section "\n\n[dict get $blocks author]"
            ${::spar::harness_log}::warn \
                "\[[my slug]\] \[phase: courier\] prefetch did not run: $reason"
        } else {
            set blocks [spar::courier::contact_blocks $name $org $email]
            set section "\n\n${hdr}[dict get $blocks author]"
        }
        set prompt [spar::read_file $prompt_path]
        set prompt [string map [list __COURIER_SECTION__ $section] $prompt]
        spar::write_file $prompt_path $prompt
        if {[file exists $challenger_path]} {
            set tpl [spar::read_file $challenger_path]
            set tpl [string map [list __PRIOR_CORRESPONDENCE__ [dict get $blocks prior]] $tpl]
            spar::write_file $challenger_path $tpl
        }
        ${::spar::harness_log}::info "\[[my slug]\] \[phase: courier\]"
    }
}

# Lightweight file helpers — used across harness scripts.
proc spar::read_file {path} {
    set fd [open $path r]
    set content [read $fd]
    close $fd
    return $content
}

proc spar::write_file {path content} {
    set fd [open $path w]
    puts -nonewline $fd $content
    close $fd
}

# session_model — the full model id a claude session ran on, from the
# init event of its stream-json transcript (#154); "" when the transcript
# is absent or carries no init event. Read here rather than through
# coachman, which parses the same event for session_id and drops the
# model.
proc spar::session_model {json_file} {
    if {![file exists $json_file]} { return "" }
    set fd [open $json_file r]
    try {
        while {[gets $fd line] >= 0} {
            if {![string match {*"init"*} $line]} continue
            if {[catch {
                set obj [::json::json2dict $line]
                expr {[dict getdef $obj type ""] eq "system"
                      && [dict getdef $obj subtype ""] eq "init"}
            } is_init] || !$is_init} continue
            return [dict getdef $obj model ""]
        }
    } finally {
        close $fd
    }
    return ""
}

# ── ApproachHarness class ─────────────────────────────────────────────

oo::class create spar::ApproachHarness {
    superclass spar::Harness
    variable State Outfile RosterEmail ContactName RosterOrg \
             MaxPasses ContactSummary ChallengerModel AuthorModel ContactNameMeta \
             Pass Verdict ProfilePath SegmentDir AppliedPatch

    constructor {prompt_dir log_dir} {
        next $prompt_dir $log_dir
        # The harness rewrites the approach file across fix attempts —
        # back-to-back rewrites can land within mtime granularity (1s)
        # and may keep the line-1 profile_hash unchanged, so neither
        # invalidator on approach_summary's cache fires reliably. Hold
        # a State for shared validation paths and use forget_approach
        # explicitly after each agent write that touched the outfile.
        set State [spar::State new]
    }
    destructor {
        if {[info exists State] && $State ne ""} {
            $State destroy
            set State ""
        }
    }
    method state {} { return $State }

    # DbC-Post loop for approach files. Per-call args are stashed as
    # instance vars so the validator and prompt-builder methods see
    # them; the retry skeleton lives in spar::Harness::run_fix_loop.
    method validate_and_correct {outfile roster_email contact_name {roster_organisation ""}} {
        set Outfile     $outfile
        set RosterEmail $roster_email
        set ContactName $contact_name
        set RosterOrg   $roster_organisation
        return [my run_fix_loop validate_approach_errors build_approach_fix_prompt]
    }

    # Path-form validate_approach parses fresh — appropriate because every
    # attempt follows an agent write to $Outfile.
    method validate_approach_errors {attempt} {
        return [spar::validate_approach $Outfile $RosterEmail $ContactName $RosterOrg]
    }

    method build_approach_fix_prompt {attempt hard error_text} {
        return [my load_prompt author/fix [dict create \
            ERROR_TEXT   $error_text \
            OUTFILE      $Outfile \
            ROSTER_EMAIL $RosterEmail]]
    }

    # Drop the State's approach cache after each agent rewrite so the
    # next validate_approach + the post-loop prepend_profile_hash call
    # both see fresh bytes.
    method after_resume {} {
        $State forget_approach $Outfile
    }

    # Mediated roster writes, A side: a validated approach may declare a
    # root roster_patch (send-time email backfill, exclusion). The harness
    # applies it; the worker writes no TSV. Rejections are logged, not
    # fatal: the approach itself passed validation, and the roster is
    # untouched on rejection.
    method apply_declarations {} {
        set roster_path [spar::roster_path_for_segment $SegmentDir]
        set stem [file rootname [file tail $Outfile]]
        foreach issue [spar::apply_approach_patch $Outfile $roster_path $stem $AppliedPatch] {
            ${::spar::harness_log}::warn \
                "\[[my slug]\] roster_patch rejected: [dict getdef $issue message ?]"
        }
        $State forget_approach $Outfile
    }

    # Which models wrote the draft and ran the challenger (#154), from
    # the init events of the author's first call and the first challenger
    # pass. The ids are the harness's to record: a line the author wrote
    # for either key is replaced, and a key whose transcript carries no
    # init event is left as it is.
    method stamp_models {} {
        if {![file exists $Outfile]} { return }
        foreach {key stage} {authored_model author-draft challenger_model challenger-pass1} {
            set model [spar::session_model "[my log_prefix]-${stage}.log.json"]
            if {$model eq ""} continue
            spar::_stamp_yaml_root $Outfile $key [spar::yaml_scalar $model]
        }
        $State forget_approach $Outfile
    }

    # Run the full A-phase pipeline. Returns 0 on success, 1 on failure.
    # The try/on-error wrapper turns an uncaught exception into a logged
    # FAIL line — without it, an exception in load_my_meta or any phase
    # method would propagate up to harness_run as "harness exited rc=…"
    # with no per-row context in the operator's log.
    method run {} {
        try {
            my load_my_meta
            my do_inject_courier
            if {[my do_author_draft]}             { return 1 }
            if {[my run_spar_loop]}               { return 1 }
            if {[my do_assembly]}                 { return 1 }
            if {[my do_post_assembly_validation]} { return 1 }
            my apply_declarations
            my stamp_models
            my do_summary
            return 0
        } on error {err opts} {
            my _fail \
                "FAIL ([my slug]): uncaught error in ApproachHarness::run — $err"
            return 1
        }
    }

    # Unpack meta.env into instance vars used by phase methods.
    # SEGMENT_DIR carries the contact's segment folder: the outfile sits
    # in the campaign's approach folder, which does not name the segment,
    # so the profile path cannot be derived from it.
    method load_my_meta {} {
        set meta [my load_meta]
        set MaxPasses        [dict get $meta MAX_PASSES]
        set Outfile          [dict get $meta OUTFILE]
        set ContactSummary   [dict get $meta CONTACT_SUMMARY]
        set ChallengerModel  [dict getdef $meta CHALLENGER_MODEL sonnet]
        set AuthorModel      [dict getdef $meta AUTHOR_MODEL \
            [expr {[info exists ::env(SPAR_AUTHOR_MODEL)] ? $::env(SPAR_AUTHOR_MODEL) : ""}]]
        set RosterEmail      [dict getdef $meta ROSTER_EMAIL ""]
        set RosterOrg        [dict getdef $meta ROSTER_ORGANISATION ""]
        set ContactNameMeta  [dict getdef $meta CONTACT_NAME ""]
        set ContactName      [string trim [lindex [split $ContactSummary |] 0]]
        set SegmentDir       [dict get $meta SEGMENT_DIR]
        set stem    [file rootname [file tail $Outfile]]
        set ProfilePath [spar::profile_path_for_stem $SegmentDir $stem]
        # The roster_patch an earlier run's harness applied, read before
        # this run's author writes: a stamp that appears later is the
        # author's copy of a sibling approach's (#209).
        set AppliedPatch [dict create roster_patch {}]
        if {[file exists $Outfile] \
                && ![catch {spar::read_approach_yaml $Outfile} prior] \
                && [spar::stamp_present $prior roster_patch_applied]} {
            dict set AppliedPatch roster_patch [dict getdef $prior roster_patch {}]
        }
    }

    # --model for the author's calls when the campaign's meta.env names
    # AUTHOR_MODEL or the environment names SPAR_AUTHOR_MODEL; empty
    # otherwise, which leaves the runner's own default in force.
    method author_model_args {} {
        if {![info exists AuthorModel] || $AuthorModel eq ""} { return {} }
        return [list --model $AuthorModel]
    }

    # Every call and resume of the author's session takes the author's
    # model unless the caller named one, so the fix loop's resumes and
    # the assembly resume run on it too; the challenger names its own.
    method call {stage log_file prompt args} {
        if {"--model" ni $args} { lappend args {*}[my author_model_args] }
        next $stage $log_file $prompt {*}$args
    }
    method resume {stage log_file prompt args} {
        if {"--model" ni $args} { lappend args {*}[my author_model_args] }
        next $stage $log_file $prompt {*}$args
    }

    method do_inject_courier {} {
        my inject_courier \
            [file join [my prompt_dir] author-draft.txt] \
            [file join [my prompt_dir] challenger-template.txt] \
            $ContactNameMeta $RosterOrg $RosterEmail
    }

    method do_author_draft {} {
        set slug       [my slug]
        set log_prefix [my log_prefix]
        set prompt_dir [my prompt_dir]

        ${::spar::harness_log}::info "\[$slug\] \[phase: drafting\]"
        ${::spar::harness_log}::info "\[$slug\] Author: drafting..."
        set author_draft_log "${log_prefix}-author-draft.log"
        set author_prompt [spar::read_file [file join $prompt_dir author-draft.txt]]

        if {[my call "author-draft" $author_draft_log $author_prompt]} {
            return 1
        }

        set draft_text [coachman::transcript_assistant_text "${author_draft_log}.json"]
        set draft [coachman::extract_between $draft_text "DRAFT_START" "DRAFT_END"]
        if {$draft eq ""} {
            my _fail "FAIL (no draft markers): $slug"
            return 1
        }
        set rationale [coachman::extract_between $draft_text "RATIONALE_START" "RATIONALE_END"]
        spar::write_file [file join $prompt_dir draft-current.txt] $draft
        spar::write_file [file join $prompt_dir rationale.txt] $rationale
        return 0
    }

    # The challenger runs fresh each pass (context-isolated) — call,
    # not resume. The author is the persistent harness; its session_id
    # is what the rev step resumes.
    method run_spar_loop {} {
        set slug       [my slug]
        set log_prefix [my log_prefix]
        set prompt_dir [my prompt_dir]

        set Pass 0
        set Verdict "REVISE"

        while {$Pass < $MaxPasses && $Verdict eq "REVISE"} {
            incr Pass
            ${::spar::harness_log}::info "\[$slug\] \[phase: challenger $Pass/$MaxPasses\]"
            ${::spar::harness_log}::info "\[$slug\] Challenger pass $Pass/$MaxPasses..."

            set challenger_template [spar::read_file [file join $prompt_dir challenger-template.txt]]
            set current_draft [spar::read_file [file join $prompt_dir draft-current.txt]]
            set challenger_prompt [string map [list \
                __DRAFT_PLACEHOLDER__ $current_draft \
                __TODAY__ [clock format [clock seconds] -format "%A %d %B %Y"] \
            ] $challenger_template]

            set challenger_log "${log_prefix}-challenger-pass${Pass}.log"
            if {[my call "challenger-pass${Pass}" $challenger_log $challenger_prompt --model $ChallengerModel]} {
                return 1
            }

            file copy -force $challenger_log [file join $prompt_dir "challenger-pass${Pass}.txt"]

            set challenger_text [spar::read_file $challenger_log]
            set Verdict ""
            foreach line [split $challenger_text \n] {
                if {[string match "VERDICT:*" $line]} {
                    set Verdict [string trim [string range $line 8 end]]
                }
            }
            if {$Verdict eq ""} { set Verdict "REVISE" }

            if {$Verdict eq "DONE"} {
                ${::spar::harness_log}::info "\[$slug\] Challenger pass $Pass: DONE"
                break
            }

            ${::spar::harness_log}::info "\[$slug\] \[phase: revising $Pass\]"
            ${::spar::harness_log}::info "\[$slug\] Challenger pass $Pass: REVISE — author revising..."

            set author_rev_log "${log_prefix}-author-rev${Pass}.log"
            set challenger_feedback [spar::read_file [file join $prompt_dir "challenger-pass${Pass}.txt"]]

            set rev_prompt [my load_prompt author/revise [dict create \
                PASS                $Pass \
                CHALLENGER_FEEDBACK $challenger_feedback]]

            spar::write_file [file join $prompt_dir "author-rev${Pass}.txt"] $rev_prompt

            if {[my resume "author-rev${Pass}" $author_rev_log $rev_prompt]} {
                return 1
            }

            set rev_text [coachman::transcript_assistant_text "${author_rev_log}.json"]
            set revised_draft [coachman::extract_between $rev_text "DRAFT_START" "DRAFT_END"]
            if {$revised_draft ne ""} {
                spar::write_file [file join $prompt_dir draft-current.txt] $revised_draft
            }
            set revised_rationale [coachman::extract_between $rev_text "RATIONALE_START" "RATIONALE_END"]
            if {$revised_rationale ne ""} {
                spar::write_file [file join $prompt_dir rationale.txt] $revised_rationale
            }
        }
        return 0
    }

    method do_assembly {} {
        set slug       [my slug]
        set log_prefix [my log_prefix]
        set prompt_dir [my prompt_dir]

        ${::spar::harness_log}::info "\[$slug\] \[phase: assembling\]"
        ${::spar::harness_log}::info "\[$slug\] Author: assembling..."

        set all_challenger ""
        for {set r 1} {$r <= $Pass} {incr r} {
            set cfile [file join $prompt_dir "challenger-pass${r}.txt"]
            if {[file exists $cfile]} {
                append all_challenger "\n### A2 Response $r\n\n[spar::read_file $cfile]\n"
            }
        }
        set all_revisions ""
        for {set r 1} {$r <= $Pass} {incr r} {
            set rev_log "${log_prefix}-author-rev${r}.log"
            if {[file exists $rev_log]} {
                set rev_draft [coachman::extract_between [coachman::transcript_assistant_text "${rev_log}.json"] "DRAFT_START" "DRAFT_END"]
                if {$rev_draft ne ""} {
                    append all_revisions "\n### A1 Draft [expr {$r + 1}]\n\n$rev_draft\n"
                }
            }
        }

        set initial_draft [coachman::extract_between [coachman::transcript_assistant_text "${log_prefix}-author-draft.log.json"] "DRAFT_START" "DRAFT_END"]
        set final_draft [spar::read_file [file join $prompt_dir draft-current.txt]]

        set assembly_prompt [my load_prompt author/assembly [dict create \
            CONTACT_SUMMARY  $ContactSummary \
            INITIAL_DRAFT    $initial_draft \
            CHALLENGER_MODEL $ChallengerModel \
            ALL_CHALLENGER   $all_challenger \
            ALL_REVISIONS    $all_revisions \
            FINAL_DRAFT      $final_draft \
            OUTFILE          $Outfile]]

        set appendix_path [file join $prompt_dir appendix-assembly.txt]
        if {[file exists $appendix_path]} {
            set appendix_text [spar::read_file $appendix_path]
            if {[string trim $appendix_text] ne ""} {
                append assembly_prompt "\n\n$appendix_text"
            }
        }

        set assembly_log "${log_prefix}-author-assembly.log"
        spar::write_file [file join $prompt_dir assembly.txt] $assembly_prompt

        # DbC-Pre: pre-conditions for assembly are that the upstream
        # draft / spar / revision logs all exist and are non-empty.
        # Assert rather than trust.
        set required_logs [list "${log_prefix}-author-draft.log"]
        for {set r 1} {$r <= $Pass} {incr r} {
            lappend required_logs "${log_prefix}-challenger-pass${r}.log"
        }
        set rev_passes [expr {$Verdict eq "DONE" ? $Pass - 1 : $Pass}]
        for {set r 1} {$r <= $rev_passes} {incr r} {
            lappend required_logs "${log_prefix}-author-rev${r}.log"
        }
        foreach lg $required_logs {
            if {![file exists $lg]} {
                my _fail "FAIL (DbC-Pre: assembly precondition log missing: $lg): $slug"
                return 1
            }
            if {[file size $lg] == 0} {
                my _fail "FAIL (DbC-Pre: assembly precondition log empty: $lg): $slug"
                return 1
            }
        }
        if {[my resume "assembly" $assembly_log $assembly_prompt]} {
            return 1
        }
        return 0
    }

    # DbC-Post pair for the assembly call. validate_and_correct runs
    # spar::validate_approach on the file the agent just wrote; on
    # error it resumes the agent with the specific failure (the "blame
    # the renter" half of the contract). When Outfile is missing
    # (assembly silently produced nothing), fall through — do_summary
    # will warn.
    method do_post_assembly_validation {} {
        if {![file exists $Outfile]} { return 0 }
        if {[my validate_and_correct $Outfile $RosterEmail $ContactName $RosterOrg]} {
            return 1
        }
        # profile_hash linkage (#63): prepend AFTER validation passes.
        # Doing it here (not via the prompt) keeps the agent's attention
        # budget on the message and guarantees the position discipline
        # (line 1) without trusting the agent to follow it.
        if {[file exists $ProfilePath]} {
            spar::prepend_profile_hash $Outfile $ProfilePath
        }
        return 0
    }

    method do_summary {} {
        set slug       [my slug]
        set total_cost [my cost_total]

        if {![file exists $Outfile]} {
            ${::spar::harness_log}::warn "WARN: $slug completed but $Outfile not found (cost=\$$total_cost)"
            return
        }
        ${::spar::harness_log}::info "DONE: $slug ($Pass pass(es), verdict=$Verdict, cost=\$$total_cost)"

        # response_likelihood is written into the approach YAML by the
        # assembly agent (a root key, per confinement/author/procedure.md §6); it is
        # campaign-bound and does not go to the segment's shared roster.
        # No roster write-back here.
    }
}

# ── ProfileHarness class ──────────────────────────────────────────────

oo::class create spar::ProfileHarness {
    superclass spar::Harness

    variable State Outfile RosterPath SweepPath RequiredSkills Stem \
             ContactLinkedin ContactName ContactOrg ContactEmail \
             OutfilePreexisted OutfileSnapshot CampaignFile Applied \
             StaleAtPrepare

    # Profile workers run under an explicit allow-list instead of
    # skip-permissions, so a research delegation can only reach the
    # read-only Explore subagent (which cannot cascade); a full-tool/null
    # Agent spawn fails to match Agent(Explore) and the deep-research swarm
    # is denied. This closes the 270-subagent runaway (#132). dontAsk makes
    # the allow-list non-interactive: a tool outside it is denied, not
    # prompted, so an unattended run never stalls.
    method permission_args {} {
        return [list \
            --permission-mode dontAsk \
            --allowedTools "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep,ToolSearch,TodoWrite,Skill,Bash,Agent(Explore),SendMessage" \
            --disallowedTools "Agent(general-purpose),Agent(claude),Agent(general),Workflow,Skill(deep-research),Skill(ot:build-dossier)"]
    }

    # Override the generic continuation prompt with the research-specific one:
    # a profile interrupted mid-research should resume its research, not stop
    # (the inverse of do_finalise_after_cost_kill, which stops it). load_my_meta
    # runs before do_profile_call, so Stem/Outfile are set by the time a
    # usage-window block can fire.
    method continuation_prompt {stage} {
        return [my load_prompt profiler/continue [dict create \
            STEM $Stem OUTFILE $Outfile]]
    }

    method state {} {
        if {![info exists State] || $State eq ""} {
            set State [spar::State new]
        }
        return $State
    }

    destructor {
        if {[info exists State] && $State ne "" && [info commands $State] ne ""} {
            $State destroy
        }
    }

    # Load the current roster row for this slug. Used by both validation
    # and the masked-email sanitiser.
    method _roster_row {roster_path slug} {
        if {![file exists $roster_path]} { return [dict create] }
        foreach r [spar::load_roster $roster_path] {
            if {[dict getdef $r stem ""] eq $slug} { return $r }
        }
        return [dict create]
    }

    # DbC-Post: if the agent wrote a masked email (e.g. "b***@foo.com") to
    # the roster, blank the field. A masked address is worse than empty —
    # it inflates "has email" counts and propagates into approach files.
    # The harness runs as a coroutine on the one thread the pool and the
    # front-end share, so the roster write is already serialised against
    # every other job; blank the field by calling spar::update_roster_field
    # directly rather than marshalling a report across threads.
    method sanitise_roster_email {roster_path slug} {
        if {![file exists $roster_path]} { return }
        foreach row [spar::load_roster $roster_path] {
            if {[dict getdef $row stem ""] ne $slug} continue
            set email [string trim [dict getdef $row email ""]]
            if {[spar::is_masked_email $email]} {
                ${::spar::harness_log}::warn "\[[my slug]\] Guardrail: blanked masked email '$email' in roster"
                if {[catch {
                    spar::update_roster_field $roster_path \
                        stem $slug email ""
                } err]} {
                    ${::spar::harness_log}::warn \
                        "\[[my slug]\] roster blank failed for stem=$slug: $err"
                }
            }
        }
    }

    # DbC-Post loop for profile files. Per-call args stashed as instance
    # vars; retry skeleton lives in spar::Harness::run_fix_loop. The
    # required_skills list (the `required` entries of segment.yaml's
    # platforms map) opts into the §4.3/§4.4 mandatory-skill audit per
    # skill named.
    method validate_and_correct {outfile roster_path required_skills} {
        set Outfile        $outfile
        set RosterPath     $roster_path
        set RequiredSkills $required_skills
        return [my run_fix_loop validate_profile_errors build_profile_fix_prompt]
    }

    method validate_profile_errors {attempt} {
        set slug [my slug]
        set row  [my _roster_row $RosterPath $slug]
        # A missing file is normally the missing-profile fault (feeds the
        # missing-profile branch in build_profile_fix_prompt; the next
        # iteration re-validates the rewritten file). An excluded row is
        # softer: SPAR-P §5.4 asks for a short exclusion profile recording
        # why, but historical exclusions predate that requirement, so an
        # absent file next to a date_excluded row warns rather than loops
        # the worker.
        if {![file exists $Outfile]} {
            if {[spar::_roster_field_current $row date_excluded] ne ""} {
                return [list [dict create severity warning \
                    code exclusion_profile_missing \
                    message "Excluded row has no profile document; SPAR-P §5.4 asks for a short exclusion profile recording why"]]
            }
            return [list [dict create severity error code missing_profile \
                          message "The profile file was not written to $Outfile"]]
        }
        # Mediated roster and census writes: apply the deliverable's
        # declarations (star sync, one-shot roster_patch, rows_new,
        # sources_new) before validating, so validation sees the roster
        # the declaration produced. Runs on every attempt and is idempotent:
        # a fix-loop resume that edits the declaration gets it applied on
        # the re-validate. Rejections join the error list and drive the
        # same fix loop. Whether a declaration has landed is the harness's
        # own record (Applied), not the deliverable's stamp (#209).
        set errors [spar::apply_roster_patch $Outfile $RosterPath $Stem $SweepPath $Applied]
        set patched [expr {[llength $errors] == 0}]
        if {$patched} {
            my _record_applied
            set row [my _roster_row $RosterPath $slug]
        }
        # Once the declarations are on the row, a dependent_data snapshot
        # that still disagrees with it is this run's own defect, not
        # drift: left as validate_profile's warning, the row would read
        # PROFILE_STALE the moment it lands, and T3 would re-profile it
        # (#192). Against a row the patch could not reach, the comparison
        # proves nothing, so it stays a warning there.
        foreach issue [spar::validate_profile $Outfile $row $slug] {
            if {$patched && [string match stale_* [dict get $issue code]]} {
                dict set issue severity error
                dict append issue message " — the snapshot must equal the roster row this run leaves (SPAR-P §5.3): if the profile's value is right, declare it in roster_patch; if the roster's is, snapshot that"
            }
            lappend errors $issue
        }
        # A gated row (SPAR-P §4.3) has no profile: the worker's file
        # carries only the front matter that excludes the row, and once
        # that is applied the roster row is the record.
        if {[llength $errors] == 0 \
                && [string trim [dict getdef $row date_excluded ""]] ne "" \
                && [spar::profile_body $Outfile] eq ""} {
            file delete $Outfile
            ${::spar::harness_log}::info "\[$slug\] no profile: the no_profile_without checks found nothing"
            return {}
        }
        # Segment-scoped roster checks reach this harness via
        # contact_name match — within-segment duplicates and
        # shared-inbox collisions surface here for resume.
        set my_cname [string trim [dict getdef $row contact_name ""]]
        set segment_dir [file rootname $RosterPath]
        if {$my_cname ne ""} {
            if {[catch {[my state] classify_segment $segment_dir \
                    [expr {$CampaignFile ne "" \
                        ? [spar::approach_dir_for_campaign $CampaignFile] : ""}]} seg_contacts]} {
                set seg_contacts {}
            }
            foreach ri [spar::validate_roster $seg_contacts] {
                if {[dict get $ri severity] ne "error"} continue
                if {[dict get $ri contact_name] ne $my_cname} continue
                lappend errors $ri
            }
        }
        # Issue #76: transcript-based audit. Skipped when the segment's
        # platforms map has no required entry, the row is excluded, or
        # session_id was never captured.
        if {[llength $RequiredSkills] > 0 \
                && [string trim [dict getdef $row date_excluded ""]] eq "" \
                && [my session_id] ne ""} {
            foreach ai [spar::audit_skills_in_transcript \
                            [my session_id] $RequiredSkills $my_cname] {
                lappend errors $ai
            }
        }
        return $errors
    }

    method build_profile_fix_prompt {attempt hard error_text} {
        if {[llength $hard] == 1 && [dict get [lindex $hard 0] code] eq "missing_profile"} {
            return [my load_prompt profiler/fix-missing [dict create OUTFILE $Outfile]]
        }
        return [my load_prompt profiler/fix-validation [dict create \
            AUDIT_PREAMBLE [my build_audit_preamble $hard] \
            SLUG           [my slug] \
            ERROR_TEXT     $error_text \
            OUTFILE        $Outfile]]
    }

    # When the §4.3/§4.4 audit fires, prepend a high-priority instruction
    # so the agent does not bury the skill invocation under the rest of
    # the error bag.
    method build_audit_preamble {hard} {
        set audit_present {}
        foreach e $hard {
            set c [dict get $e code]
            if {[string match *_lookup_missing $c]} {
                lappend audit_present [string range $c 0 end-15]
            }
        }
        if {[llength $audit_present] == 0} { return "" }
        set parts {}
        foreach p $audit_present {
            lappend parts "fetch and parse the $p profile per SPAR-P §4.3, reading [file join [file dirname $::spar::root] knowledge $p.md] first, using the $p skill available in this environment (Skill tool)"
        }
        return "FIRST: [join $parts { AND }]. Then re-derive any front-matter fields whose values depend on that data (star_rating, yield).\n\n"
    }

    # Override: include the first error message in the failure line.
    method report_fix_failure {hard max_fix} {
        set msg [dict get [lindex $hard 0] message]
        my _fail "FAIL (validation failed after $max_fix retries): [my slug] — $msg"
    }

    # Run the full P-phase pipeline. Returns 0 on success, 1 on failure.
    # The try/on-error wrapper logs uncaught exceptions as a FAIL line
    # so the operator sees a per-row outcome instead of a generic
    # "harness exited rc=…" from harness_run.
    method run {} {
        try {
            my load_my_meta
            # A re-profile row is queued on a stale snapshot, and the row
            # can be corrected while it waits; a profile that agrees with
            # its row by now has nothing to re-profile (#193).
            if {[my _profile_current]} { return [my _done_current] }
            if {[my inject_prefetch]} { return 1 }
            # do_profile_call returns one of four codes:
            #   0 — turn closed cleanly
            #   1 — hard failure (no usable product)
            #   2 — turn cut short by an EXTERNAL kill / truncation; the
            #       disk product may still hold real work, so fall through
            #       to validate it (FM-HARNESS-2): a complete profile lands
            #       DONE, a partial one surfaces missing_profile and the fix
            #       loop resumes the captured session.
            #   3 — DELIBERATE budget kill (cost cap). The watchdog SIGTERM
            #       lands after the costly research and the profile body are
            #       written but typically before the cheap finalisation the
            #       prompt orders last (the roster star_rating write and the
            #       YAML front matter). Resuming the *research* would re-spend
            #       the budget the cap bounds (#139); resuming only to
            #       FINALISE does no research, so it is cheap and recovers the
            #       near-total spend instead of discarding it. do_finalise_-
            #       after_cost_kill does that single bounded resume, then the
            #       product is validated below like any other run.
            set pc [my do_profile_call]
            if {$pc == 1} { return 1 }
            if {$pc == 3} { my do_finalise_after_cost_kill }
            # Truth-check (#181): a run that left a pre-existing outfile
            # byte-identical goes to the requeue path, not to validation,
            # which a stale file passes. The question is whether this run
            # produced new bytes, so how the turn ended does not change
            # the answer: a clean close and a cut-short one (2) are both
            # judged on what landed. A cost kill (3) is exempt, having
            # just resumed to finalise, and its own product is the
            # verdict. A re-profile worker that judged the profile current
            # and wrote nothing is right when the row now agrees (#193).
            if {$pc in {0 2} && [my _outfile_untouched]} {
                if {[my _profile_current]} { return [my _done_current] }
                return [my _request_requeue]
            }
            # DbC-Post: sanitise masked emails written to the roster, then
            # run validate_profile on the front matter and roster-row
            # invariants.
            my sanitise_roster_email $RosterPath [my slug]
            if {[my validate_and_correct $Outfile $RosterPath $RequiredSkills]} { return 1 }
            my stamp_authored_model
            my do_summary
            return 0
        } on error {err opts} {
            my _fail \
                "FAIL ([my slug]): uncaught error in ProfileHarness::run — $err"
            return 1
        }
    }

    method load_my_meta {} {
        set meta [my load_meta]
        set Outfile      [dict get $meta OUTFILE]
        set RosterPath   [dict get $meta ROSTER_PATH]
        set SweepPath    [dict getdef $meta SWEEP_PATH ""]
        set CampaignFile [dict getdef $meta CAMPAIGN_FILE ""]
        set Stem         [dict get $meta STEM]
        set RequiredSkills [dict getdef $meta REQUIRED_SKILLS ""]
        set ContactLinkedin [dict getdef $meta CONTACT_LINKEDIN ""]
        set ContactName  [dict getdef $meta CONTACT_NAME ""]
        set ContactOrg   [dict getdef $meta CONTACT_ORG ""]
        set ContactEmail [dict getdef $meta CONTACT_EMAIL ""]
        set StaleAtPrepare [dict getdef $meta PROFILE_STALE 0]
        # Snapshot for the post-call truth-check (#181). Bytes, not
        # mtime: consecutive runs can land within mtime granularity (1s),
        # per the ApproachHarness constructor note.
        set OutfilePreexisted [file exists $Outfile]
        set OutfileSnapshot \
            [expr {$OutfilePreexisted ? [spar::read_file $Outfile] : ""}]
        # What of the deliverable's declarations has landed (#209). A
        # stamp the file carries before the worker's turn was written by
        # an earlier run's harness; one that appears during the turn is
        # the worker's copy of a sibling's, and counts for nothing. The
        # stamp covers only what that file declared: a prior profile with
        # no rows_new or sources_new leaves this run's free to land.
        set Applied [dict create roster_patch {} appended 0]
        if {$OutfilePreexisted} {
            set fm [spar::read_profile_front_matter $Outfile]
            if {[spar::stamp_present $fm roster_patch_applied]} {
                set appended [expr {[llength [dict getdef $fm rows_new {}]] > 0
                    || [llength [dict getdef $fm sources_new {}]] > 0}]
                set Applied [dict create \
                    roster_patch [dict getdef $fm roster_patch {}] \
                    appended $appended]
            }
        }
    }

    # After a clean apply: the declared roster_patch is on the row, and
    # declared rows_new and sources_new are appended. A fix turn that
    # later corrects or adds a roster_patch key gets that key applied.
    method _record_applied {} {
        set fm [spar::read_profile_front_matter $Outfile]
        if {$fm eq ""} { return }
        dict set Applied roster_patch [dict merge \
            [dict get $Applied roster_patch] [dict getdef $fm roster_patch {}]]
        if {[llength [dict getdef $fm rows_new {}]] \
                || [llength [dict getdef $fm sources_new {}]]} {
            dict set Applied appended 1
        }
    }

    # 1 when the row was dispatched to re-profile a stale snapshot
    # (PROFILE_STALE in meta.env) and the snapshot now agrees with the
    # roster row. A row built by stem over a current profile carries no
    # flag, so it is never cut short here.
    method _profile_current {} {
        if {![info exists StaleAtPrepare] || !$StaleAtPrepare} { return 0 }
        if {![file exists $Outfile]} { return 0 }
        set row [my _roster_row $RosterPath $Stem]
        if {[dict size $row] == 0} { return 0 }
        return [expr {![spar::_profile_is_stale $Outfile $row]}]
    }

    method _done_current {} {
        ${::spar::harness_log}::info \
            "DONE: [my slug] (profile agrees with the roster row; nothing to re-profile, cost=\$[my cost_total])"
        return 0
    }

    # A re-profile row's outfile already exists, so "the run closed
    # cleanly and a valid file sits at Outfile" does not prove the worker
    # wrote anything: a worker that ends its turn parked on a background
    # fetch leaves the old file to pass validation and lands a false
    # DONE (#181).
    method _outfile_untouched {} {
        if {!$OutfilePreexisted} { return 0 }
        if {![file exists $Outfile]} { return 0 }
        return [string equal [spar::read_file $Outfile] $OutfileSnapshot]
    }

    # First occurrence: drop a marker in the prompt dir (which a requeued
    # row reuses) and return 4. harness_run maps 4 to a failed report
    # carrying PROFILE_UNTOUCHED_RETRY, and spar::Dispatcher::on_failed
    # requeues the row at the queue tail, so the retry runs after the
    # congestion that starved this attempt has drained. Marker present
    # means this run WAS the retry: hard FAIL, no loop.
    method _request_requeue {} {
        set marker [file join [my prompt_dir] retry.marker]
        if {[file exists $marker]} {
            my _fail "FAIL (profile untouched after requeue): [my slug] — $Outfile not written (cost=\$[my cost_total])"
            return 1
        }
        spar::write_file $marker \
            "attempt 1 session_id [my session_id]\n"
        ${::spar::harness_log}::info \
            "RETRY: [my slug] profile untouched by this run, requeued to queue tail (cost=\$[my cost_total])"
        return 4
    }

    # inject_prefetch (skillbooks#182) — build __PREFETCH_SECTION__ in
    # prompt.txt from what the dispatcher can fetch ahead of the worker.
    # Two sources, joined into the one substitution the placeholder's
    # platform-neutral name was chosen for.
    #
    # LinkedIn: the one platform with a cacheable parse worth fetching
    # ahead, and the one whose cost model makes the saved fetch matter.
    #
    # Prior dealings: the contact's own messages to us, which the rating
    # rubrics weigh and the worker has no other way to reach. Filtered to
    # their side of the correspondence and silent when there is none, so
    # what arrives is conduct and never our engagement state; the
    # properties that hold that line live in spar::dealings, not here.
    # A miss costs a tenth of a second against the local index, so it
    # runs for every row rather than on a condition.
    # Runs here so the wait sits in Tcl, inside the overseer's fair
    # queue, before any token is spent; a worker-side fetch under a
    # saturated queue outlives its foreground window instead. The
    # worker reads the parse as text and skips its own fetch, and a
    # successful injection drops `linkedin` from the §4.3 transcript
    # audit's required-skill list: the harness satisfied the
    # requirement itself, so there is nothing left for the transcript
    # check to find.
    # Failure splits on the serialiser's exit code (#184). Exit 78 is
    # its environment code: no browser path at all, overseer absent
    # and standalone impossible. The worker's own §4.3 fetch runs the
    # same binary on the same host, so its turn is guaranteed waste
    # and the row fails here, before any token is spent. Every other
    # failure (65 skill error, 66 rate wall, 75 lock wait, 124 timeout
    # kill) is a transient the truth-check and queue-tail requeue
    # already bound:
    # the section stays empty, the warn names the exit code, and the
    # worker fetches live with the audit unchanged. Returns 1 on the
    # hard failure, 0 otherwise. The outer `timeout 600` bounds a hung
    # serialiser; the overseer queue wait it allows for is minutes,
    # not seconds.
    method inject_prefetch {} {
        set prompt_path [file join [my prompt_dir] prompt.txt]
        set sections {}
        set section ""
        if {$ContactLinkedin ne "" && [auto_execok browser-serialiser] ne ""} {
            ${::spar::harness_log}::info \
                "\[[my slug]\] \[phase: linkedin prefetch\]"
            set cmd [auto_execok browser-serialiser]
            lappend cmd linkedin.com/parse-profile $ContactLinkedin
            # GNU timeout is absent on stock macOS; the bound is optional.
            set tmo [auto_execok timeout]
            if {$tmo ne ""} { set cmd [list {*}$tmo 600 {*}$cmd] }
            if {[catch {
                spar::pool_exec {*}$cmd
            } out copts]} {
                set ec [dict getdef $copts -errorcode {}]
                set ecode [expr {[lindex $ec 0] eq "CHILDSTATUS"
                                 ? [lindex $ec 2] : ""}]
                if {$ecode eq "78"} {
                    my _fail "FAIL (no browser path, browser-serialiser exit 78: overseer absent and standalone unavailable): [my slug]"
                    return 1
                }
                ${::spar::harness_log}::warn \
                    "\[[my slug]\] linkedin prefetch failed (exit ${ecode}; worker fetches live): $out"
            } else {
                set RequiredSkills \
                    [lsearch -all -inline -not -exact $RequiredSkills linkedin]
                set section "\n\n## LinkedIn — prefetched by dispatcher\n\nThe linkedin skill's parse-profile output for $ContactLinkedin, fetched just before this session started. Treat it as your §4.3 LinkedIn lookup; a re-fetch would only repeat the browser queue wait.\n\n\$ browser-serialiser linkedin.com/parse-profile $ContactLinkedin\n[string trim $out]\n"
            }
        }
        if {$section ne ""} { lappend sections $section }
        set dealings [spar::dealings::inbound_block \
            $ContactName $ContactOrg $ContactEmail]
        if {$dealings ne ""} { lappend sections $dealings }
        set prompt [spar::read_file $prompt_path]
        set prompt [string map \
            [list __PREFETCH_SECTION__ [join $sections ""]] $prompt]
        spar::write_file $prompt_path $prompt
        return 0
    }

    # DbC-Pre: roster integrity for this segment was validated at
    # spar::p::_run_segment entry (load_roster enforces field-count
    # assertion; required input files existence-checked there). The
    # agent inherits a roster known to be well-formed.
    method do_profile_call {} {
        set slug       [my slug]
        set log_prefix [my log_prefix]
        set prompt_dir [my prompt_dir]

        ${::spar::harness_log}::info "\[$slug\] \[phase: researching\]"
        ${::spar::harness_log}::info "\[$slug\] Profile: researching..."
        set draft_log "${log_prefix}-profile.log"
        set prompt [spar::read_file [file join $prompt_dir prompt.txt]]
        return [my call "profile" $draft_log $prompt]
    }

    # do_finalise_after_cost_kill — recover a cost-cap-killed profile worker.
    # The watchdog SIGTERM lands after the costly research and the profile
    # body are written but before the cheap finalisation (the YAML front
    # matter, which the prompt orders last and which carries star_rating
    # for the applier to sync), so discarding the worker loses near-all
    # the spend and leaves a body-only profile with no front matter that
    # the validator rejects. coachman's finalise_resume does the single
    # bounded resume under the cap plus its headroom, with a self-contained
    # finalise prompt that does no research, so it cannot re-spend the
    # research budget; absent a captured session it warns and resumes
    # nothing. The post-profile validate_and_correct in run() is the
    # verdict either way: a now-complete profile lands DONE, a
    # still-partial one resumes to be fixed.
    method do_finalise_after_cost_kill {} {
        if {[my session_id] ne ""} {
            ${::spar::harness_log}::info \
                "\[[my slug]\] \[phase: finalising (post cost-cap)\]"
        }
        my finalise_resume finalise "[my log_prefix]-finalise.log" \
            [my load_prompt profiler/finalise [dict create \
                STEM        $Stem \
                OUTFILE     $Outfile \
                ROSTER_PATH $RosterPath]]
    }

    # The model that researched and wrote the profile (#154), from the
    # init event of the profile call. Stamped after validation, so a
    # gated row whose file the fix loop deleted has nothing to stamp; a
    # line the worker wrote for the key is replaced.
    method stamp_authored_model {} {
        if {![file exists $Outfile]} { return }
        set model [spar::session_model "[my log_prefix]-profile.log.json"]
        if {$model eq ""} { return }
        spar::_stamp_front_matter $Outfile authored_model [spar::yaml_scalar $model]
    }

    method do_summary {} {
        set total_cost [my cost_total]
        ${::spar::harness_log}::info "DONE: [my slug] (cost=\$$total_cost)"
    }
}

# ── SweepHarness class ────────────────────────────────────────────────

oo::class create spar::SweepHarness {
    superclass spar::Harness

    variable Outfile RosterPath SweepPath SegmentDir SegmentKey \
             SourceName Round Model Applied

    # Same allow-list as the profile worker, for the same reason: a
    # discovery session that could spawn full-tool agents turns one
    # source into a research swarm (#132). Enumeration is the work here,
    # and the read-only Explore subagent covers the one legitimate
    # delegation (isolating a large page from the session's context).
    method permission_args {} {
        return [list \
            --permission-mode dontAsk \
            --allowedTools "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep,ToolSearch,TodoWrite,Skill,Bash,Agent(Explore),SendMessage" \
            --disallowedTools "Agent(general-purpose),Agent(claude),Agent(general),Workflow,Skill(deep-research),Skill(ot:build-dossier)"]
    }

    # Run one source end to end. Returns 0 on success, 1 on failure.
    #
    # A cost-cap kill (3) or an external kill (2) is not discarded: the
    # deliverable on disk is the verdict, and the fix loop resumes the
    # captured session to finish it, which is cheap next to reading the
    # source again. The sweep file is written only after the rows land, so
    # a source whose batch never applied keeps the status it had and the
    # next round re-dispatches it.
    method run {} {
        try {
            my load_my_meta
            if {[my do_sweep_call] == 1} { return 1 }
            if {[my validate_and_correct]} { return 1 }
            spar::update_source_status $SweepPath $SourceName [my declared_status]
            foreach {fmkey field} {source_control control source_probe probe} {
                set v [string trim [string map {\n " " \t " "} \
                    [dict getdef [my front_matter] $fmkey ""]]]
                if {$v eq ""} continue
                if {$field eq "probe" && ![regexp {\(round \d+\)} $v]} {
                    # T0 skips an unreachable source only for the round
                    # that probed it; this stamp is what it reads.
                    append v " (round $Round)"
                }
                spar::update_source_field $SweepPath $SourceName $field $v
            }
            my record_round
            my record_escapes
            my do_summary
            return 0
        } on error {err opts} {
            my _fail \
                "FAIL ([my slug]): uncaught error in SweepHarness::run — $err"
            return 1
        }
    }

    method load_my_meta {} {
        set meta [my load_meta]
        set Outfile    [dict get $meta OUTFILE]
        set RosterPath [dict get $meta ROSTER_PATH]
        set SweepPath  [dict get $meta SWEEP_PATH]
        set SegmentDir [dict get $meta SEGMENT_DIR]
        set SegmentKey [dict get $meta SEGMENT_KEY]
        set SourceName [dict get $meta SOURCE_NAME]
        set Round      [dict getdef $meta SWEEP_ROUND 1]
        # S is Sonnet-tier (methodology/spar.md, "Model assignment"); a
        # meta.env written without MODEL keeps that tier rather than
        # promoting the sweep to a dearer one.
        set Model      [dict getdef $meta MODEL sonnet]
        # Read before the worker's turn (#228, as #209): a stamp that
        # appears during the turn is the worker's copy of a sibling's.
        set Applied 0
        if {[file exists $Outfile]} {
            set Applied [spar::stamp_present \
                [spar::read_profile_front_matter $Outfile] sweep_batch_applied]
        }
    }

    method do_sweep_call {} {
        ${::spar::harness_log}::info "\[[my slug]\] \[phase: sweeping $SourceName\]"
        set prompt [spar::read_file [file join [my prompt_dir] prompt.txt]]
        return [my call "sweep" "[my log_prefix]-sweep.log" $prompt \
            --model $Model]
    }

    # DbC-Post loop. The validator applies as it validates: the worker
    # declares rows, spar::apply_sweep_batch is the process that writes
    # them, and its rejections are the fix loop's error list.
    method validate_and_correct {} {
        return [my run_fix_loop validate_sweep_errors build_sweep_fix_prompt]
    }

    method validate_sweep_errors {attempt} {
        set issues [spar::apply_sweep_batch $Outfile $RosterPath $SegmentKey $Applied]
        if {[llength [my hard_errors_from $issues]] == 0} { set Applied 1 }
        return $issues
    }

    method build_sweep_fix_prompt {attempt hard error_text} {
        return [my load_prompt sweeper/fix [dict create \
            ERROR_TEXT $error_text \
            OUTFILE    $Outfile]]
    }

    method report_fix_failure {hard max_fix} {
        my _fail "FAIL (sweep return rejected after $max_fix retries): [my slug] — [dict get [lindex $hard 0] message]"
    }

    method front_matter {} {
        set fm [spar::read_profile_front_matter $Outfile]
        return [expr {$fm eq "" ? [dict create] : $fm}]
    }

    # The status the sweep file carries after this worker, flattened to
    # one line: a status is one line of a YAML mapping, and the applier
    # has already accepted its base token.
    method declared_status {} {
        set s [dict getdef [my front_matter] source_status ""]
        return [string trim [string map {\n " " \t " "} $s]]
    }

    # This source's contribution to round <n>, merged by
    # spar::append_sweep_round. One worker holds one source and neither
    # front end has a batch-end hook, so each worker writes its own part
    # and the merge keyed by round number assembles them.
    method record_round {} {
        set fm [my front_matter]
        set rows [llength [dict getdef $fm rows_new {}]]
        set recon [string trim [dict getdef $fm reconciliation ""]]
        set surprises {}
        foreach entry [dict getdef $fm sweep_feedback {}] {
            set note [string trim [dict getdef $entry note ""]]
            if {$note eq ""} continue
            lappend surprises "[dict getdef $entry kind observation] ($SourceName): [string map [list \n " "] $note]"
        }
        set round [dict create \
            n              $Round \
            date           [clock format [clock seconds] -format %Y-%m-%d] \
            method         "T0 dispatch: one discovery worker per open source" \
            inputs         [list $SourceName] \
            reconciliation "${SourceName}: $recon" \
            coverage_after [my coverage] \
            yield          $rows]
        if {[llength $surprises] > 0} {
            dict set round surprises $surprises
        }
        spar::append_sweep_round $SweepPath $round
    }

    # A member the sweep should have found earlier and met anyway goes to
    # the escapes list, the segment's standing set of test cases
    # (confinement/sweeper/procedure.md §7). The row itself came through rows_new like any
    # other; this is the miss being recorded as a miss.
    method record_escapes {} {
        set n [spar::append_sweep_escapes $SweepPath \
            [dict getdef [my front_matter] escapes {}]]
        if {$n > 0} {
            ${::spar::harness_log}::info \
                "\[[my slug]\] $n escape(s) recorded against the sweep"
        }
    }

    # coverage_after per confinement/sweeper/procedure.md §10 check 10: the roster's live
    # row count over the denominator, computed from the files rather than
    # asserted by the worker.
    method coverage {} {
        set live 0
        if {[file exists $RosterPath]} {
            foreach r [spar::load_roster $RosterPath] {
                if {[string trim [dict getdef $r date_excluded ""]] eq ""} {
                    incr live
                }
            }
        }
        set denom "?"
        if {![catch {spar::read_sweep_yaml $SweepPath} sd]} {
            set v [string trim \
                [dict getdef [dict getdef $sd market_estimate {}] value ""]]
            if {$v ne ""} { set denom [lindex [split $v "\n"] 0] }
        }
        return "$live/$denom"
    }

    method do_summary {} {
        set fm [my front_matter]
        set rows [llength [dict getdef $fm rows_new {}]]
        ${::spar::harness_log}::info \
            "DONE: [my slug] ($rows row(s) from $SourceName, status now [my declared_status], cost=\$[my cost_total])"
    }
}
