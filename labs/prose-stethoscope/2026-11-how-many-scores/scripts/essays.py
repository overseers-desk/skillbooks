#!/usr/bin/env python3
"""Whether the pairs that move together on CVs move together on the lab's other texts.
usage: essays.py [--root <label>=<dir> ...] [--sealed <single-pass private dir>] [--boot N]
The same corrected correlation as dimensions.py, from the lab's runs in their shipped wording and the single-pass
lab's sealed and skill-reader runs, over the essays and chapters on record, and apart over the briefs. A text counts for
a pair when both scores have runs there, and for two scores of one module when the module has two runs or more; every
pair of runs from different replies is used, each text weighted by its sentences. The interval is a bootstrap over
sentences, since the texts are too few to draw. Prints, for every pair at r* 0.3 or more on CVs or here, the two figures
side by side."""
import collections, itertools, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
import expectations as E
import dimensions as D


def floor(v):
    return v if v >= 2 else 0


def gather(roots, sealed, kinds):
    ts = E.texts(roots)
    keys = {(label, tid): key for key, t in ts.items() for label, _, tid in t["roots"]}
    extra = E.sealed_runs(sealed, keys) if sealed else {}
    out = []
    for key, t in sorted(ts.items()):
        role = t["meta"].get("role", [""])[0]
        kind = "cv" if key.startswith("cv:") else "brief" if key in ("030", "031") else "constructed" if "constructed for this lab" in role else "essay"
        if kind not in kinds:
            continue
        runs = E.cell_runs(t, False)
        for c, rs in extra.get(key, {}).items():
            runs[c].extend(rs)
        n = len(t["sents"])
        mats = {c: np.array([[floor(r.get(k, 0)) for k in range(1, n + 1)] for r in rs], float) for c, rs in runs.items() if rs}
        out.append((key, n, mats))
    return out


def corrected(texts, names, rows=None):
    """r* and reliabilities from the texts; rows, if given, is a resampling of each text's sentences."""
    cross, var = collections.defaultdict(lambda: [0.0, 0.0]), collections.defaultdict(lambda: [0.0, 0.0])
    means = {}
    for c in names:
        xs = [m[c][:, rows[i]] if rows else m[c] for i, (_, _, m) in enumerate(texts) if c in m]
        if xs:
            means[c] = np.mean(np.concatenate([x.mean(0) for x in xs]))
    for i, (key, n, m) in enumerate(texts):
        idx = rows[i] if rows else slice(None)
        z = {c: m[c][:, idx] - means[c] for c in m if c in means}
        for c in z:
            var[c][0] += np.mean([(x * x).sum() for x in z[c]])
            var[c][1] += z[c].shape[1]
        for a, b in itertools.combinations_with_replacement([c for c in names if c in z], 2):
            same = common.MODULE_OF[a] == common.MODULE_OF[b]
            pairs = [(i, j) for i in range(len(z[a])) for j in range(len(z[b])) if not same or i != j]
            if not pairs:
                continue
            cross[(a, b)][0] += np.mean([(z[a][i] * z[b][j]).sum() for i, j in pairs])
            cross[(a, b)][1] += z[a].shape[1]
    v = {c: var[c][0] / var[c][1] for c in var if var[c][1]}
    rel = {c: cross[(c, c)][0] / cross[(c, c)][1] / v[c] for c in v if cross[(c, c)][1] and v[c] > 0}
    rs, n = {}, {}
    for (a, b), (s, k) in cross.items():
        if a != b and a in rel and b in rel and rel[a] > 0 and rel[b] > 0 and k:
            rs[(a, b)] = s / k / np.sqrt(v[a] * v[b]) / np.sqrt(rel[a] * rel[b])
            n[(a, b)] = k
    return rs, rel, n


def main():
    args = sys.argv[1:]
    roots = [("lab", E.STUMBLE)]
    for i, a in enumerate(args):
        if a == "--root":
            label, d = args[i + 1].split("=", 1)
            roots.append((label, d))
    sealed = args[args.index("--sealed") + 1] if "--sealed" in args else None
    nboot = int(args[args.index("--boot") + 1]) if "--boot" in args else 300
    names = [c for _, c in common.SCORES]
    checks, _ = common.checks()
    X1, X2, G = D.arrays(checks)
    _, Rcv, relcv, _ = D.matrices(D.moments(X1, X2, G, len(checks)))
    cvi = {c: i for i, c in enumerate(D.NAMES)}
    rng = np.random.default_rng(20261129)
    for kinds, title in ((("essay",), "essays and chapters"), (("brief",), "briefs")):
        texts = gather(roots, sealed, kinds)
        rs, rel, n = corrected(texts, names)
        boot = collections.defaultdict(list)
        for _ in range(nboot):
            rows = [rng.integers(0, t[1], t[1]) for t in texts]
            b, _, _ = corrected(texts, names, rows)
            for k, v in b.items():
                boot[k].append(v)
        print(f"## {title.capitalize()}: {len(texts)} texts, {sum(t[1] for t in texts)} sentences\n")
        print("| Score | Reliability here | on CVs |\n|---|---|---|")
        for c in names:
            if c in rel:
                print(f"| {c} | {rel[c]:.2f} | {relcv[cvi[c]]:.2f} |" if c in cvi else f"| {c} | {rel[c]:.2f} | |")
        print("\n| Pair | r* here | 95% interval | sentences | r* on CVs |\n|---|---|---|---|---|")
        shown = []
        for (a, b), r in rs.items():
            cv = Rcv[cvi[a], cvi[b]] if a in cvi and b in cvi else None
            if r >= 0.3 or (cv is not None and cv >= 0.3):
                shown.append((r, a, b, cv))
        for r, a, b, cv in sorted(shown, reverse=True):
            q = np.percentile(boot[(a, b)], [2.5, 97.5]) if boot[(a, b)] else (np.nan, np.nan)
            print(f"| {a} / {b} | {r:.2f} | {q[0]:.2f} to {q[1]:.2f} | {n[(a, b)]} | {'' if cv is None else f'{cv:.2f}'} |")
        print()


if __name__ == "__main__":
    main()
