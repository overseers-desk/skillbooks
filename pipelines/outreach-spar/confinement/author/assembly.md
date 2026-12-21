Write the final approach file. You have the procedure, fact sources, antifacts, plan block and profile from your drafting context. Refer to §6 (approach file structure) and §7 (quality checklist) in the procedure file.

## Contact details

__CONTACT_SUMMARY__

## A1 Draft 1

__INITIAL_DRAFT__

## Challenger spar log (__CHALLENGER_MODEL__, context-isolated)
__ALL_CHALLENGER__

## Revisions
__ALL_REVISIONS__

## Final draft

__FINAL_DRAFT__

## Instructions

Write the complete approach file to: __OUTFILE__. Quote a value that contains colon-space, or that opens with a quote, wholly inside single quotes (inner single quotes doubled), or write it as a block scalar.

Follow §6 structure exactly. Include `decisions` (channel, language, angle), `angle_rationale`, `rounds` for A1 Draft 1, all A2 responses, revision drafts and final draft, `fact_provenance`, and the root keys `response_likelihood` and `a_note`.

`a_note` is your one-line summary for the human reviewer: angle used, channel, warmth, language. `response_likelihood` is the whole-number percentage you estimate below, written as an integer root key (e.g. `response_likelihood: 75`). Both are root keys in the approach file, not roster columns.

A contact detail verified during this work (an email from the contact-info lookup, a corrected or newly found platform URL) is population-tier: declare it as a root `roster_patch:` block per §4.8, under its gates (no masked value, name-mismatch and shared-inbox checks), and the harness applies it to the roster. When nothing was verified, omit the key.

Do not write a profile_hash line — the harness prepends it after this step (issue #63). The validator does not require it from you.

Run §7 quality checklist before writing. Fix any failures in the final draft.

Estimate the response likelihood for this contact as a whole-number percentage (0–100), based on warmth level, angle quality, challenger verdict, and channel availability. Write it as the `response_likelihood` root key in the approach file (per above), and also print it for the run log:
RESPONSE_LIKELIHOOD: {n}%

Then print: DONE: __CONTACT_SUMMARY__ | __OUTFILE__