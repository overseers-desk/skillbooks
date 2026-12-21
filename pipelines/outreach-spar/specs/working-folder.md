# SPAR Campaign Directory Structure

**Applies to:** campaign planners setting up a new SPAR outreach campaign

**Prerequisite reading:** `methodology/spar.md`, `specs/campaign.md`

## Layout

An instance root holds two folders, `segments/` and `campaigns/`, and the few files the tooling reads by name beside them: `campaigns.yaml` and the `sweeper-{family}.yaml` files. Anything else at the root is invisible to it, so no fencing key exists or is needed.

```
<instance-root>/
  campaigns.yaml                  # instance defaults for campaign fields (specs/campaign.md)
  segments/
    {segment}/                    # profile documents, one per contact, directly inside
      {stem}.md
    {segment}.tsv                 # roster (schema: specs/roster.md)
    {segment}.yaml                # population definition (schema: specs/segment-schema.yaml)
    {segment}.sweep.yaml          # coverage: denominator, sources, rounds, escapes (confinement/sweeper/procedure.md 7)
    {segment}.{word}.md           # segment-scoped documents (e.g. {segment}.summary.md)
  campaigns/
    {campaign}/                   # communications log, one approach YAML per person
      {stem}.yaml
    {campaign}.yaml               # campaign definition (schema: specs/campaign.md)
    {campaign}.usp.md             # campaign-scoped documents, named {campaign}.{word}.{ext}
```

The pairing rule: a definition file and a same-stem folder of its contents sit side by side, and everything scoped to that stem is a dotted sibling (`{stem}.{word}.{ext}`). The symmetry is an affordance: an unpaired entry is visibly wrong at `ls`, and a scoped document visually belongs to its stem. This enumeration of name patterns is complete, and "The file list is closed", below, holds it closed: a file whose name matches none of them does not belong under `segments/` or `campaigns/`. Analysis notes, worklogs, and issue write-ups live at the instance root or elsewhere in the repository.

Sweep knowledge shared by a family of segments (`sweeper-{family}.yaml`, `confinement/sweeper/procedure.md` 7.1) lives at the instance root; the sweeps axis has no designed folder yet.

A `{segment}.sweep-feedback.tsv` left by an earlier layout (profile observations once queued beside the sweep file) is imported by hand into `{segment}.sweep.yaml`, each new-source or new-vocabulary line becoming a `sources` entry with its status, and then deleted; profiles now declare such entries directly (SPAR-P §4.15).

## Approaches are keyed by campaign

An approach is a campaign×contact fact: the same contact approached by two campaigns is two conversations. The approach file therefore lives in the campaign's folder, and the parent directory *is* its campaign attribution — per-campaign facts (who was approached, the earliest send) are a walk of one folder.

**One campaign × one person = one approach file.** However many roster rows a person has across the campaign's segments, the campaign approaches the person once, and the flat folder can hold only one `{stem}.yaml` for them. A filename collision when two segments carry the same stem is intended to surface, and means one of two things (see `methodology/spar.md`, "Campaigns and segments"):

- a **mis-segmentation** — the person belongs in one of the segments; fix the rosters; or
- a **genuine two-role edge case** — one person legitimately holding two roles; both roster rows stay, and the two draft approaches merge into one file, because a campaign writes to a person as someone who knows them, not as two strangers.

Either way the approach file is one.

## The `segments:` map resolves against `segments/`

Each campaign YAML names in its `segments:` map the segments it operates over, mapping each to that segment's plan block. Names resolve to `<instance-root>/segments/{segment}`. The same segment name may appear in several campaigns' maps, each with its own plan: segments are shared, plans are the campaign's.

## Conventions

**Segment names** are lowercase hyphenated nouns describing the contact type (e.g. `software-reseller`, `physiotherapy-clinic`). The name appears as the folder/file stem under `segments/`, as a key in `segments:` maps, and in progress reports.

**One roster per segment.** The file is `segments/{segment}.tsv`. The roster schema is defined in `specs/roster.md`.

**One segment file per segment.** The file is `segments/{segment}.yaml`. It defines the campaign-independent population: `discovery_criteria` (who belongs), `rating_rubric` (how useful a member is to us), `scope_note` (boundaries with neighbouring segments), and `platforms` (which platforms the population lives on, and how strongly). It carries no plan-block content; the objective, USP framings, message goal, first ask, conversion funnel, approach sequencing, and subsegments live in the campaign's per-segment plan block, because they change with the campaign's ask. The schema is defined in `specs/segment-schema.yaml`.

**Profile filenames** are `segments/{segment}/{stem}.md`, `{stem}` being the roster row's stem (`specs/roster.md`). Contact state is derived by file existence at that exact path, so the stem is the whole convention. The segment folder holds profiles only.

**Approach filenames** are `campaigns/{campaign}/{stem}.yaml`, the same stem. The campaign folder holds approaches only.

**Cross-segment duplicates are allowed.** The sweep takes care not to place one contact in two segments, but real edge cases exist (one person, two roles), so a duplicate is not by itself an error. When the approach phase meets one, it judges: fix a mis-segmentation, or preserve a genuine two-role case — and writes one approach file regardless (see above).

## Discovery by batch scripts

`spar-progress` and `spar-transition` read the `segments:` map from the campaign YAML; only named segments are processed. `spar-transition <campaign.yaml> T1` drives profile generation from the classified state machine, one campaign at a time. `T1:<segment>` narrows to a single segment, `T1:<segment>/<roster-stem>` narrows to a single contact. Add `--dry-run` to simulate without writes.

The population-tier work (the T0 sweep, T1/T3 profiling, roster validation, progress; the tiers are `methodology/spar.md`, "Campaigns and segments") also runs from a segment alone: give any of the three CLIs `segments/<name>` (or its `.yaml`) instead of a campaign YAML, or several at once (`segments/*` expands in the shell), which run as one set with one table and one total. No campaign context exists in that mode, which is the rule that a profile is campaign-independent, stated operationally; campaign-tier transitions are refused by name.

Outgoing transitions (the send and follow-up T-ids) are additionally gated by the campaign's `start_date` (`specs/campaign.md`): a campaign with no `start_date` has not launched, and nothing sends.

## Source documents

A `fact_sources` entry or an `antifacts` file shared by several campaigns describes the organisation or a product, not one campaign, and keeps a single home outside `campaigns/` (typically the parent repository). A campaign YAML names it by path; where every campaign in the instance would name the same one, `campaigns.yaml` names it once and they inherit. Only a document scoped to one campaign takes the `{campaign}.{word}.{ext}` name beside its YAML.

## What does not belong under `segments/` or `campaigns/`

- **Raw data exports** (CSV dumps, CRM exports) — place in a `data/` directory at the instance root, excluded by `.gitignore`
- **Scripts** — the SPAR batch tools live in `bin/`, not in the instance. Campaign-specific helper scripts may live at the instance root if they are not reusable.
- **SPAR's own texts** — live in the aesop repository, not duplicated per instance
- **`README.md`** — the `campaign:` display-name field and the top-of-file banner comment in the campaign YAML already introduce the campaign for humans.
- **Principles or policy prose that duplicates YAML content** — put the content into the campaign YAML's `prompt_appendices` block or the segment YAML's `discovery_criteria` first; the `campaign_principles:` path field is for content that genuinely cannot fit into the YAML.
- **Grouping parents around segments** beyond `segments/` itself: no axis-named wrapper (`rosters/`, an industry parent) may wrap segment entries. A classification of segments by role or industry is a tag inside the segment file, not a directory layer.

## Single source of truth — realm-to-owner table

Every fact about a campaign or a segment has one authoritative home, and each realm of facts has one owner document that maps its facts to fields and files. Before creating any new file in an instance, find the fact's realm below and locate its home in the owner document. If the designated home already exists, edit it; do not add a parallel file.

| Realm | Owner document |
|---|---|
| Campaign definition (sender, channels, filters, USPs, `fact_sources`, `antifacts`, `prompt_appendices`, version) | `specs/campaign.md` |
| Campaign × segment plan (objective, framings, first ask, funnel, sequencing, `stems`) | `specs/campaign.md`, per-segment plan block |
| Population definition (who belongs, rating rubric, boundaries) | `specs/segment-schema.yaml` |
| Per-contact population data (identity, channels, notes, `star_rating`) | `specs/roster.md` |
| Per-contact profile | `confinement/profiler/procedure.md` §5 |
| Engagement, campaign × contact (messages, sends, `response_likelihood`, `a_note`, `r_note`) | `confinement/author/procedure.md` |
| Instance-wide defaults for campaign fields (`antifacts`, `campaign_principles`) | `campaigns.yaml` at the instance root, schema in `specs/campaign.md` |
| Layout: which file sits where, name patterns, campaign attribution by parent directory | this document |

No fact is mapped at two altitudes: this table maps realms to owner documents, and each owner document maps its own facts to fields and files.

**Pattern-matching warning.** An existing repository may contain files or directories that predate or contradict this guidance. Their existence is not a template for new work. When the spec and a neighbouring example disagree, follow the spec. The failure mode this warning addresses is the next AI session inferring layout from what is on disk rather than from this document, then extending the unrecognised pattern further.

## The file list is closed

The layout above enumerates the name patterns under `segments/` and `campaigns/`, and that enumeration is complete: a file whose name matches none of them does not belong there, whatever produced it. Profiles and approaches run to one file per target, so the volume is open while the list is not.

What makes the list closable is that each name is the sole home of what it holds: the roster owns who we know and how to reach them, the sweep file owns coverage, a profile owns one target's assessment, an approach owns one target's messages. A further name duplicates one of them and goes stale against it, so analysis, working notes, worklogs and issue write-ups live outside `segments/` and `campaigns/`; a segment summary has a named home (`segments/{segment}.summary.md`) and stays the only one.

A second TSV created to be merged into the first one later is the recurring form of the breach, and the merge is the step that does not happen: context runs out, the user leaves, the machine reboots, the agent is stopped mid-run, and the file stays holding data nobody can account for. An agent talks itself past this whenever the roster looks inconvenient: another writer holds it (a running P or A batch, a second sweep, another session), several agents are fanning out over one segment, the findings are unvalidated and want staging, bulk merging at the end looks cheaper, a crash once ate work so an in-repo copy feels safer, a subagent should not touch shared state, the pass is only scratch, or no column fits what was found. The answer to each is the same: wait for the roster or write to it now, unproven rows marked unproven and anything homeless in `s_note` prose until the owner names a column, because scratch in a tracked directory is not scratch.

## Relationship to other documents

- `specs/campaign.md` — defines the YAML schema
- `specs/roster.md` — defines the roster column schema
- `methodology/segments.md` — criteria for deciding segment boundaries
- `methodology/uplift.md` — migrating a 1.0 instance to this layout
