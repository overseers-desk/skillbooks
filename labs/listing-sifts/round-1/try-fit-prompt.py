#!/usr/bin/env python3
"""Try wordings of the fit judge's prompt on a few listings, before one is used on all of them.

Usage: try-fit-prompt.py <campaign-directory> make PROMPT.md... --jobs IDS-FILE
       try-fit-prompt.py <campaign-directory> compare NAME... --answers ANSWERS-FILE
A PROMPT.md is written as the pipeline's confinement/fit-judge/prompt.md is, and its file name without `.md` names the wording. `make` writes the listings
the ids file lists as the fit judge's batches, data/batches/try-<name>-<stamp>-<n>.md, in an order of its own for each wording, and prints
their paths: give each to a fresh fit judge.
`compare` reads what the judges wrote and prints, for each wording, how often a listing the applicant would submit to has a higher fit than
one the applicant would not, then every answered listing with its fit under each. ANSWERS-FILE holds an id, a tab and yes, no or either on
each line; what follows a second tab is ignored. A wording run more than once counts with the mean of a listing's fits, and one changed
since it was run needs a new name. Neither command changes the registry.
"""
import argparse, random, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "pipelines" / "listing-sifts" / "lib"))
import batches, registry
from shortlist import fit_from, fit_of


def make(c, a):
    rows, ids = {r["id"]: r for r in c.rows}, Path(a.jobs).read_text().split()
    if lacking := [i for i in ids if i not in rows or not batches.listing_path(c.d, i).exists()]:
        sys.exit(f"no row or no listing file: {', '.join(lacking)}")
    for path in a.prompts:
        batches.fit_batches(c, random.sample([rows[i] for i in ids], len(ids)), job=f"try-{Path(path).stem}", prompt=path)


def fits(c, name):
    """{id: the mean of its fits} from the wording's result files."""
    found = {}
    for f in sorted((c.d / "data" / "batches").glob("try-*.jsonl")):
        if re.fullmatch(rf"try-{re.escape(name)}-\d{{8}}-\d{{6}}-\d+", f.stem):
            lines, bad = registry.read_jsonl(f)
            for l in lines:
                fit = fit_of(fit_from(l))
                if fit is None:
                    bad.append(f"{l['key']} in {f.name} has no subject and role from 0 to 100")
                else:
                    found.setdefault(l["key"], []).append(fit)
            print(*bad, sep="\n", end="\n" * bool(bad), file=sys.stderr)
    if not found:
        sys.exit(f"no result file of a wording named {name}")
    return {i: sum(x) / len(x) for i, x in found.items()}


def compare(c, a):
    answers = dict(l.split("\t")[:2] for l in Path(a.answers).read_text().split("\n") if l.strip())
    if odd := {i: x for i, x in answers.items() if x not in ("yes", "no", "either")}:
        sys.exit(f"answers other than yes, no and either: {odd}")
    rows, by = {r["id"]: r for r in c.rows}, {n: fits(c, n) for n in a.names}
    print("wording\ta yes above a no\tyes\tno")
    for n, f in by.items():
        yes, no = ([f[i] for i, x in answers.items() if x == w and i in f] for w in ("yes", "no"))
        pairs = [(y > z) + (y == z) / 2 for y in yes for z in no]
        print(f"{n}\t{f'{sum(pairs) / len(pairs):.0%}' if pairs else '-'}\t{len(yes)}\t{len(no)}")
    print("\n" + "\t".join(["answer", "id", *by, "title", "on_behalf_of"]))
    last = by[a.names[-1]]
    for i, x in sorted(answers.items(), key=lambda e: (e[1], -last.get(e[0], -1))):
        r = rows.get(i, {})
        print("\t".join([x, i, *(f"{f[i]:.0f}" if i in f else "" for f in by.values()), r.get("title", ""), r.get("on_behalf_of", "")]))


def main():
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("campaign")
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("prompts", nargs="+")
    m.add_argument("--jobs", required=True)
    k = sub.add_parser("compare")
    k.add_argument("names", nargs="+")
    k.add_argument("--answers", required=True)
    a = p.parse_args()
    (make if a.cmd == "make" else compare)(batches.Campaign(a.campaign), a)


if __name__ == "__main__":
    main()
