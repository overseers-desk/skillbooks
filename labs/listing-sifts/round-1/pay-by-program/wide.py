import json, sys
from collections import Counter
from pathlib import Path
W = Path("/var/local/aesop/sifts-pay-by-program-2026-12-23"); R = W / "run/career/published-jobs.sifts"
sys.path.insert(0, "/usr/local/src/aesop/.claude/worktrees/agent-a156574c9131503e5/pipelines/listing-sifts/bin")
import yaml, conditions as K, registry as reg
cfg = yaml.safe_load((R / "campaign.yaml").read_text())
h, cells, _ = reg.read(R / "registry.tsv"); rows = {c[0]: dict(zip(h, c)) for c in cells}
a, b = (json.loads((W / f"{x}.json").read_text()) for x in ("before", "after"))
s, t = a["stars"], b["stars"]
top = lambda i, of: K.amount(rows[i]["comp_estimate"], cfg, rows[i], of=of)[0]
wide = [i for i in s if (top(i, max) or 0) >= 3 * (top(i, min) or 1e12)]
up = [i for i in wide if t[i] > s[i]]
print("wide ranges", len(wide), "| stars rise", len(up), Counter(rows[i]["on_behalf_of"] for i in up).most_common(5), "| of those at 3 stars or more", sum(round(t[i], 2) >= 3 for i in up), "| crossing 3", sum(round(t[i], 2) >= 3 > round(s[i], 2) for i in up), "| on the shortlist", sum(i in set(b["order"]) for i in up))
print("came on", [(i, rows[i]["on_behalf_of"], rows[i]["title"], rows[i]["comp_estimate"]) for i in set(b["order"]) - set(a["order"])])
for i in sorted(set(a["order"]) - set(b["order"])): print("went off", i, rows[i]["on_behalf_of"], "|", rows[i]["title"], "|", repr(rows[i]["comp_estimate"]), s[i], t[i])
ch = [i for i in s if abs(s[i] - t[i]) > 1e-6]
un = lambda i: "empty" if not rows[i]["comp_estimate"].strip() else "unreadable" if top(i, max) is None else "wide" if i in set(wide) else "other"
print("why stars change:", Counter(un(i) for i in ch))
