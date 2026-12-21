# The dispatcher and the app

Tcl libraries and GUI for managing SPAR outreach campaigns. Provides a state machine that classifies contacts, computes progress, detects duplicates, and enumerates transition tasks. The same libraries power both the CLI tools and the Tk GUI.

## Sending email

Email sending (`transitions/smtp_send.tcl`) connects directly to the SES SMTP endpoint. The system is written assuming SES: SES rewrites the RFC 822 `Message-ID` header on every send, and the SES-assigned tracking id is captured from the `250 Ok <id>` SMTP response rather than from an API reply.

SMTP host and port are non-secret and belong in the campaign YAML under `sender.smtp_host` and `sender.smtp_port` (default 587). SMTP username and password are stored in the OS secret store under the entry name `spar-smtp` and read at send time — no plaintext credentials file is kept on clerk machines.

Admin setup (one-time per machine, credentials in hand):

```sh
# macOS
security add-generic-password -s spar-smtp -a SMTP_USER -w SMTP_PASS -U

# Ubuntu / Linux
secret-tool store --label="SPAR SMTP user" service spar-smtp key user <<< "SMTP_USER"
secret-tool store --label="SPAR SMTP pass" service spar-smtp key pass <<< "SMTP_PASS"
```

```powershell
# Windows
[void][Windows.Security.Credentials.PasswordVault,Windows.Security.Credentials,ContentType=WindowsRuntime]
$vault = New-Object Windows.Security.Credentials.PasswordVault
$vault.Add([Windows.Security.Credentials.PasswordCredential]::new("spar-smtp", "SMTP_USER", "SMTP_PASS"))
```

On macOS, Keychain presents a one-time "Allow / Always Allow / Deny" dialog the first time the tools read the entry. After "Always Allow" the reads are silent.

## Usage

`spar-transition --help` is the live reference for transition grammar and prints the wired-transition catalogue. Examples below are starting points.

### GUI

```
wish9.0 app/spar-ui                         # welcome screen
wish9.0 app/spar-ui /path/to/campaign-dir   # file picker rooted at dir
wish9.0 app/spar-ui /path/to/campaign.yaml  # mount campaign directly
```

### Transition report and dispatch

`spar-transition` decides between report and dispatch by argv. A bare campaign yaml prints the eligibility ladder; a `segments/<name>` path does the same for one segment with no campaign attached, running population-tier transitions only (T0/T1/T3), and `spar-validate-cli.tcl` and `spar-progress` accept the same segment input. One or more `Tn` tokens dispatch those transitions live. `--auto` drives auto-safe transitions (those with no external side effects) to convergence and refuses positional `Tn`. `--dry-run` disables writes and combines with any mode. `Tn` tokens accept `Tn:<segment>` or `Tn:<segment>/<stem>` for narrower scope, are repeatable, and may mix TIDs.

```
tclsh9.0 bin/spar-transition /path/to/campaign.yaml             # eligibility report
tclsh9.0 bin/spar-transition /path/to/campaign.yaml --dispatchable   # dispatchable rows only
tclsh9.0 bin/spar-transition /path/to/campaign.yaml T1          # dispatch one TID live
tclsh9.0 bin/spar-transition /path/to/campaign.yaml T1 --dry-run
tclsh9.0 bin/spar-transition /path/to/campaign.yaml T6:vic/jane-doe   # one contact
tclsh9.0 bin/spar-transition /path/to/campaign.yaml --auto      # converge auto-safe
tclsh9.0 bin/spar-transition /path/to/campaign.yaml T6 --yes    # cron, skip [y/N]
```

Common flags: `--dispatchable`/`--awaiting`/`--blocked` (report filters), `--jobs=N` (parallelism, default 4; `--jobs=0` steps one row at a time with a `[y/N]` gate), `--delay=N` (seconds between sends for SES-type transitions, default 2), `--yes` (skip the upfront confirmation for transitions that require it, e.g. `T6` SES sends), `-v`/`--verbose` (list each contact in report mode rather than counts).

### T6 LinkedIn sends

The overseer on `127.0.0.1:11402` owns the browser and the per-host send cadence.

1. Start an overseer on the machine whose Chromium profile is logged in to the sending LinkedIn account, pointing it at a skills checkout that carries `linkedin.com/send-invite` and `linkedin.com/send-message`:

   `BI_SKILLS_ROOT=<skills-checkout>/skills <overseer-repo>/desktop/overseer -cli -no-poll`

   The runner holds no skills checkout of its own, so the send leg resolves `skillPath` and `libDir` from that variable and hands them in with each `/run` (ducks-protocol.md). It fails loudly when the variable is unset.

2. Confirm it answers with `tclsh9.0 bin/spar-overseer-health.tcl`, not a hand-rolled parse of `/health`. The exits are distinct (0 healthy, 1 faulted, 2 unreachable, 3 malformed) and the raw body always prints; an ad-hoc probe once read a schema change as "not answering" and misdiagnosed a healthy overseer. For an unattended run, do this pre-flight before approach drafting finishes, not at send time: an overseer absent when the send leg fires leaves the sends failing until someone looks.

3. Dry run first: `tclsh9.0 bin/spar-transition <campaign.yaml> T6 --dry-run` validates every row (message present, vanity extractable, note within the 300-char invite limit) without contacting the overseer.

4. Send stepped: `tclsh9.0 bin/spar-transition <campaign.yaml> T6 --jobs=0` confirms each contact on stdin before its send. A plain `T6` sends the whole band serially; the overseer's linkedin.com gate spaces the sends (minutes-scale, jittered), so a band of N takes on the order of N × 2–4 minutes.

5. A successful send stamps `actioned_date` on the approach YAML's linkedin message; `uncertain` results are left unstamped and reported as failures for a human to check on LinkedIn before retrying.

The message's `mode` key (`invite` or `dm`) picks the primitive; absent, text within 300 chars sends as a connection invite, longer text as a direct message (which requires a 1st-degree connection and fails cleanly otherwise).

### Progress table

```
tclsh9.0 bin/spar-progress <campaign-dir-or-yaml>
tclsh9.0 bin/spar-progress <campaign-yaml> <campaign-yaml> ...
tclsh9.0 bin/spar-progress <campaign-dir-or-yaml> --json
tclsh9.0 bin/spar-progress <campaign-dir-or-yaml> --no-reply-check
```

Positional argument is either a campaign directory or the yaml inside it. Name several and each gets its own name line, table and warnings, in the order given, separated by a blank line. One that will not resolve prints its reason on stderr and makes the exit status 1; the campaigns named beside it still report.

The table is one line per segment and a TOTAL: the population (valid, profiled, 3+★), then one cell per channel the campaign names, reading `could>drafted>sent` for that channel over the 3+★ band. A contact holding two channels counts in both cells. Replies are any-channel and sit on the campaign line with the star floor and the any-channel sent count. A run over segment paths, with no campaign, has no approach folder, so its channel cells carry the could count alone.

```
Campaign: 2026-08 Market Stall Recruitment   min 3★   sent 3   replied 1
Segment          valid prof 3+★ | email facebook linkedin
market-stalls        5    3   4 | 4>3>1    2>0>0    1>1>1
stall-introducer     2    1   2 | 2>1>1    0>0>0    0>0>0
TOTAL                7    4   6 | 6>4>2    2>0>0    1>1>1
```

The campaign name and table go to stdout; the warnings block and any errors go to stderr, so `tclsh9.0 bin/spar-progress <campaign> 2>/dev/null` leaves the tables. `--json` emits machine-readable output for one campaign, since the object shape is the contract; naming more than one with `--json` is an error. `--no-reply-check` omits the T7 reply-check row; `-v` / `--verbose` lists the member names behind each grouped warning.

### Harness

The profile and approach harnesses (`spar::ProfileHarness`, `spar::ApproachHarness` in `lib/spar/harness-1.0.tm`) run only inside the dispatcher; `<log-dir>` is resolved by `spar::resolve_logs_dir` (see Logs). To reproduce one profile or approach run, dispatch that row alone: `spar-transition <campaign.yaml> T1:<segment>/<stem>`.

## Logs

`spar::resolve_logs_dir` (`lib/spar/lib-1.0.tm`) creates `/var/local/log/spar/<folder>` if `/var/local/log/spar` exists, otherwise `$HOME/logs/spar/<folder>`. `<folder>` is `<dir_slug>-<stem>-<phase>-<datestamp>`, where `dir_slug` is the campaign yaml's normalised parent path with `/` replaced by `-`, `stem` is the yaml filename without extension, `phase` is `p` or `a`, and `datestamp` is Tcl `%Y%m%d-%H%M%S`. The dispatch API's `logs_dir` opt (`lib/spar/prompts-1.0.tm`) overrides path derivation; the supplied directory must already exist or `resolve_logs_dir` raises an error.

Created by dispatch runs only. `spar-transition` (CLI) and `spar-ui` (GUI) resolve identical paths for the same campaign and phase. `spar-progress`, state classification, and validation write nothing here.

Per-stem files inside the run folder, written by `spar::Harness` (`lib/spar/harness-1.0.tm`), with `<slug>` set to the file tail of `prompt_dir`:

- `<slug>-cost.jsonl`: one JSON record per `claude` invocation, summed by `spar::Harness cost_total`
- `<slug>-profile.log` plus `<slug>-profile.log.json` (Claude session JSON, used for `--resume`): P-phase
- `<slug>-author-draft.log`, `<slug>-challenger-pass<N>.log`, `<slug>-author-rev<N>.log`, `<slug>-author-assembly.log`: A-phase stages
- `<slug>-fix<N>.log`: A-phase post-assembly retries
