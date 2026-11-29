#!/usr/bin/env python3
"""Whether a shared call scores the same sentences lower or stops hearing them.
usage: shift.py <runs-dir> <materials-dir> <archive> [--cells <root> ...]
Over the corpus texts, with their recorded separate runs read from the archive: how far a module's scores
over every sentence of a text agree between two separate runs and between a shared run and a separate one;
what a shared run gives where both separate runs flag; and how many flags a shared run at 3 or more has in
common with a separate run at 4 or more. With --cells, a line for each lab text gives each module's sum of
scores and flags a run under each arrangement, for the modules its recorded runs hold."""
import collections, glob, json, os, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "skills", "prose-stethoscope"))
import arrange, compare
import stethoscope  # for the rule that splits a paragraph into sentences


SHARING = [a for a in compare.ARRANGEMENTS if a not in ("separate", "chain")] + ["chain"]  # the chain has no run in private/runs; its column stays last, empty


def corr(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sx, sy = sum((a - mx) ** 2 for a in x) ** .5, sum((b - my) ** 2 for b in y) ** .5
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else None


if __name__ == "__main__":
    runs_dir, mat_dir, archive = sys.argv[1:4]
    roots = sys.argv[sys.argv.index("--cells") + 1:] if "--cells" in sys.argv else []
    res = collections.defaultdict(lambda: collections.defaultdict(list))
    fate = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    at3 = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    for path in sorted(glob.glob(f"{mat_dir}/*.json")):
        material = json.load(open(path))
        if not material["source"].startswith("corpus "):
            continue
        mid = os.path.splitext(os.path.basename(path))[0]
        got = compare.load(runs_dir, mid, material, archive, [], "primed")
        sep = got["separate"]
        text = arrange.parts(next(iter(material["modules"].values()))["prompt"])["text"]
        sents = [f"{pi}.{si}" for pi, p in enumerate(text.split("\n\n"), 1)
                 for si, _ in enumerate(stethoscope.SPLIT.split(re.sub(r"^\[P\d+\] ", "", p)), 1)]
        for m, v in material["modules"].items():
            nc = len(v["columns"])
            def vec(run):
                rows = run["mods"].get(m, {})
                return [x if x >= 2 else 0 for k in sents for x in rows.get(k, [0] * nc)]
            s1, s2 = vec(sep[0]), vec(sep[1])
            c = corr(s1, s2)
            if c is not None:
                res[m]["separate"].append(c)
            for arr in SHARING:
                if arr not in got or (arr == "three" and m in compare.APART):
                    continue
                for r in got[arr]:
                    x = vec(r)
                    for a, b, z in zip(s1, s2, x):
                        if a >= 4 and b >= 4:
                            fate[m][arr]["4+" if z >= 4 else str(z) if z >= 2 else "nothing"] += 1
                    for s in (s1, s2):
                        c = corr(x, s)
                        if c is not None:
                            res[m][arr].append(c)
                        f3, f4 = {i for i, z in enumerate(x) if z >= 3}, {i for i, z in enumerate(s) if z >= 4}
                        at3[m][arr][0] += 2 * len(f3 & f4)
                        at3[m][arr][1] += len(f3) + len(f4)
    print("| Module | Correlation of scores over every sentence: two separate runs | " + " | ".join(f"{a} with separate" for a in SHARING) + " | "
          + " | ".join(f"Where both separate runs flag, {a} gives 4+ / 3 / 2 / nothing" for a in SHARING) + " | "
          + " | ".join(f"Flags in common, {a} at 3+ with separate at 4+" for a in SHARING) + " |")
    print("|" + "---|" * (2 + 3 * len(SHARING)))
    for m in res:
        c = lambda a: f"{statistics.mean(res[m][a]):.2f}" if res[m].get(a) else ""
        def f(a):
            t = fate[m][a]
            return " / ".join(str(t[k]) for k in ("4+", "3", "2", "nothing")) + f" of {sum(t.values())}" if t else ""
        sh = lambda a: f"{at3[m][a][0] / at3[m][a][1]:.0%}" if at3[m][a][1] else ""
        print(f"| {m} | {c('separate')} | " + " | ".join([c(a) for a in SHARING] + [f(a) for a in SHARING] + [sh(a) for a in SHARING]) + " |")
    if roots:
        print("\nLab texts, each module's sum of scores / flags a run:\n")
        for path in sorted(glob.glob(f"{mat_dir}/*.json")):
            material = json.load(open(path))
            if not material["source"].startswith("lab "):
                continue
            mid = os.path.splitext(os.path.basename(path))[0]
            got = compare.load(runs_dir, mid, material, None, roots, "primed")
            sep = got.get("separate")
            if not sep:
                continue
            cell = lambda runs, m: f"{statistics.mean(compare.total(r, m) for r in runs):.0f} / {statistics.mean(len(compare.flags(r, m)) for r in runs):.1f}"
            out = [f"{m}: separate {cell(sep, m)}" + "".join(f", {a} {cell(got[a], m)}" for a in SHARING
                   if a in got and not (a == "three" and m in compare.APART)) for m in material["modules"] if m in sep[0]["mods"]]
            print(f"- {mid}. " + "; ".join(out))
