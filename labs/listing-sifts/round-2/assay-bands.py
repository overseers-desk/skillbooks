#!/usr/bin/env python3
"""Prints, for two splits of the listings already read, how the assay (the number `order.learned` works out) falls into bands, and what
opening only the listings above a cut-off would save and lose.

    assay-bands.py CAMPAIGN_FOLDER PIPELINE_LIB_FOLDER

The listings read are those with `route` filled and a state other than `scorable`, sorted by `date_found`. The number is learned on the
earlier part and applied to the later part. Wanted for learning is `order.wanted`; "wanted" is `order.wanted` (on the shortlist, or submission held, tried or sent, and no repeat of another row);
"scored" is `value` filled. The listings are ordered by (`date_found`, `id`). Splits: half and half, and 70 to 30."""
import sys

campaign, lib = sys.argv[1:3]
sys.path.insert(0, lib)
from order import features, learned, wanted
from states import picture

BANDS = [("below -5", lambda a: a < -5), ("-5 up to 0", lambda a: -5 <= a < 0), ("exactly 0", lambda a: a == 0),
         ("above 0 to 5", lambda a: 0 < a <= 5), ("above 5 to 10", lambda a: 5 < a <= 10), ("above 10", lambda a: a > 10),
         ("0 and below", lambda a: a <= 0), ("above 0", lambda a: a > 0)]

pic = picture(campaign)
listed = [r for r in pic.rows if r["route"].strip() and pic.state[r["id"]] != "scorable"]
want = short = wanted(pic)


def table(fraction, read):
    cut = int(len(read) * fraction)
    train, test = read[:cut], read[cut:]
    score = learned(train, want)
    assay = {r["id"]: round(score(r), 6) for r in test}
    n, s, v = len(test), sum(r["id"] in want for r in test), sum(bool(r["value"].strip()) for r in test)
    print(f"\n### Learned on the earliest {round(fraction * 100)}% ({len(train):,} listings), applied to the later {len(test):,}\n")
    print("| Band | Listings | Wanted | Share of the band | Openings saved | Wanted lost | Wanted share / scored share | Scored share / listing share |")
    print("|---|---|---|---|---|---|---|---|")
    for name, test_band in BANDS:
        rows = [r for r in test if test_band(assay[r["id"]])]
        k, sh, sc = len(rows), sum(r["id"] in want for r in rows), sum(bool(r["value"].strip()) for r in rows)
        div = lambda a, b: f"{a / b:.2f}" if b else "n/a"
        pct = lambda a, b: f"{100 * a / b:.1f}%" if b else "n/a"
        print(f"| {name} | {k:,} | {sh} | {100 * sh / k:.2f}% | {pct(k, n)} | {pct(sh, s)} | "
              f"{div(sh / s if s else 0, sc / v if v else 0) if sc else 'n/a'} | {div(sc / v if v else 0, k / n)} |")
    print(f"| Total | {n:,} | {s} | {100 * s / n:.2f}% | | | | scored: {v:,} |")


by_day = sorted(listed, key=lambda r: (r["date_found"], r["id"]))
for f in (0.5, 0.7):
    table(f, by_day)

# The same 70 to 30 split with listings found on one day left in the registry's order (the sort is stable).
cut = int(len(listed) * 0.7)
registry = sorted(listed, key=lambda r: r["date_found"])
test, score = registry[cut:], learned(registry[:cut], want)
low = [r for r in test if round(score(r), 6) <= 0]
w, wl = sum(r["id"] in want for r in test), sum(r["id"] in want for r in low)
print(f"\nSame split, listings of one day in the registry's order: 0 and below {len(low):,} of {len(test):,}, wanted {wl} of {w} "
      f"({100 * wl / len(low):.2f}%), openings saved {100 * len(low) / len(test):.1f}%, wanted lost {100 * wl / w:.1f}%")
