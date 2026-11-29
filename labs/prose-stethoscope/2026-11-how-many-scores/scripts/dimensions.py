#!/usr/bin/env python3
"""How many separate things the readers of a CV check tell apart, from the corpus's complete checks.
usage: dimensions.py [--archive <path>] [--boot N] [--perm N] [--centred] [--flags] [--kinds]
Every sentence of every check is a row; each of the 22 scores a CV check runs gives two columns, its two runs. Two
scores are compared only across replies: the correlation of score a in one run with score b in the other run of b's
module, averaged both ways, which for two modules' scores is any two calls and for one module's two scores is its two
calls. A score's correlation with its own second run is its reliability, and dividing a pair's figure by the root of
the two reliabilities gives the correlation of what the readers hear in the two scores once run-to-run noise is taken
out (Spearman's correction). A score below 2 counts as 0. --centred takes each check's mean out of each column first, so
only sentence-to-sentence differences inside a CV count; --kinds does so within each sort of sentence of a check (the
sentences in its paragraph, 1, 2 or 3 and more, by its length, under 12 words, under 25 or longer), which takes out what
two scores share only by both firing on a CV's prose and not its list lines; --flags uses 1 for 4 or more and 0 below,
as a report does.
Prints the reliabilities; the corrected matrix with a bootstrap over checks; its eigenvalues against a parallel analysis
whose null keeps each score's two runs together and shuffles sentences between scores; a principal-axis factoring with
the reliabilities as communalities; the average-linkage tree; each score's share of what it hears that the other 21
do not; the agreement one reply adds when it scores two columns at once; and the flag index the caller computed."""
import collections, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

S = common.CV_SCORES
NAMES = [c for _, c in S]
SHORT = {"forgotten-beat": "fb", "unanchored-reference": "ur", "missing-link": "ml", "out-of-order": "oo", "repetition": "rp",
         "contradiction": "ct", "purpose-unclear": "pu", "register-shift": "rs", "long-dependency": "ld", "total": "to",
         "defensive": "df", "glib": "gl", "explained-to": "ex", "lowered-standing": "lo", "height": "ht", "level": "lv",
         "frame": "fr", "learning-path": "lp", "work": "wk", "must-not-conclude": "mn", "restate": "re", "grain": "gr"}


def arrays(checks, centred=False, flags=False, kinds=False):
    """X1, X2: rows by score, each score's first and second run; G: the check each row belongs to. With kinds, each
    column is centred within each sort of sentence of each check, so a pair counts only for moving together among
    sentences of one sort."""
    a, b, g = [], [], []
    for i, c in enumerate(checks):
        keys, cols = common.table(c)
        x1 = np.array([cols[s][0] for s in S], float).T
        x2 = np.array([cols[s][1] for s in S], float).T
        if flags:
            x1, x2 = (x1 >= common.FLAG).astype(float), (x2 >= common.FLAG).astype(float)
        if centred:
            x1, x2 = x1 - x1.mean(0), x2 - x2.mean(0)
        if kinds:
            sort = np.array([hash(c["kind"].get(k, (9, 9))) for k in keys])
            for v in set(sort):
                m = sort == v
                x1[m], x2[m] = x1[m] - x1[m].mean(0), x2[m] - x2[m].mean(0)
        a.append(x1); b.append(x2); g += [i] * len(keys)
    return np.vstack(a), np.vstack(b), np.array(g)


def moments(X1, X2, G, n):
    """Per check: count, sums and cross-products, so a bootstrap over checks only reweights them."""
    k = X1.shape[1]
    out = {"n": np.zeros(n), "s1": np.zeros((n, k)), "s2": np.zeros((n, k)), "p12": np.zeros((n, k, k)),
           "p11": np.zeros((n, k)), "p22": np.zeros((n, k)), "q11": np.zeros((n, k, k))}
    for i in range(n):
        m = G == i
        a, b = X1[m], X2[m]
        out["n"][i] = m.sum()
        out["s1"][i], out["s2"][i] = a.sum(0), b.sum(0)
        out["p12"][i] = a.T @ b
        out["q11"][i] = a.T @ a
        out["p11"][i], out["p22"][i] = (a * a).sum(0), (b * b).sum(0)
    return out


def matrices(mo, w=None):
    """From the moments, weighted by how often each check was drawn: the cross-reply matrix R (reliabilities on its
    diagonal), the corrected matrix R*, the reliabilities, and the same-reply matrix of the first runs."""
    w = np.ones(len(mo["n"])) if w is None else w
    n = w @ mo["n"]
    m1, m2 = (w @ mo["s1"]) / n, (w @ mo["s2"]) / n
    c12 = np.einsum("i,ijk->jk", w, mo["p12"]) / n - np.outer(m1, m2)
    v1, v2 = (w @ mo["p11"]) / n - m1 ** 2, (w @ mo["p22"]) / n - m2 ** 2
    r12 = c12 / np.sqrt(np.outer(v1, v2))
    R = (r12 + r12.T) / 2
    rel = np.diag(R).copy()
    Rs = R / np.sqrt(np.outer(rel, rel))
    np.fill_diagonal(Rs, 1)
    c11 = np.einsum("i,ijk->jk", w, mo["q11"]) / n - np.outer(m1, m1)
    r11 = c11 / np.sqrt(np.outer(v1, v1))
    return R, Rs, rel, r11


def principal_axis(R, rel, k):
    """Loadings of k factors from R with the reliabilities as communalities, varimax-rotated, then divided by the root
    of each reliability so a loading is on the scale of what the readers hear."""
    M = R.copy()
    np.fill_diagonal(M, rel)
    w, v = np.linalg.eigh(M)
    idx = np.argsort(w)[::-1][:k]
    L = v[:, idx] * np.sqrt(np.clip(w[idx], 0, None))
    p, q = L.shape
    Rot = np.eye(q)
    for _ in range(500):
        Lr = L @ Rot
        u, s, vt = np.linalg.svd(L.T @ (Lr ** 3 - Lr @ np.diag((Lr ** 2).sum(0)) / p))
        Rot = u @ vt
    L = L @ Rot
    L = L * np.sign(L.sum(0))
    return L / np.sqrt(rel)[:, None]


def tree(Rs):
    """Average-linkage clustering on 1 - r*: each merge with the mean r* between the two groups it joins."""
    groups = [[i] for i in range(len(Rs))]
    merges = []
    while len(groups) > 1:
        best = None
        for a in range(len(groups)):
            for b in range(a + 1, len(groups)):
                r = np.mean([Rs[i, j] for i in groups[a] for j in groups[b]])
                if best is None or r > best[0]:
                    best = (r, a, b)
        r, a, b = best
        merges.append((r, [NAMES[i] for i in groups[a]], [NAMES[i] for i in groups[b]]))
        groups[a] = groups[a] + groups[b]
        del groups[b]
    return merges


def main():
    args = sys.argv[1:]
    arg = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
    archive, nboot, nperm = arg("--archive", common.ARCHIVE), arg("--boot", 400), arg("--perm", 200)
    checks, dropped = common.checks(archive)
    X1, X2, G = arrays(checks, "--centred" in args, "--flags" in args, "--kinds" in args)
    print(f"{len(checks)} checks, every call complete and read ({dropped['checks']} checks left out for a call that was not); "
          f"{len(X1)} sentences; scores {'as flags' if '--flags' in args else 'below 2 as 0'}{', each check centred' if '--centred' in args else ''}{', centred within each sort of sentence of each check' if '--kinds' in args else ''}.\n")
    mo = moments(X1, X2, G, len(checks))
    R, Rs, rel, r11 = matrices(mo)
    rng = np.random.default_rng(20261129)
    boots = []
    for _ in range(nboot):
        w = np.bincount(rng.integers(0, len(checks), len(checks)), minlength=len(checks)).astype(float)
        boots.append(matrices(mo, w)[1])
    boots = np.array(boots)
    lo, hi = np.percentile(boots, 2.5, axis=0), np.percentile(boots, 97.5, axis=0)

    print("## Reliability: each score's correlation with its own second run\n")
    print("| Score | r | 95% interval over checks |\n|---|---|---|")
    brel = []
    for _ in range(nboot // 4):
        w = np.bincount(rng.integers(0, len(checks), len(checks)), minlength=len(checks)).astype(float)
        brel.append(matrices(mo, w)[2])
    brel = np.array(brel)
    for i, c in enumerate(NAMES):
        print(f"| {c} | {rel[i]:.2f} | {np.percentile(brel[:, i], 2.5):.2f} to {np.percentile(brel[:, i], 97.5):.2f} |")

    print("\n## Corrected correlation r*, every pair at 0.25 or more, with its 95% interval over checks\n")
    print("| Pair | r* | interval | uncorrected, across replies |\n|---|---|---|---|")
    pairs = sorted(((Rs[i, j], i, j) for i in range(len(S)) for j in range(i + 1, len(S))), reverse=True)
    for r, i, j in pairs:
        if r >= 0.25:
            print(f"| {NAMES[i]} / {NAMES[j]} | {r:.2f} | {lo[i, j]:.2f} to {hi[i, j]:.2f} | {R[i, j]:.2f} |")
    print(f"\nLargest r* {pairs[0][0]:.2f} ({NAMES[pairs[0][1]]} / {NAMES[pairs[0][2]]}); pairs whose interval reaches 0.9: "
          f"{sum(1 for _, i, j in pairs if hi[i, j] >= 0.9)} of {len(pairs)}.\n")
    print("Full matrix (r*), in score order:\n\n```")
    print("      " + " ".join(f"{SHORT[c]:>5}" for c in NAMES))
    for i, c in enumerate(NAMES):
        print(f"{SHORT[c]:>5} " + " ".join(f"{Rs[i, j]:5.2f}" for j in range(len(S))))
    print("```\n" + ", ".join(f"{SHORT[c]} {c}" for c in NAMES) + "\n")

    print("## Eigenvalues against a parallel analysis\n")
    ev, evR = np.linalg.eigvalsh(Rs)[::-1], np.linalg.eigvalsh(R)[::-1]
    null, nullR = [], []
    for _ in range(nperm):
        perm1, perm2 = np.empty_like(X1), np.empty_like(X2)
        for j in range(len(S)):
            p = rng.permutation(len(X1))
            perm1[:, j], perm2[:, j] = X1[p, j], X2[p, j]
        a, b = perm1 - perm1.mean(0), perm2 - perm2.mean(0)
        r12 = (a.T @ b) / np.sqrt(np.outer((a * a).sum(0), (b * b).sum(0)))
        Rn = (r12 + r12.T) / 2
        reln = np.diag(Rn).copy()
        Rsn = Rn / np.sqrt(np.outer(reln, reln))
        np.fill_diagonal(Rsn, 1)
        null.append(np.linalg.eigvalsh(Rsn)[::-1])
        nullR.append(np.linalg.eigvalsh(Rn)[::-1])
    null, nullR = np.array(null), np.array(nullR)
    bev = np.array([np.linalg.eigvalsh(b)[::-1] for b in boots])
    print("The null shuffles sentences score by score, each score's two runs together, so it keeps every reliability and "
          "breaks every link between scores.\n")
    print("| Rank | Eigenvalue of R* | 95% interval over checks | Null 95th percentile | Eigenvalue of the cross-reply matrix | Null 95th percentile |")
    print("|---|---|---|---|---|---|")
    for k in range(len(S)):
        print(f"| {k + 1} | {ev[k]:.2f} | {np.percentile(bev[:, k], 2.5):.2f} to {np.percentile(bev[:, k], 97.5):.2f} | "
              f"{np.percentile(null[:, k], 95):.2f} | {evR[k]:.2f} | {np.percentile(nullR[:, k], 95):.2f} |")
    above = int(np.sum(ev > np.percentile(null, 95, axis=0)))
    aboveR = int(np.sum(evR > np.percentile(nullR, 95, axis=0)))
    pr = ev.sum() ** 2 / (ev ** 2).sum()
    print(f"\nAbove the null: {above} of R*, {aboveR} of the cross-reply matrix. Smallest eigenvalue of R* {ev[-1]:.2f} "
          f"(interval {np.percentile(bev[:, -1], 2.5):.2f} to {np.percentile(bev[:, -1], 97.5):.2f}): no score is a sum of the others. "
          f"Effective number of dimensions of R*, (sum of eigenvalues)^2 / sum of their squares: {pr:.1f}.\n")

    k = max(above, aboveR)
    print(f"## Principal-axis factoring, {k} factors, varimax, loadings on the corrected scale (0.30 or more shown)\n")
    L = principal_axis(R, rel, k)
    print("| Score | " + " | ".join(f"F{j + 1}" for j in range(k)) + " | Main factor |")
    print("|---|" + "---|" * (k + 1))
    for i, c in enumerate(NAMES):
        top = int(np.argmax(np.abs(L[i])))
        print(f"| {c} | " + " | ".join(f"{L[i, j]:.2f}" if abs(L[i, j]) >= 0.30 else "" for j in range(k)) +
              f" | {'F' + str(top + 1) if abs(L[i, top]) >= 0.30 else 'none'} |")

    print("\n## Average-linkage tree on r*\n")
    print("| Mean r* between the two groups | Joins | With |\n|---|---|---|")
    for r, a, b in tree(Rs):
        print(f"| {r:.2f} | {', '.join(a)} | {', '.join(b)} |")

    print("\n## What each score hears that the other 21 do not\n")
    inv = np.linalg.inv(Rs)
    smc = 1 - 1 / np.diag(inv)
    bsmc = []
    for b in boots[: nboot // 4]:
        try:
            bsmc.append(1 - 1 / np.diag(np.linalg.inv(b)))
        except np.linalg.LinAlgError:
            pass
    bsmc = np.array(bsmc)
    print("Share of a score's corrected variance not predicted by the other 21 corrected scores (1 - squared multiple correlation).\n")
    print("| Score | Unshared | 95% interval | Nearest score | its r* |\n|---|---|---|---|---|")
    for i, c in enumerate(NAMES):
        j = max((x for x in range(len(S)) if x != i), key=lambda x: Rs[i, x])
        print(f"| {c} | {1 - smc[i]:.2f} | {np.percentile(1 - bsmc[:, i], 2.5):.2f} to {np.percentile(1 - bsmc[:, i], 97.5):.2f} | {NAMES[j]} | {Rs[i, j]:.2f} |")

    print("\n## What one reply adds when it scores two columns at once\n")
    print("| Module | Pairs | Mean r, same reply | Mean r, across replies | Largest gain |\n|---|---|---|---|---|")
    for m in ("flow", "faults"):
        idx = [i for i, s in enumerate(S) if s[0] == m]
        ps = [(i, j) for i in idx for j in idx if i < j]
        gain = max(ps, key=lambda p: r11[p] - R[p])
        print(f"| {m} | {len(ps)} | {np.mean([r11[p] for p in ps]):.3f} | {np.mean([R[p] for p in ps]):.3f} | "
              f"{NAMES[gain[0]]} / {NAMES[gain[1]]}: {r11[gain]:.2f} against {R[gain]:.2f} |")

    if not any(a in args for a in ("--flags", "--centred", "--kinds")):
        print("\n## The same matrix from parts of the corpus\n")
        print("Many checks are versions of one CV, so a sentence recurs; one reader line holds a third of the checks.\n")
        print("| Part | Sentences | Correlation of its r* with the whole corpus's, over the 231 pairs | Largest difference | Eigenvalues of R* above 1 |")
        print("|---|---|---|---|---|")
        iu = np.triu_indices(len(S), 1)
        top = collections.Counter(c["reader"] for c in checks).most_common(1)[0][0]
        seen, first = set(), []
        for c in checks:
            keys, _ = common.table(c)
            for k in keys:
                h = c["digest"].get(k, (c["unit"], k))
                first.append(h not in seen)
                seen.add(h)
        first = np.array(first)
        parts = [("each sentence's first appearance only", X1[first], X2[first], G[first], len(checks))]
        for name, sub in (("the reader line most checks share", [c for c in checks if c["reader"] == top]),
                          ("every other reader line", [c for c in checks if c["reader"] != top]),
                          ("the earlier half of the checks", checks[:len(checks) // 2]), ("the later half", checks[len(checks) // 2:])):
            a, b, g = arrays(sub)
            parts.append((name, a, b, g, len(sub)))
        for name, a, b, g, n in parts:
            Rp = matrices(moments(a, b, g, n))[1]
            print(f"| {name} | {len(a)} | {np.corrcoef(Rp[iu], Rs[iu])[0, 1]:.3f} | {np.abs(Rp[iu] - Rs[iu]).max():.2f} | "
                  f"{int((np.linalg.eigvalsh(Rp) > 1).sum())} |")
        print("\n## The caller's flag index, for a check of the method\n")
        B1, B2 = X1 >= common.FLAG, X2 >= common.FLAG
        jac = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
        self_ = [jac(B1[:, i], B2[:, i]) for i in range(len(S))]
        idx = {c: i for i, c in enumerate(NAMES)}
        print("Jaccard overlap of two scores' flags across runs, averaged both ways, over the root of the product of each score's overlap with its own second run.\n")
        print("| Pair | Flag index | r* |\n|---|---|---|")
        for a, b in (("frame", "must-not-conclude"), ("unanchored-reference", "restate"), ("unanchored-reference", "missing-link"),
                     ("long-dependency", "restate"), ("missing-link", "restate"), ("height", "learning-path"), ("level", "must-not-conclude")):
            i, j = idx[a], idx[b]
            x = (jac(B1[:, i], B2[:, j]) + jac(B2[:, i], B1[:, j])) / 2
            print(f"| {a} / {b} | {x / np.sqrt(self_[i] * self_[j]):.2f} | {Rs[i, j]:.2f} |")
        print(f"\nOverlap with own second run: {min(self_):.2f} ({NAMES[int(np.argmin(self_))]}) to {max(self_):.2f} ({NAMES[int(np.argmax(self_))]}).")


if __name__ == "__main__":
    main()
