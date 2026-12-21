# spar::prompts — the S, P and A phase preparers: each builds one prompt
# directory per row from the templates under confinement/ and returns the
# worker proc and per-row opts batch the Dispatcher runs
# (spar::s/p/a::prepare_for_pool). Callable from both tclsh (CLI) and
# wish (GUI); never calls vwait — the caller's event loop handles that.

package require TclOO
package require spar::lib

namespace eval spar::p {}
namespace eval spar::a {}
namespace eval spar::s {}

# ── Prompt templates ──────────────────────────────────────────────────
# Prompts live as standalone files under confinement/ with __PLACEHOLDER__
# markers. Loader trims the trailing newline a text editor adds, so the
# substituted result is byte-identical to the previous heredocs.
proc spar::load_prompt_template {name} {
    set path [file join [file dirname $::spar::root] confinement $name.md]
    set fd [open $path r]
    set s [read $fd]
    close $fd
    return [string trimright $s "\n"]
}

# platform_guidance — the research passage a segment's platform map earns:
# one paragraph per declared platform (confinement/profiler/platform-<strength>.md),
# then the mechanics sentence every profile ships — how to touch a
# platform page safely says nothing about whether to. A platform absent
# from the map contributes nothing.
proc spar::platform_guidance {platforms} {
    set meta {
        linkedin {title LinkedIn url_field linkedin_url host linkedin.com}
        facebook {title Facebook url_field facebook_url host facebook.com}
        instagram {title Instagram url_field p_note host instagram.com}
    }
    # instagram's url_field is p_note: the roster has no instagram_url
    # column (knowledge/instagram.md), so a confirmed handle lands there.
    set knowledge [file join [file dirname $::spar::root] knowledge]
    set parts {}
    foreach platform [lsort [dict keys $platforms]] {
        if {[dict exists $meta $platform]} {
            set m [dict get $meta $platform]
        } else {
            # A module-backed platform with no meta row: derive the
            # conventional shape ({platform}_url, {platform}.com).
            set m [dict create title [string totitle $platform] \
                url_field ${platform}_url host $platform.com]
        }
        lappend parts [string map [list \
            __PLATFORM__       $platform \
            __PLATFORM_TITLE__ [dict get $m title] \
            __URL_FIELD__      [dict get $m url_field] \
            __HOST__           [dict get $m host] \
            __KNOWLEDGE_DIR__  $knowledge \
        ] [spar::load_prompt_template \
            profiler/platform-[dict get $platforms $platform]]]
    }
    lappend parts [string map [list __KNOWLEDGE_DIR__ $knowledge] \
        [spar::load_prompt_template profiler/platform-mechanics]]
    return [join $parts " "]
}

# kinds_guidance — the kind-by-kind passage a segment's `kinds` list earns;
# empty when the segment lists none, so the template's slot vanishes.
proc spar::kinds_guidance {kinds} {
    if {[llength $kinds] == 0} { return "" }
    return [string map [list __KINDS__ [join $kinds ", "]] \
        [spar::load_prompt_template profiler/kinds-guidance]]
}

# no_profile_without_guidance — the passage a segment's `no_profile_without`
# field earns; empty when the segment has none.
proc spar::no_profile_without_guidance {field} {
    if {[dict size $field] == 0} { return "" }
    set checks [join [dict get $field checks] ", "]
    if {[dict get $field mode] eq "all_of"} {
        set pass "every check finds this person"
        set fail "any check finds nothing of this person"
    } else {
        set pass "at least one check finds this person"
        set fail "every check finds nothing of this person"
    }
    return [string map [list __CHECKS__ $checks __PASS__ $pass __FAIL__ $fail] \
        [spar::load_prompt_template profiler/no-profile-without]]
}

# spar::detect_browser_cmd — Probe the host once for a usable browser and
# return the leading shell command that the agent's bash splices in front of
# a `"URL"` argument. Memoised after first call so every per-segment prompt
# build across a dispatcher run reuses the same answer instead of asking the
# worker to re-detect (issue #96).
#
# The command is `browser-serialiser --dump` (#141), the curl/WebFetch
# fallback the serialised-browsing skill documents, which renders the DOM to
# stdout. browser-serialiser is the single-browser arbiter: it holds its own
# lock, reaps the browser it launches on every exit path, and, when an
# overseer is present on localhost:11402, delegates to the one process that
# owns the logged-in Chromium profile. Workers and site skills therefore
# serialise on one arbiter. spar never launches a browser itself, so a host
# without the serialiser gets an error here rather than a raw chromium
# (#125). The command name stays bare, resolved on the worker's PATH at run
# time, which keeps the written prompt portable across users.
proc spar::detect_browser_cmd {} {
    variable _browser_cmd_cache
    if {[info exists _browser_cmd_cache]} { return $_browser_cmd_cache }

    # browser-serialiser ships with the serialised-browsing skill, usually on
    # PATH (its bin/ dir). Resolve it robustly rather than hard-coding a path.
    if {[auto_execok browser-serialiser] eq ""} {
        error "spar::detect_browser_cmd: browser-serialiser not on PATH; install the serialised-browsing skill, since spar never launches a browser itself"
    }
    set _browser_cmd_cache "browser-serialiser --dump -t 20"
    return $_browser_cmd_cache
}

package require spar::dispatcher

# _population_prep_scope — shared scope resolution for the population-
# tier dispatch entries (P and S). Campaign mode (opts.campaign_file):
# load the campaign, run its version pre-flight, walk its segments: map.
# Segment mode (opts.segment_dirs, absolute segments/<name> paths): no
# campaign exists; cdata is {} and each segment's own version pre-flight
# in the per-segment prep still runs. Returns
# {cdata root segment_names logs_path_src}; logs_path_src is whatever
# path names the run in the logs-directory slug.
proc spar::_population_prep_scope {opts phase} {
    set campaign_file [dict getdef $opts campaign_file ""]
    set segment_dirs  [dict getdef $opts segment_dirs {}]
    if {$campaign_file ne ""} {
        set cdata [spar::load_campaign $campaign_file]
        spar::assert_supported_version "campaign.yaml" [spar::campaign_version $cdata]
        set root [spar::instance_root_for_yaml $campaign_file]
        set segments [spar::filter_segments \
            [spar::campaign_segment_names $cdata] \
            [dict getdef $opts segments {}]]
        return [list $cdata $root $segments $campaign_file]
    }
    if {[llength $segment_dirs] == 0} {
        error "spar::${phase}: opts needs campaign_file or segment_dirs"
    }
    set root [file dirname [file dirname [lindex $segment_dirs 0]]]
    set segments [lmap d $segment_dirs {file tail $d}]
    return [list {} $root $segments [lindex $segment_dirs 0]]
}

# spar::p::prepare_for_pool — P-phase dispatch entry. Runs per-segment
# prep (roster read, YAML validation, prompt assembly, DbC-Pre
# snapshot) and returns a list of {stem prompt_dir} tuples plus the
# resolved logs_dir, so the caller (CLI's dispatch_ready or the GUI's
# DispatchController) enqueues each row into spar::Dispatcher with
# worker=harness_run and harness_class=spar::ProfileHarness. CLI and
# GUI share this single entry point.
#
# opts dict keys:
#   campaign_file  path to campaign YAML, or segment_dirs instead
#   segment_dirs   (segment mode) absolute segments/<name> paths; no
#                  campaign exists and cdata stays {}
#   logs_dir       (string, optional) override log directory base
#   segments       (list, optional) only process named segments
#   stems          (list, required) the rows to profile, each rebuilt
#                  over any profile it already has; the caller passes
#                  its ready tasks' stems, and an empty list is an error
#
# on_progress is used only for prep-time skipped/failed events
# emitted during _prepare_segment; row-level progress is delivered by
# the Pool's events once the worker runs.
#
# Returns: dict {logs_dir <abs path> rows {{stem pdir} ...}}
proc spar::p::prepare_for_pool {opts on_progress} {
    if {[llength [dict getdef $opts stems {}]] == 0} {
        error "spar::p::prepare_for_pool: opts.stems is required and names the rows to profile"
    }
    lassign [spar::_population_prep_scope $opts p] cdata root segments logs_path_src
    # Every prompt names the browser command. Asked here, outside the
    # per-segment catch, a host with none fails the batch as one prep
    # error naming the missing binary, not as a failure per segment.
    spar::detect_browser_cmd
    set campaign_file [dict getdef $opts campaign_file ""]
    set user_logs    [dict getdef $opts logs_dir ""]

    set datestamp [clock format [clock seconds] -format %Y%m%d-%H%M%S]
    set logs_dir  [spar::resolve_logs_dir $logs_path_src p $datestamp $user_logs]

    set rows {}
    foreach segment $segments {
        set segdir [file join $root segments $segment]
        if {![file exists [spar::roster_path_for_segment $segdir]]} continue
        if {[catch {
            set seg [spar::p::_prepare_segment \
                $segdir $cdata $opts $datestamp $on_progress $campaign_file $segment]
        } err]} {
            {*}$on_progress "_segment_${segment}" failed "setup error: $err"
            continue
        }
        # P's prompt_dir basename is exactly the stem (see _prepare_segment).
        foreach pdir [dict get $seg prompt_dirs] {
            lappend rows [list [file tail $pdir] $pdir]
        }
    }
    return [dict create logs_dir $logs_dir rows $rows]
}

# _prepare_segment — per-segment setup. Reads the roster, writes prompt
# dirs, captures a DbC-Pre snapshot. Returns
#   {result <per-segment result dict>
#    prompt_dirs <list of prompt dirs this invocation created>
#    pre_snapshot <dict of pre-existing roster issues>}
# Skipped events (a row outside the campaign's stems) are emitted
# synchronously via on_progress during the row loop.
proc spar::p::_prepare_segment {segment_dir cdata opts datestamp on_progress campaign_file segment_name} {
    set segment_dir [file normalize $segment_dir]

    set sel_stems [dict getdef $opts stems {}]

    set roster_path [spar::roster_path_for_segment $segment_dir]
    set profile_dir [spar::profile_dir_for_segment $segment_dir]
    set goal_path [spar::segment_yaml_for_segment $segment_dir]

    # The segment's census, when the segment has been swept under T0: the
    # worker declares sources it surfaces (sources_new) against it, so it
    # is told the names the census already holds, with each one's status
    # token, and the harness applies into it. A segment with no sweep file
    # gets an empty path and the worker is told so.
    set sweep_path [spar::sweep_yaml_for_segment $segment_dir]
    set source_names "none: this segment has no sweep file, so declare no sources_new"
    if {[file exists $sweep_path]} {
        set _names {}
        foreach _src [dict getdef [spar::read_sweep_yaml $sweep_path] sources {}] {
            if {[llength $_src] % 2 != 0} continue
            set _n [string trim [dict getdef $_src name ""]]
            if {$_n eq ""} continue
            lappend _names "$_n \[[spar::sweep_status_token [dict getdef $_src status ""]]\]"
        }
        if {[llength $_names] > 0} {
            set source_names [join $_names "; "]
        } else {
            set source_names "(the census is empty)"
        }
    } else {
        set sweep_path ""
    }

    # Roster writes are harness-mediated: workers declare changes in their
    # deliverable's front matter and spar::apply_roster_patch applies them,
    # so worker prompts carry no lock and no TSV tooling. Stale locks from
    # the pre-mediation era are swept once here.
    catch {file delete -force -- [file join $segment_dir .roster.lock]}

    set spar_p [file join [file dirname $::spar::root] confinement profiler procedure.md]

    set appendices [dict getdef $cdata prompt_appendices [dict create]]
    set appendix_p_author [dict getdef $appendices p_author ""]

    # Limited-knowledge profiling (confinement/profiler/campaign-independent.md): P reads only the roster
    # and the segment definition. The campaign's fact_sources are NOT profiler
    # inputs: they are campaign-bound (our pitch and our current facts),
    # and feeding them is what let our facts seep into reusable profiles.
    foreach {path label} [list \
        $roster_path Roster $goal_path Goal $spar_p SPAR-P] {
        if {![file exists $path]} {
            error "$label not found: $path"
        }
    }
    file mkdir $profile_dir

    # Seconds + pid so re-entry (e.g. --auto after its first iteration)
    # never shares a workdir with a previous call. Workdir stays
    # per-segment — only logs_dir collapses to campaign-wide.
    set workdir "/tmp/spar-p-[file tail $segment_dir]-$datestamp-[pid]"
    set prompts_dir [file join $workdir prompts]
    file mkdir $prompts_dir

    # Read the platform map and the kinds list from segment.yaml. Each is
    # empty when its field is absent: no platform carries an instruction,
    # no audit, no kind-by-kind passage. The harness §4.3/§4.4 audit fires
    # only on the map's `required` entries.
    set segment_yaml [spar::segment_yaml_for_segment $segment_dir]
    set segment_data [spar::read_segment_yaml $segment_yaml]
    if {$segment_data eq ""} {
        set platforms [dict create]
        set required_skills {}
        set kinds {}
        set no_profile_without {}
    } else {
        # Version pre-flight (refuse-to-start): refuse a segment whose declared
        # spec version this tool does not support. Unstamped is allowed.
        spar::assert_supported_version "segment '[file tail $segment_dir]'" \
            [spar::segment_version $segment_data]
        set platforms [spar::extract_platforms $segment_data $segment_yaml]
        set required_skills [spar::extract_required_skills $segment_data $segment_yaml]
        set kinds [spar::extract_kinds $segment_data $segment_yaml]
        set no_profile_without [spar::extract_no_profile_without $segment_data $segment_yaml]
    }

    set rows [spar::load_roster $roster_path]

    # Startup reconcile: replay any declaration a dead dispatcher left
    # unapplied. apply_roster_patch is idempotent (star sync compares,
    # a stamped roster_patch writes only into cells gone blank), so
    # replaying every existing profile is safe and refills what an
    # unknown writer cleared; rejections surface as warnings, since
    # fixing belongs to the row's own next harness run.
    if {![info exists ::spar::dispatch_log]} {
        set ::spar::dispatch_log [logger::init spar::dispatch]
    }
    foreach row $rows {
        set _stem [string trim [dict getdef $row stem ""]]
        if {$_stem eq ""} continue
        set _ppath [spar::profile_path_for_stem $segment_dir $_stem]
        if {![file exists $_ppath]} continue
        foreach _issue [spar::apply_roster_patch $_ppath $roster_path $_stem $sweep_path] {
            ${::spar::dispatch_log}::warn \
                "reconcile \[$_stem\] [dict getdef $_issue message ?]"
        }
    }
    set rows [spar::load_roster $roster_path]

    set count 0
    set skipped 0

    foreach row $rows {
        set name [string trim [dict getdef $row contact_name ""]]
        set org [string trim [dict getdef $row organisation ""]]
        set role [string trim [dict getdef $row role ""]]
        set phone [string trim [dict getdef $row phone ""]]
        set email [string trim [dict getdef $row email ""]]
        set linkedin [string trim [dict getdef $row linkedin_url ""]]
        # __PLATFORM_URLS__: one " column: value." clause per populated
        # platform URL column, named by the column so the worker knows the
        # roster_patch key it corresponds to.
        set platform_urls ""
        foreach _uk [lsort [dict keys $row *_url]] {
            set _uv [string trim [dict get $row $_uk]]
            if {$_uv ne ""} { append platform_urls " $_uk: $_uv." }
        }
        set date_invalid [string trim [dict getdef $row date_excluded ""]]
        # A note's line breaks travel as CR in the TSV; a prompt reads lines.
        set s_note [spar::note_to_lines [string trim [dict getdef $row s_note ""]]]
        set p_note [spar::note_to_lines [string trim [dict getdef $row p_note ""]]]
        # Where the row came from. On an escape (SPAR-S §S&P₀: a member
        # the operation already knew from its own ground truth) this
        # names a dealing the contact had with us, which the rating
        # rubrics weigh (SPAR-P §4.7).
        set discovered_via \
            [spar::note_to_lines [string trim [dict getdef $row discovered_via ""]]]
        set stem [string trim [dict getdef $row stem ""]]

        # Header fragments and invalidated rows never dispatched.
        # One of contact_name / organisation may be blank: P §4.1 resolves
        # a missing name from a known organisation, and consumer segments
        # carry named individuals with no organisation. A row with neither
        # is an undispatchable fragment.
        if {$name eq "contact_name" || $name eq "organisation"} continue
        if {$org eq "" && $name eq ""} continue
        if {$date_invalid ne ""} continue
        if {$stem eq ""} continue

        if {$stem ni $sel_stems} continue

        # Campaign stems allowlist (segments.<seg>.stems in the campaign
        # YAML): rows outside it are out of campaign scope, mirroring
        # transition_eligible so report and dispatch agree.
        if {![spar::campaign_stem_in_scope $cdata $segment_name $stem]} {
            incr skipped
            {*}$on_progress $stem skipped "not in campaign stems"
            continue
        }

        set outfile [spar::profile_path_for_stem $segment_dir $stem]

        incr count
        set pdir [file join $prompts_dir $stem]
        file mkdir $pdir

        set prompt [string map [list \
            __SPAR_P_PATH__   $spar_p \
            __NAME__          $name \
            __ORG__           $org \
            __ROLE__          $role \
            __PHONE__         $phone \
            __EMAIL__         $email \
            __PLATFORM_URLS__ $platform_urls \
            __S_NOTE__        $s_note \
            __P_NOTE__        $p_note \
            __DISCOVERED_VIA__ $discovered_via \
            __GOAL_PATH__     $goal_path \
            __SEGMENT_KEY__   $segment_name \
            __OUTFILE__       $outfile \
            __ROSTER_PATH__   $roster_path \
            __SWEEP_PATH__    $sweep_path \
            __SOURCE_NAMES__  $source_names \
            __STEM__          $stem \
            __BROWSER_CMD__   [spar::detect_browser_cmd] \
            __PLATFORM_GUIDANCE__ [spar::platform_guidance $platforms] \
            __KINDS_GUIDANCE__ [spar::kinds_guidance $kinds] \
            __NO_PROFILE_WITHOUT__ [spar::no_profile_without_guidance $no_profile_without] \
        ] [spar::load_prompt_template profiler/prompt]]

        # p_author (campaign prompt_appendices) is NOT appended to the profiler:
        # it is campaign-bound guidance, and the profiler operates on the segment
        # definition alone (confinement/profiler/campaign-independent.md). Relevance guidance that P needs
        # lives in segment.yaml rating_rubric, a campaign-independent home.

        set fd [open [file join $pdir prompt.txt] w]
        puts $fd $prompt
        close $fd

        set fd [open [file join $pdir meta.env] w]
        puts $fd "STEM=\"$stem\""
        puts $fd "OUTFILE=\"$outfile\""
        puts $fd "ROSTER_PATH=\"$roster_path\""
        puts $fd "SWEEP_PATH=\"$sweep_path\""
        puts $fd "CAMPAIGN_FILE=\"$campaign_file\""
        puts $fd "REQUIRED_SKILLS=\"[join $required_skills { }]\""
        puts $fd "CONTACT_NAME=\"$name\""
        puts $fd "CONTACT_ORG=\"$org\""
        puts $fd "CONTACT_EMAIL=\"$email\""
        puts $fd "CONTACT_LINKEDIN=\"$linkedin\""
        # A re-profile row: the harness re-checks the snapshot before its
        # call, since the row can be corrected while it queues (#193).
        if {[file exists $outfile] && [spar::_profile_is_stale $outfile $row]} {
            puts $fd "PROFILE_STALE=1"
        }
        # Per-campaign cost-cap override (spar::harness reads
        # WORKER_COST_CAP_USD from meta.env). The profile path previously
        # never wrote it, so campaign.yaml could not tune the cap the
        # harness comment promised; this supplies it when the campaign
        # sets worker_cost_cap_usd. Empty -> harness default applies.
        set _cost_cap [dict getdef $cdata worker_cost_cap_usd ""]
        if {$_cost_cap ne ""} {
            puts $fd "WORKER_COST_CAP_USD=$_cost_cap"
        }
        close $fd
    }

    set result [dict create \
        segment [file tail $segment_dir] \
        count $count \
        skipped $skipped \
        prompts_dir $prompts_dir]

    # DbC-Pre: snapshot roster issues so DbC-Post can attribute new ones
    # to the agent that just ran. Skip when count==0: nothing will run.
    set pre_snapshot [dict create]
    if {$count > 0} {
        if {[catch {
            # DbC-Pre bypass: fresh State so any Phase B cache cannot
            # carry stale entries into the snapshot the post-pass diffs against.
            set _pre_state [spar::State new]
            set _pre_contacts [$_pre_state classify_segment $segment_dir \
                [expr {$campaign_file ne "" \
                    ? [spar::approach_dir_for_campaign $campaign_file] : ""}]]
            $_pre_state destroy
            foreach _issue [spar::validate_roster $_pre_contacts] {
                set _cn [dict get $_issue contact_name]
                set _cd [dict get $_issue code]
                dict set pre_snapshot "${_cn}|${_cd}" 1
            }
        } _snap_err]} {
            {*}$on_progress "_dbc_pre" warning "snapshot failed: $_snap_err"
        }
    }

    set prompt_dirs [lsort [glob -nocomplain -type d [file join $prompts_dir *]]]

    return [dict create \
        result $result \
        prompt_dirs $prompt_dirs \
        pre_snapshot $pre_snapshot]
}

# ════════════════════════════════════════════════════════════════════════
# spar::a::prepare_for_pool — SPAR-A dispatch entry (approach dispatch).
# ════════════════════════════════════════════════════════════════════════
#
# Returns {logs_dir <path> rows {{stem pdir} ...} result <r>} so the
# caller (CLI's dispatch_ready or the GUI's DispatchController) enqueues
# each row into spar::Dispatcher with worker=harness_run and
# harness_class=spar::ApproachHarness. CLI and GUI share this single
# entry point.
#
# opts dict keys:
#   campaign_file  (required) path to campaign YAML
#   logs_dir       (string, optional) override log directory
#   segments       (list, optional) only process named segments
#   stems          (list, required) the rows to approach; the caller
#                  passes its ready tasks' stems, and an empty list is
#                  an error
proc spar::a::prepare_for_pool {opts on_progress} {
    set prep [spar::a::_build_prompts $opts $on_progress]
    set result      [dict get $prep result]
    set fresh_pdirs [dict get $prep prompt_dirs]
    set logs_dir    [dict get $prep logs_dir]
    set stem_map    [dict get $prep stem_map]
    set rows {}
    foreach pdir $fresh_pdirs {
        set bn [file tail $pdir]
        if {[dict exists $stem_map $bn]} {
            lappend rows [list [dict get $stem_map $bn] $pdir]
        }
    }
    return [dict create logs_dir $logs_dir rows $rows result $result]
}

# _build_prompts — A-phase per-segment prep. Returns {result
# <result-dict> prompt_dirs <list> logs_dir <path> stem_map <slug →
# stem>}; prepare_for_pool repackages prompt_dirs into pool rows.
proc spar::a::_build_prompts {opts on_progress} {
    set campaign_file [dict getdef $opts campaign_file ""]
    if {$campaign_file eq ""} {
        error "spar::a::_build_prompts: opts.campaign_file is required"
    }
    set user_logs [dict getdef $opts logs_dir ""]
    set sel_segments [dict getdef $opts segments {}]
    set sel_stems [dict getdef $opts stems {}]
    if {[llength $sel_stems] == 0} {
        error "spar::a::_build_prompts: opts.stems is required and names the rows to approach"
    }

    set cdata [spar::load_campaign $campaign_file]
    # Version pre-flight (refuse-to-start): do not run A on a campaign whose
    # declared spec version this tool does not support. Unstamped is allowed.
    spar::assert_supported_version "campaign.yaml" [spar::campaign_version $cdata]
    set root [spar::instance_root_for_yaml $campaign_file]
    set approach_dir [spar::approach_dir_for_campaign $campaign_file]

    set sender_name [dict get $cdata sender name]
    set sender_role [dict get $cdata sender role]
    set sender_email [dict get $cdata sender email]
    set sender_org [dict getdef [dict get $cdata sender] organisation ""]
    set language [dict get $cdata language]
    set procedure [file join [file dirname $::spar::root] confinement author procedure.md]
    set appendices [dict getdef $cdata prompt_appendices [dict create]]
    set appendix_a_author [dict getdef $appendices a_author ""]
    set appendix_a_challenger [dict getdef $appendices a_challenger ""]
    set appendix_a_assembly [dict getdef $appendices a_assembly ""]
    set fact_sources [dict getdef $cdata fact_sources {}]
    set antifacts [dict getdef $cdata antifacts ""]
    set campaign_principles [dict getdef $cdata campaign_principles ""]
    set a_max_passes_ceiling [dict getdef $cdata a_max_passes 3]
    set segments [spar::filter_segments [spar::campaign_segment_names $cdata] $sel_segments]

    # Campaign filters (issue #41 in-scope-channel gate replaces
    # filter.require_email). A roster row is dispatchable for A when it
    # has at least one populated field for a channel the campaign declares.
    set filter [dict getdef $cdata filter [dict create]]
    set filter_skip_excluded [string is true -strict [dict getdef $filter skip_excluded true]]
    set filter_min_star [spar::campaign_min_star $cdata]
    set filter_require_profile [string is true -strict [dict getdef $filter require_profile true]]
    set in_scope_channels [spar::campaign_in_scope_channels $cdata]

    set lang_inst [spar::lang_instruction $language]

    if {![file exists $procedure]} {
        error "Procedure file not found: $procedure"
    }
    if {[llength $fact_sources] == 0} {
        error "campaign.yaml names no fact_sources (2.0: usp_document) — A drafting needs the campaign's ground-truth documents"
    }
    foreach _fs $fact_sources {
        if {![file exists $_fs]} {
            error "Fact source not found: $_fs"
        }
    }
    if {$antifacts eq ""} {
        error "campaign.yaml names no antifacts. Set it here, or in the instance's campaigns.yaml, or write 'antifacts: none' to draft without an anti-claim checklist"
    }
    if {$antifacts ne "none" && ![file exists $antifacts]} {
        error "Antifacts file not found: $antifacts"
    }
    if {$campaign_principles ne "" && ![file exists $campaign_principles]} {
        error "Campaign principles not found: $campaign_principles"
    }

    # Seconds resolution + pid so repeat calls within the same invocation
    # (--auto's state-machine loop) never share a workdir with a previous
    # run whose prompt dirs would be re-dispatched.
    set datestamp [clock format [clock seconds] -format %Y%m%d-%H%M%S]
    set workdir "/tmp/spar-a-$datestamp-[pid]"
    set prompts_dir [file join $workdir prompts]
    file mkdir $prompts_dir

    set logs_dir [spar::resolve_logs_dir $campaign_file a $datestamp $user_logs]

    set campaign_name [dict getdef $cdata campaign ""]
    set filter_desc "in_scope_channels=\{[join $in_scope_channels { }]\} skip_excluded=$filter_skip_excluded min_star=$filter_min_star require_profile=$filter_require_profile"

    set sender_line "$sender_name, $sender_role"
    if {$sender_org ne ""} {
        append sender_line ", $sender_org"
    }
    append sender_line ", using $sender_email"

    set count 0
    set skipped 0
    set fresh_prompt_dirs {}
    set stem_map [dict create]

    foreach segment $segments {
        set seg_dir [file join $root segments $segment]
        set roster_path [spar::roster_path_for_segment $seg_dir]
        set goal_path [spar::segment_yaml_for_segment $seg_dir]
        set profile_dir [spar::profile_dir_for_segment $seg_dir]

        if {![file exists $roster_path]} continue
        if {![file exists $goal_path]} continue

        # Version pre-flight (refuse-to-start): refuse a segment whose declared
        # spec version this tool does not support. Unstamped is allowed.
        set _seg_data [spar::read_segment_yaml $goal_path]
        if {$_seg_data ne ""} {
            spar::assert_supported_version "segment '$segment'" \
                [spar::segment_version $_seg_data]
        }

        file mkdir $approach_dir

        set rows [spar::load_roster $roster_path]

        foreach row $rows {
            set org [string trim [dict getdef $row organisation ""]]
            set name [string trim [dict getdef $row contact_name ""]]
            set role [string trim [dict getdef $row role ""]]
            set phone [string trim [dict getdef $row phone ""]]
            set email [string trim [dict getdef $row email ""]]
            set linkedin [string trim [dict getdef $row linkedin_url ""]]
            set facebook [string trim [dict getdef $row facebook_url ""]]
            # A note's line breaks travel as CR in the TSV; a prompt reads lines.
            set p_note [spar::note_to_lines [string trim [dict getdef $row p_note ""]]]
            set star [string trim [dict getdef $row star_rating ""]]
            set s_note [spar::note_to_lines [string trim [dict getdef $row s_note ""]]]
            set date_invalid [string trim [dict getdef $row date_excluded ""]]
            set stem [string trim [dict getdef $row stem ""]]

            # A nameless row is skipped by the gate below, which reports it (#197).
            if {$org eq "organisation"} continue
            if {$org eq ""} continue

            # A row without a stem is a sweep artefact no caller can
            # name, so the selection drops it here.
            if {$stem ni $sel_stems} continue

            # Campaign stems allowlist (segments.<seg>.stems): rows
            # outside it are out of campaign scope, mirroring
            # transition_eligible so report and dispatch agree.
            if {![spar::campaign_stem_in_scope $cdata $segment $stem]} {
                incr skipped
                {*}$on_progress $stem skipped "not in campaign stems"
                continue
            }

            # SSOT for approach-dispatch gates (#56): shared with
            # spar::State's transition_eligible T2 so the UI tree and this
            # loop can never disagree about who is dispatchable.
            set gate_reason [spar::_approach_dispatch_gate $row $cdata]
            if {$gate_reason ne ""} {
                incr skipped
                {*}$on_progress $stem skipped $gate_reason
                continue
            }

            set slug_name [spar::slugify $name]
            set slug_org [spar::slugify $org]

            set outfile [spar::approach_path_in_dir $approach_dir $stem]

            if {[file exists $outfile]} {
                incr skipped
                {*}$on_progress $stem skipped "approach exists"
                continue
            }

            # Profile lookup — {stem}.md (post #45).
            # Legacy profile-{stem}.md files are ignored by the dispatcher;
            # rename them by hand to {stem}.md if encountered.
            set profile_path ""
            if {$stem ne ""} {
                set candidate [spar::profile_path_for_stem $seg_dir $stem]
                if {[file exists $candidate]} {
                    set profile_path $candidate
                }
            }
            set max_passes 1
            if {$profile_path ne ""} {
                set profile_a1_instruction "3. Profile: $profile_path"
                set fd [open $profile_path r]
                set profile_content [read $fd]
                close $fd
                set max_passes [spar::get_max_passes $profile_path]
            } else {
                if {$filter_require_profile} {
                    incr skipped
                    {*}$on_progress $stem skipped "no profile"
                    continue
                }
                set profile_a1_instruction "3. No profile document exists for this contact. Treat as yield 0 (no data points). Use the roster p_note and s_note below as the primary source for angle selection and drafting."
                set profile_content "No profile document. Roster notes only:
p_note: $p_note
s_note: $s_note"
                set max_passes 1
            }
            # Apply campaign-level hard ceiling (a_max_passes, default 3).
            if {$max_passes > $a_max_passes_ceiling} {
                set max_passes $a_max_passes_ceiling
            }

            set channel_d [spar::channel_desc $row]

            set contact_summary "Name: $name
Organisation: $org
Role: $role
Phone: $phone
Email: $email
LinkedIn: $linkedin
Facebook: $facebook
Star rating: $star
p_note: $p_note
s_note: $s_note"

            incr count
            set prompt_slug [format "%03d-%s-%s" $count $slug_name $slug_org]
            set prompt_dir [file join $prompts_dir $prompt_slug]
            file mkdir $prompt_dir
            lappend fresh_prompt_dirs $prompt_dir
            dict set stem_map $prompt_slug $stem

            set fd [open [file join $prompt_dir meta.env] w]
            puts $fd "MAX_PASSES=$max_passes"
            puts $fd "OUTFILE=$outfile"
            puts $fd "SEGMENT_DIR=$seg_dir"
            puts $fd "PROCEDURE=$procedure"
            puts $fd "FACT_SOURCES=[join $fact_sources {, }]"
            puts $fd "ANTIFACTS=$antifacts"
            puts $fd "GOAL=$goal_path"
            puts $fd "CONTACT_SUMMARY=$name | $org | $segment"
            puts $fd "CONTACT_NAME=$name"
            puts $fd "ROSTER_EMAIL=$email"
            puts $fd "ROSTER_ORGANISATION=$org"
            puts $fd "CHALLENGER_MODEL=sonnet"
            puts $fd "AUTHOR_MODEL=[expr {[info exists ::env(SPAR_AUTHOR_MODEL)] ? $::env(SPAR_AUTHOR_MODEL) : {}}]"
            close $fd

            if {$appendix_a_assembly ne ""} {
                set fd [open [file join $prompt_dir appendix-assembly.txt] w]
                puts -nonewline $fd $appendix_a_assembly
                close $fd
            }

            set file_items "1. Procedure: $procedure — read §4.1 through §4.5 (warmth, channel, language, angle, draft). Skip §4.6 (spar) — that is handled separately.
2. Fact sources: [join $fact_sources {, }] — read in full. These are the ground truth about the organisation and the offer. The plan block (the segments.$segment block in $campaign_file) lists which USPs apply to this segment and whether each is functional or emotional. Use those USPs, do not invent your own from the sources.
$profile_a1_instruction
4. Campaign plan block: read the \"segments.$segment\" block in $campaign_file (campaign.yaml) — \"message_goal\" for the specific objective this message must achieve (e.g. agree to a call, register interest); \"objective\" for the long-term commercial goal, not what this message asks for; \"first_ask\" for approach style guidance; and the USP framings. If the block has subsegments, determine which applies to this contact and use its overrides where present. The segment file $goal_path holds only the population definition (discovery_criteria, rating_rubric)."
            set item_num 5
            if {$antifacts ni {"" "none"}} {
                append file_items "
${item_num}. Antifact checklist: $antifacts — check your draft against every false claim listed here before outputting."
                incr item_num
            }
            if {$campaign_principles ne ""} {
                append file_items "
${item_num}. Campaign principles: $campaign_principles — read in full. Do not ask the recipient for information already captured in their profile."
            }

            set author_prompt [string map [list \
                __FILE_ITEMS__       $file_items \
                __CONTACT_SUMMARY__  $contact_summary \
                __CHANNEL_DESC__     $channel_d \
                __TODAY__            [clock format [clock seconds] -format "%A %d %B %Y"] \
                __SENDER_LINE__      $sender_line \
                __LANG_INSTRUCTION__ $lang_inst \
            ] [spar::load_prompt_template author/prompt]]

            set fd [open [file join $prompt_dir author-draft.txt] w]
            puts $fd $author_prompt
            if {$appendix_a_author ne ""} {
                puts $fd ""
                puts $fd $appendix_a_author
            }
            close $fd

            set factcheck_files "Files:
1. $campaign_file — read the segments.$segment plan block and the usps registry, the authority for the campaign's claims.
2. Fact sources, to open only where a usps entry's rests_on names one: [join $fact_sources {, }]"
            if {$antifacts ni {"" "none"}} {
                append factcheck_files "
3. Antifact checklist, read in full: $antifacts"
            }

            if {$antifacts ni {"" "none"} || [llength $fact_sources] > 0} {
                set factcheck_section [string map [list \
                    __FACTCHECK_FILES__ $factcheck_files \
                ] [spar::load_prompt_template challenger/factcheck]]
            } else {
                set factcheck_section "## Step 2: Verdict

Emit exactly one of these lines as the very last line of your output:"
            }

            # __DRAFT_PLACEHOLDER__ is intentionally left in place — the
            # harness substitutes it after Stage 1 produces a draft.
            set challenger_prompt [string map [list \
                __PROFILE_CONTENT__   $profile_content \
                __FACTCHECK_SECTION__ $factcheck_section \
            ] [spar::load_prompt_template challenger/prompt]]

            set fd [open [file join $prompt_dir challenger-template.txt] w]
            puts $fd $challenger_prompt
            if {$appendix_a_challenger ne ""} {
                puts $fd ""
                puts $fd $appendix_a_challenger
            }
            close $fd

            set fd [open [file join $prompt_dir profile-content.txt] w]
            puts $fd $profile_content
            close $fd
        }
    }

    set result [dict create \
        campaign $campaign_name \
        sender_name $sender_name \
        sender_email $sender_email \
        language $language \
        segments $segments \
        filter_desc $filter_desc \
        count $count \
        skipped $skipped \
        prompts_dir $prompts_dir \
        logs_dir $logs_dir]

    return [dict create \
        result       $result \
        prompt_dirs  $fresh_prompt_dirs \
        logs_dir     $logs_dir \
        stem_map     $stem_map]
}

# ════════════════════════════════════════════════════════════════════════
# spar::s::prepare_for_pool — SPAR-S dispatch entry (T0, sweep).
# ════════════════════════════════════════════════════════════════════════
#
# One task is one census source of one segment, worked to exhaustion.
# Returns {logs_dir <path> rows {{stem pdir} ...}}, the same shape
# spar::p::prepare_for_pool returns, so transitions/sweep.tcl repackages
# it into pool rows exactly as transitions/profile.tcl does.
#
# opts dict keys:
#   campaign_file  path to campaign YAML, or segment_dirs instead
#   segment_dirs   (segment mode) absolute segments/<name> paths
#   logs_dir       (string, optional) override log directory base
#   segments       (list, optional) only these segments
#   stems          (list, optional) only these task stems (a GUI selection
#                  or a T0:<seg>/<stem> scope names sources this way)
proc spar::s::prepare_for_pool {opts on_progress} {
    lassign [spar::_population_prep_scope $opts s] cdata root segments logs_path_src
    # The same up-front check as P's prep: S prompts name the browser command too.
    spar::detect_browser_cmd
    set campaign_file [dict getdef $opts campaign_file ""]
    set user_logs    [dict getdef $opts logs_dir ""]

    set datestamp [clock format [clock seconds] -format %Y%m%d-%H%M%S]
    set logs_dir  [spar::resolve_logs_dir $logs_path_src s $datestamp $user_logs]

    set rows {}
    foreach segment $segments {
        set segdir [file join $root segments $segment]
        if {![file exists [spar::sweep_yaml_for_segment $segdir]]} continue
        if {[catch {
            set prepared [spar::s::_prepare_segment \
                $segdir $cdata $opts $datestamp $logs_dir $campaign_file $segment \
                $on_progress]
        } err]} {
            {*}$on_progress "_segment_${segment}" failed "setup error: $err"
            continue
        }
        foreach pdir $prepared {
            lappend rows [list [file tail $pdir] $pdir]
        }
    }
    return [dict create logs_dir $logs_dir rows $rows]
}

# _prepare_segment — write one prompt dir per source in this segment's
# census that spar::sweep_source_due admits, the rule T0's task list
# selects by. Returns the list of prompt dirs created (their
# basenames are the task stems, as P's are).
#
# No roster is required: the first sweep of a segment creates it, through
# the harness's batch applier. What the worker is told about the roster is
# its column vocabulary and the stems already in it, so a later round does
# not re-find what an earlier one found.
#
# A source whose status, control or probe is a block scalar fails here
# through on_progress and gets no prompt dir, since a paid run's verdict
# could not be written back (spar::sweep_block_scalar_fields).
proc spar::s::_prepare_segment {segment_dir cdata opts datestamp logs_dir \
                                campaign_file segment_name on_progress} {
    set segment_dir [file normalize $segment_dir]
    set sel_stems   [dict getdef $opts stems {}]

    set sweep_path  [spar::sweep_yaml_for_segment $segment_dir]
    set goal_path   [spar::segment_yaml_for_segment $segment_dir]
    set roster_path [spar::roster_path_for_segment $segment_dir]

    set spar_s [file join [file dirname $::spar::root] confinement sweeper procedure.md]
    foreach {path label} [list $sweep_path Sweep $goal_path Goal \
                               $spar_s SPAR-S] {
        if {![file exists $path]} { error "$label not found: $path" }
    }

    set sweep_data [spar::read_sweep_yaml $sweep_path]
    set segment_data [spar::read_segment_yaml $goal_path]
    if {$segment_data ne ""} {
        spar::assert_supported_version "segment '[file tail $segment_dir]'" \
            [spar::segment_version $segment_data]
    }

    # The sweep judges general value per the segment rubric either way;
    # a campaign, when one is attached, is context only, and segment-mode
    # runs have none to point at.
    if {$campaign_file ne ""} {
        set campaign_line "The campaign at $campaign_file is context, not a target list. A star is this contact's general value to us in this segment per the rubric, not their fit for whatever the current campaign asks; the profile phase and the approach phase come later and re-judge for themselves."
    } else {
        set campaign_line "No campaign is attached to this run. A star is this contact's general value to us in this segment per the rubric; the profile phase and the approach phase come later and judge campaign fit for themselves."
    }

    # The sweeper file carries what holds across a market family
    # (confinement/sweeper/procedure.md §7.1); a segment swept alone declares no family.
    set sweeper_line ""
    set family ""
    if {$segment_data ne ""} {
        set family [string trim [dict getdef $segment_data sweeper ""]]
    }
    if {$family ne ""} {
        set sweeper_path [file join [file dirname [file dirname $segment_dir]] \
            "sweeper-${family}.yaml"]
        if {[file exists $sweeper_path]} {
            set sweeper_line "Shared with the sibling segments of this market family: $sweeper_path — it holds this source's access mechanics and quirks, so read it before working them out again."
        }
    }

    # Roster vocabulary and the stems already held. A roster that does not
    # exist yet contributes the core columns and no stems.
    if {[file exists $roster_path]} {
        set fd [open $roster_path r]
        fconfigure $fd -translation binary
        gets $fd header_line
        close $fd
        set columns [split [string map {\r\n "" \r ""} $header_line] \t]
        set stems {}
        foreach r [spar::load_roster $roster_path] {
            set s [string trim [dict getdef $r stem ""]]
            if {$s ne ""} { lappend stems $s }
        }
    } else {
        set columns [spar::roster_core_columns]
        set stems {}
    }
    set stems_text [expr {[llength $stems] == 0
                          ? "(the roster does not exist yet — this is the segment's first sweep)"
                          : [join [lsort $stems] ", "]}]

    # The round this dispatch belongs to: one past the highest recorded.
    # Every worker in the batch carries the same number, and the round
    # record they merge into is keyed by it (spar::append_sweep_round).
    set latest_n [spar::sweep_latest_round $sweep_data]
    set round_n [expr {$latest_n + 1}]

    set cost_cap [dict getdef $cdata worker_cost_cap_usd ""]
    set cost_line [expr {$cost_cap eq ""
        ? "Work the source to a real end rather than to a token budget."
        : "This session is metered and killed at \$$cost_cap, so spend it on the source itself rather than on wide web search."}]

    set workdir "/tmp/spar-s-[file tail $segment_dir]-$datestamp-[pid]"
    set prompts_dir [file join $workdir prompts]
    file mkdir $prompts_dir

    set template [spar::load_prompt_template sweeper/prompt]
    set block_fields [spar::sweep_block_scalar_fields [spar::_sweep_read $sweep_path]]
    set created {}
    foreach src [dict getdef $sweep_data sources {}] {
        set name [string trim [dict getdef $src name ""]]
        if {$name eq ""} continue
        set status [string trim [dict getdef $src status ""]]
        if {![lindex [spar::sweep_source_due $src $latest_n] 0]} continue
        set stem [spar::sweep_task_stem $segment_name $name]
        if {[llength $sel_stems] > 0 && $stem ni $sel_stems} continue
        if {[dict exists $block_fields $name]} {
            {*}$on_progress $stem failed "[join [dict get $block_fields $name] {, }] is a block scalar in $sweep_path, which the run could not write back; rewrite it as a quoted single-line value"
            continue
        }

        set pdir [file join $prompts_dir $stem]
        file mkdir $pdir
        set outfile [file join $logs_dir "${stem}-return.md"]

        set prompt [string map [list \
            __SPAR_S_PATH__    $spar_s \
            __KNOWLEDGE_DIR__  [file join [file dirname $::spar::root] knowledge] \
            __SEGMENT_KEY__    $segment_name \
            __GOAL_PATH__      $goal_path \
            __SWEEP_PATH__     $sweep_path \
            __SWEEPER_LINE__   $sweeper_line \
            __SOURCE_NAME__    $name \
            __SOURCE_TYPE__    [dict getdef $src type ""] \
            __SOURCE_URL__     [dict getdef $src url ""] \
            __SOURCE_STATUS__  $status \
            __SOURCE_NOTE__    [dict getdef $src note ""] \
            __ROUND__          $round_n \
            __CAMPAIGN_LINE__  $campaign_line \
            __ROSTER_PATH__    $roster_path \
            __ROSTER_COLUMNS__ [join $columns ", "] \
            __EXISTING_STEMS__ $stems_text \
            __OUTFILE__        $outfile \
            __COST_LINE__      $cost_line \
            __BROWSER_CMD__    [spar::detect_browser_cmd] \
        ] $template]

        set fd [open [file join $pdir prompt.txt] w]
        fconfigure $fd -encoding utf-8
        puts $fd $prompt
        close $fd

        set fd [open [file join $pdir meta.env] w]
        fconfigure $fd -encoding utf-8
        puts $fd "STEM=\"$stem\""
        puts $fd "OUTFILE=\"$outfile\""
        puts $fd "ROSTER_PATH=\"$roster_path\""
        puts $fd "SWEEP_PATH=\"$sweep_path\""
        puts $fd "SEGMENT_DIR=\"$segment_dir\""
        puts $fd "SEGMENT_KEY=\"$segment_name\""
        puts $fd "CAMPAIGN_FILE=\"$campaign_file\""
        puts $fd "SOURCE_NAME=\"$name\""
        puts $fd "SWEEP_ROUND=\"$round_n\""
        # Sweep workers run sonnet-tier per the spec's tier table
        # (methodology/spar.md: S is Sonnet-tier) and the owner's 2026-08-17
        # ruling that discovery runs on the cheaper tier with an opus-tier
        # supervisor reviewing each round. SweepHarness reads MODEL and passes
        # it to its call; coachman's own default is also sonnet.
        puts $fd "MODEL=\"sonnet\""
        if {$cost_cap ne ""} {
            puts $fd "WORKER_COST_CAP_USD=$cost_cap"
        }
        close $fd

        lappend created $pdir
    }
    return $created
}
