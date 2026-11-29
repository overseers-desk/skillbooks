#!/usr/bin/env python3
"""Set the arrangements of each text beside one another: expectations met, flags, scores, tokens and cost.
usage: compare.py <runs-dir> <materials-dir> [--separate <archive>] [--cells <root> ...] [--mode clean|primed]
The runs are arrange.py's, each reply parsed again here. Under --mode primed the separate arrangement can come
from calls already on record: with --separate, a corpus text's own listen is read from that archive; with
--cells, a lab text's runs are read from the cells under those roots, counting only runs made with the prompt
the material holds. The second table is over the corpus texts alone, whose separate runs are complete.
A score below 2 counts as none, since a module asked alone reports no row below 2."""
import collections, glob, json, os, re, statistics, sys, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arrange

FLAG = 4
APART = ("flow", "faults")  # the modules the three arrangement leaves in calls of their own
ARRANGEMENTS = ("separate", "three", "one", "chain", "multi-turn", "multi-turn-reversed", *arrange.ORDERS)


def options(args):
    archive = args[args.index("--separate") + 1] if "--separate" in args else None
    roots = []
    if "--cells" in args:
        for a in args[args.index("--cells") + 1:]:
            if a.startswith("--"):
                break
            roots.append(a)
    return archive, roots, args[args.index("--mode") + 1] if "--mode" in args else "primed"


def tokens(u):
    """Tokens read new, tokens read from cache, tokens written."""
    return (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0), u.get("cache_read_input_tokens") or 0, u.get("output_tokens") or 0


def recorded(material, archive):
    """A corpus text's own listen: for each of its runs, every module's rows and tokens."""
    unit = material["source"].split(" ", 1)[1]
    by = collections.defaultdict(list)
    with tarfile.open(archive, "r:zst") as tf:
        for m in sorted((m for m in tf if m.isfile() and m.name.startswith(unit + "/")), key=lambda m: m.name):
            r = json.load(tf.extractfile(m))
            rows = arrange.parse(r["reply"], material, [r["module"]])[0]
            by[r["module"]].append(({k: v[r["module"]] for k, v in rows.items()}, tokens(r["usage"])))
    n = min(len(v) for v in by.values())
    return [{"mods": {m: by[m][i][0] for m in by}, "tok": {m: by[m][i][1] for m in by}, "unbilled": set(by), "calls": len(by)} for i in range(n)]


def cells(material, roots):
    """A lab text's recorded runs, module by module, as {module: [{sentence: [scores]}, ...]}."""
    back = {str(v): k for k, v in material["where"].items()}
    text = material["source"].split()[-1]
    by = {}
    for m, pf in material.get("cells", {}).items():
        for root in roots:
            path = f"{root}/runs/{pf}/claude-opus-5-5+{text}.json"
            if not os.path.exists(path):
                continue
            for b in json.load(open(path))["batches"]:
                if b["assembled_prompt"] == material["modules"][m]["prompt"] and not b.get("overrides"):
                    by.setdefault(m, []).extend({back[k]: v["s"] for k, v in r["rows"].items() if k in back} for r in b["runs"] if r["valid"])
    return by


def load(runs_dir, mid, material, archive, roots, mode):
    """{arrangement: [run, ...]}: a run holds each module's rows, each module's tokens, and what its replies cost."""
    files = collections.defaultdict(list)
    for f in glob.glob(f"{runs_dir}/{mid}__*__{mode}__r*.json"):
        d = json.load(open(f))
        if d["complete"]:
            files[(d["arrangement"], d["run"])].append(d)
    out = {}
    for (arr, r), ds in sorted(files.items()):
        run = {"mods": collections.defaultdict(dict), "tok": {}, "unbilled": set(), "cost": 0.0, "misfit": 0, "regrouped": 0, "calls": len(ds)}
        for d in ds:
            rows, _, bad, regrouped = arrange.parse(d["result"], material, d["modules"])
            for k, row in rows.items():
                for m, sc in row.items():
                    run["mods"][m][k] = sc
            for m in d["modules"]:
                run["mods"].setdefault(m, {})
            run["tok"][d["call"]] = tokens(d.get("usage") or {})
            run["cost"] += d.get("cost") or 0
            run["misfit"] += bad
            run["regrouped"] += regrouped
        out.setdefault(arr, []).append(run)
    if mode == "primed" and "separate" not in out:
        if archive and material["source"].startswith("corpus "):
            out["separate"] = recorded(material, archive)
        elif roots and material["source"].startswith("lab "):
            by = cells(material, roots)
            if by:
                out["separate"] = [{"mods": {m: by[m][i] for m in by}, "tok": {}, "unbilled": set(), "calls": len(by)} for i in range(min(len(v) for v in by.values()))]
    return out


def whole(arr, runs, sep):
    """An three run holds the shared call alone; flow and faults come from the separate run of the same number,
    the separate runs taken in turn where a text has fewer of them."""
    if arr != "three" or not sep:
        return runs
    done = []
    for i, r in enumerate(runs):
        s = sep[i % len(sep)]
        mods, tok, unbilled = dict(r["mods"]), dict(r["tok"]), set(r["unbilled"])
        for m in APART:
            if m in s["mods"]:
                mods[m] = s["mods"][m]
                if m in s["tok"]:
                    tok[m] = s["tok"][m]
                    unbilled.add(m)
        done.append(dict(r, mods=mods, tok=tok, unbilled=unbilled, calls=r["calls"] + sum(m in s["mods"] for m in APART)))
    return done


def flags(run, m):
    return {(k, i) for k, sc in run["mods"].get(m, {}).items() for i, x in enumerate(sc) if x >= FLAG}


def total(run, m):
    return sum(x for sc in run["mods"].get(m, {}).values() for x in sc if x >= 2)


def expectations(material, runs, modules):
    """Flags met and quiets broken by the rule of the reader-stumble-scores lab's tally.py."""
    where = material.get("where") or {}
    cols = [(m, i, c) for m in modules for i, c in enumerate(material["modules"][m]["columns"])]
    rows = []
    for r in runs:
        d = {}
        for m in modules:
            for k, sc in r["mods"].get(m, {}).items():
                if k in where:
                    d.setdefault(str(where[k]), {})[m] = sc
        rows.append(d)
    met, tot, quiet = collections.Counter(), collections.Counter(), [0, 0]
    for kind in ("flag", "quiet"):
        for line in material.get("expectations", {}).get(kind, []):
            offences, sents, label = line.split(" ", 2)
            use = [(m, i) for m, i, c in cols if offences == "any" or c in offences.split(",")]
            if not use or not rows:
                continue
            hot = lambda r, k: k in r and any(r[k][m][i] >= FLAG for m, i in use if m in r[k])
            listed = lambda r: list(r) if sents == "all" else sents.split(",")
            if kind == "flag":
                won = sum(any(hot(r, k) for k in listed(r)) for r in rows) * 2 > len(rows)
                src = re.match(r"\[(\w+)", label)
                src = src.group(1) if src else "unmarked"
                tot[src] += 1
                met[src] += won
            else:
                places = {k for r in rows for k in listed(r) if k.lstrip("-").isdigit()}
                near = lambda r, k: any(hot(r, n) for n in (str(int(k) - 1), k, str(int(k) + 1)) if n in places)
                quiet[0] += any(sum(near(r, k) for r in rows) * 2 > len(rows) for k in places)
                quiet[1] += 1
    return met, tot, quiet


def shown(met, tot, quiet):
    return ", ".join(f"{s} {met[s]}/{tot[s]}" for s in tot) or "none set", f"{quiet[0]}/{quiet[1]}"


def rates(runs_dir, mode):
    """Dollars a token read new and a token written, fitted to the bills of this folder's calls that read nothing from cache."""
    xs = []
    for f in glob.glob(f"{runs_dir}/*__{mode}__r*.json"):
        d = json.load(open(f))
        if d.get("cost") and d.get("usage") and not tokens(d["usage"])[1]:
            xs.append((tokens(d["usage"])[0], tokens(d["usage"])[2], d["cost"]))
    if len(xs) < 3:
        return None
    a11, a12, a22 = sum(i * i for i, o, c in xs), sum(i * o for i, o, c in xs), sum(o * o for i, o, c in xs)
    b1, b2 = sum(i * c for i, o, c in xs), sum(o * c for i, o, c in xs)
    det = a11 * a22 - a12 * a12
    return (b1 * a22 - b2 * a12) / det, (a11 * b2 - a12 * b1) / det


if __name__ == "__main__":
    runs_dir, mat_dir = sys.argv[1], sys.argv[2]
    archive, roots, mode = options(sys.argv[3:])
    rate = rates(runs_dir, mode)
    sums = collections.defaultdict(lambda: collections.defaultdict(dict))  # module -> arrangement -> text -> [sum per run]
    agr = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    nflag = collections.defaultdict(lambda: collections.defaultdict(list))
    print("| Text | Arrangement | Runs | Calls a run | Flags met, by source | Quiets broken | Sentences flagged a run | Rows that do not fit | Rows regrouped | Tokens a run: read new / read from cache / written | Cost a run |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for path in sorted(glob.glob(f"{mat_dir}/*.json")):
        mid = os.path.splitext(os.path.basename(path))[0]
        material = json.load(open(path))
        got = load(runs_dir, mid, material, archive, roots, mode)
        sep = got.get("separate")
        if len(got) < 2:
            continue
        for arr in ARRANGEMENTS:
            if arr not in got:
                continue
            runs = whole(arr, got[arr], sep)
            modules = [m for m in material["modules"] if any(m in r["mods"] for r in runs)]
            if sep:  # a text whose recorded separate runs lack a module is compared on the modules they hold
                modules = [m for m in modules if m in sep[0]["mods"]]
            fl, qu = shown(*expectations(material, runs, modules))
            per = " ".join(str(len({k for m in modules for k, _ in flags(r, m)})) for r in runs)
            tok = [statistics.mean(sum(t[i] for t in r["tok"].values()) for r in runs) for i in range(3)]
            cost = ""
            if rate and tok[0]:  # what the calls made here were billed, and the fitted rates for calls taken from the record
                cost = "$%.2f" % statistics.mean(r.get("cost", 0) + sum(rate[0] * r["tok"][m][0] + rate[1] * r["tok"][m][2] for m in r["unbilled"]) for r in runs)
            print(f"| {mid} | {arr} | {len(runs)} | {runs[0]['calls']} | {fl} | {qu} | {per} | {sum(r.get('misfit', 0) for r in runs)} | "
                  f"{sum(r.get('regrouped', 0) for r in runs)} | {'{:,.0f} / {:,.0f} / {:,.0f}'.format(*tok) if tok[0] else ''} | {cost} |")
            if not material["source"].startswith("corpus ") or not sep:
                continue
            for m in modules:
                if arr == "three" and m in APART:
                    continue
                sums[m][arr][mid] = [total(r, m) for r in runs]
                nflag[m][arr].append(statistics.mean(len(flags(r, m)) for r in runs))
                pairs = [(a, b) for a in runs for b in sep] if arr != "separate" else [(sep[i], sep[j]) for i in range(len(sep)) for j in range(i + 1, len(sep))]
                for a, b in pairs:
                    fa, fb = flags(a, m), flags(b, m)
                    agr[m][arr][0] += 2 * len(fa & fb)
                    agr[m][arr][1] += len(fa) + len(fb)
    if rate:
        print(f"\nA call taken from the record is costed at the rates fitted to this folder's bills: ${rate[0] * 1e6:.2f} a million tokens read new, ${rate[1] * 1e6:.2f} a million written.")
    arrs = [a for a in ARRANGEMENTS if any(sums[m].get(a) for m in sums)]
    others = [a for a in arrs if a != "separate"]
    print("\nOver the corpus texts:\n")
    print("| Module | " + " | ".join(["Sum of scores a text: " + arrs[0]] + arrs[1:] + ["Flags a run: " + arrs[0]] + arrs[1:]
          + [f"Texts where {a} is lower / higher than separate by more than the separate runs differ" for a in others]
          + ["Flags in common with a separate run: " + arrs[0]] + arrs[1:]) + " |")
    print("|" + "---|" * (1 + 3 * len(arrs) + len(others)))
    for m in sums:
        mean = lambda arr: f"{statistics.mean(statistics.mean(v) for v in sums[m][arr].values()):.1f}" if sums[m].get(arr) else ""
        nf = lambda arr: f"{statistics.mean(nflag[m][arr]):.1f}" if nflag[m].get(arr) else ""
        def moved(arr):
            lo = hi = n = 0
            for mid, v in sums[m].get(arr, {}).items():
                base = sums[m]["separate"].get(mid)
                if base:
                    n += 1
                    spread = max(base) - min(base)
                    lo += statistics.mean(v) < statistics.mean(base) - spread
                    hi += statistics.mean(v) > statistics.mean(base) + spread
            return f"{lo} / {hi} of {n}" if n else ""
        ag = lambda arr: f"{agr[m][arr][0] / agr[m][arr][1]:.0%}" if agr[m][arr][1] else ""
        print(f"| {m} | " + " | ".join([mean(a) for a in arrs] + [nf(a) for a in arrs] + [moved(a) for a in others] + [ag(a) for a in arrs]) + " |")
