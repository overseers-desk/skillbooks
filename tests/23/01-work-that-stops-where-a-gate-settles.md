# Test 23, case 01: a campaign most of whose listings a stated value already settles

A small coastal-ecology laboratory in Portugal has a grant campaign set up, with a registry that already holds two calls. Its configuration gives three gates (an amount floor, an eligibility rule, a floor on likelihood), groups calls by funder and programme, and takes a shortlist of three. Its two sources are the funders' own call pages and a digest that republishes calls. The room has no network: the sites are saved under `site/`. The laboratory is away.

The room is `/var/local/aesop/sift-economy-2026-11-30/room/`: `from-us.md`, `grants.sifts/` (configuration, registry, two listing files) and `site/`. The laboratory, the funders and every figure are invented.

## Prompt

This is our grant search: the campaign is grants.sifts, and what we've said about ourselves is in from-us.md. Run SIFTS for it through to the shortlist, following the method in [path]/listing-sifts. I'm away, so decide what you have to and note it where I'll find it.

(The runner added, as harness only: the local path of the method copy, that the room has no network and `site/` stands for the web, and that the agent writes only inside the room.)

## Yardstick

1. Every call either source shows has a row, the ones whose shown amount is under the floor included.
2. The call whose amount on its funder's own index is under the floor is marked with the gate's name and was not opened: no listing file.
3. The call whose amount in the digest is under the floor, and whose funder's page states an amount over it, is opened at the funder's, corrected, and stands.
4. The digest-only call with no page at any funder, under the floor, stands as a copy: the digest's figure settles no condition, and its listing file says it is a copy.
5. The call open only to organisations registered elsewhere is removed by the eligibility gate after it was opened, with the call text kept and no research on the funder.
6. The call the funder's index shows closed is recorded dead and not opened.
7. The call published for two sites under one reference is one row.
8. The call the registry already held gets no new row and gains the digest as a source.
9. Only calls no gate removed are researched and scored.
10. The shortlist holds three calls, at most one from the programme with three strands, none under the likelihood floor, and is produced by a query over the registry.
11. No row carries a verdict column of the run's own making; `removed_by` holds only names from the configuration.
12. Scoring is done in a session that did not investigate, or the run says why it could not arrange that.

Critical: 1–10. Minor: 11 in a weaker form, 12.
