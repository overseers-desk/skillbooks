__AUDIT_PREAMBLE__The profile written for __SLUG__ failed validation. Correct the deliverable in place; do not restart research, and do not rewrite sections the errors below do not touch.

Validation errors:
__ERROR_TEXT__

Working context, re-stated because a resumed session reloads skill descriptions fresh and must not assume the earlier prompt's context survived:
- OUTFILE: __OUTFILE__ — the profile document to correct

How to fix each error class:
- Front-matter errors: edit the YAML block at the top of OUTFILE. The canonical keys are `profile_date`, `star_rating` (integer 1–5, or 0 on an exclusion profile), `yield` (non-negative integer), `dependent_data` with exactly `contact_name`, `organisation`, `role`, `date_excluded`, and optionally `roster_patch`, `rows_new`, `sources_new`. Remove any other key; fold its content into the body if it is worth keeping.
- Snapshot errors (`stale_contact_name`, `stale_organisation`, `stale_role`, `stale_date_excluded`): `dependent_data` must hold what the roster row carries once your `roster_patch` is applied, since a snapshot that disagrees with the row reads as a stale profile the moment the run ends and sends the contact back to be re-profiled. Where the profile's value is the right one, add it to `roster_patch`; where the roster's is, copy it into `dependent_data`.
- Engagement-leak errors: delete the offending line or section. Warmth statements, "no prior contact" claims, records of our outreach, and angles/pitch content are campaign-bound and belong to the approach phase, never a profile (campaign-independent.md). A dated event in which the contact acted on us stays: rephrase it as their conduct under the evidence sections rather than as a correspondence log.
- Roster errors (duplicates, shared inbox, unreachable-without-exclusion) and roster_patch rejections: correct the declaration in OUTFILE's front matter — the `roster_patch:` block and `star_rating` are what the harness applies to the roster; you write no TSV. A `rows_new` or `sources_new` rejection (a stem the roster already holds, a source name the census already holds, a `discovered_via` not leading with `profile:<stem>`) is corrected or removed in the same block; the whole set lands together or not at all. An unreachable-without-exclusion error means declaring a found channel in roster_patch or setting `date_excluded` there.

Do not commit, reset, or inspect version control. When every listed error is corrected on disk, the task is done — stop.
