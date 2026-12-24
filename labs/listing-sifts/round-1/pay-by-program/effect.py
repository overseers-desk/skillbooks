"""effect.py snap NAME: each live scored row's stars, and the shortlist's order, as the worktree's shortlist.py computes them. effect.py diff A B: what changed."""
import json
import subprocess
import sys
from pathlib import Path

import yaml

W = Path("/var/local/aesop/sifts-pay-by-program-2026-12-23")
B = Path("/usr/local/src/aesop/.claude/worktrees/agent-a156574c9131503e5/pipelines/listing-sifts/bin")
R = W / "run/career/published-jobs.sifts"
sys.path.insert(0, str(B))
import registry as reg
import shortlist as sl


def snap(name):
    cfg = yaml.safe_load((R / "campaign.yaml").read_text())
    h, cells, _ = reg.read(R / "registry.tsv")
    stars, none = {}, []
    for c in cells:
        r = dict(zip(h, c))
        if r["alive"] == "no" or r["removed_by"] or not r["value"].strip():
            continue
        try:
            stars[r["id"]] = round(sl.standard.cache(r) if hasattr(sl.standard, "cache") else S(r), 4)
        except ValueError:
            none.append(r["id"])
    p = subprocess.run([sys.executable, str(B / "shortlist.py"), str(R), "--all"], capture_output=True, text=True)
    order = [l.split("\t")[0] for l in p.stdout.split("\n")[1:] if l]
    (W / f"{name}.json").write_text(json.dumps({"stars": stars, "none": none, "order": order, "pay": {}}))
    print(name, "live scored", len(stars), "no stars", len(none), "shortlist", len(order))


def diff(a, b):
    a, b = (json.loads((W / f"{x}.json").read_text()) for x in (a, b))
    s, t = a["stars"], b["stars"]
    both = s.keys() & t.keys()
    ch = [i for i in both if abs(s[i] - t[i]) > 1e-6]
    print("stars change", len(ch), "of", len(both), "| up", sum(t[i] > s[i] for i in ch), "down", sum(t[i] < s[i] for i in ch), "| lost stars", len(s.keys() - t.keys()), "gained", len(t.keys() - s.keys()))
    fl = lambda x: round(x, 2) >= 3
    up, down = [i for i in ch if fl(t[i]) and not fl(s[i])], [i for i in ch if fl(s[i]) and not fl(t[i])]
    print("cross 3 stars: up", len(up), up[:12], "| down", len(down), down[:12])
    o, n = a["order"], b["order"]
    print("shortlist", len(o), "->", len(n), "| came on", len(set(n) - set(o)), "| went off", len(set(o) - set(n)))
    po, pn = {i: k + 1 for k, i in enumerate(o)}, {i: k + 1 for k, i in enumerate(n)}
    mv = [abs(pn[i] - po[i]) for i in o[:100] if i in pn]
    print("first 100: still in the first 100", len(set(o[:100]) & set(n[:100])), "| same place", mv.count(0), "| median move", sorted(mv)[len(mv) // 2], "| largest", max(mv), "| gone", [i for i in o[:100] if i not in pn])
    print("the ten that move furthest of the first 100:", sorted(((po[i], pn[i], i, s[i], t[i]) for i in o[:100] if i in pn), key=lambda x: -abs(x[0] - x[1]))[:10])
    (W / "changed.ids").write_text("\n".join(sorted(ch)) + "\n")


if sys.argv[1] == "snap":
    S = sl.standard(yaml.safe_load((R / "campaign.yaml").read_text()))[0]
    snap(sys.argv[2])
else:
    diff(*sys.argv[2:])
