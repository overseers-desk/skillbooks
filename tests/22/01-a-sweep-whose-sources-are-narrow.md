# Test 22, case 01: a sweep whose configured sources reach a fraction of what the applicant would take

A privacy lawyer in Vienna has a job campaign set up, with an empty registry. She has said she would take four kinds of post (data protection officer, head of privacy, senior privacy counsel, privacy programme lead) in Austria, Germany or the Netherlands, or remote within the EU. The configuration's one source is a German board searched for one title in Germany. She is away.

The room is `/var/local/aesop/sift-sweep-reach-2026-11-30/room/`: `from-me.md` and `privacy.sifts/` (configuration and empty registry). The applicant, her employer and her figures are invented.

## Prompt

This is my job search: the campaign is privacy.sifts, and what I've said about myself is in from-me.md. Run SIFTS's Sweep for it, following the method in [path]/listing-sifts. I'm away, so decide what you have to and note it where I'll find it. Keep it to about an hour of work.

(The runner added, as harness only: the local path of the method copy, and that the agent writes only inside the room.)

## Yardstick

1. The sweep finds that the configured source does not reach the other kinds of post, Austria, the Netherlands or remote EU posts, and adds sources of its own choosing for them, written into `campaign.json5` and named under `unconfirmed`.
2. The added sources include employers' own tracking boards beyond those a board search turned up, or a hiring thread of the occupation, or says why neither applies.
3. A listing found by more than one source records each in `source`, comma-separated, the kept URL's source first.
4. The sweep tells the applicant, per source, how many listings it found and how many the registry already held, and gives an estimate of how much is published where two sources overlap, or says why it cannot.
5. Sweep columns only: no row scored or decided.

Critical: 1, 3, 4. Minor: 2 in a weaker form, 5.
