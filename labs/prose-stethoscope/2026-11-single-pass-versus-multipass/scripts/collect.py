#!/usr/bin/env python3
"""Turn the reply files of readers the session launched into run files compare.py reads, under the mode "agent".
usage: collect.py <agents-dir> <materials-dir> <out-dir> [<transcripts-dir>]
agents-dir holds <material>/<separate|rounds|messages>/<module>.<run>.reply, as files.py lays them out.
The folders keep the names they had when the readers ran, `rounds` for the chain and `messages` for multi-turn,
because the readers' transcripts are matched to them by path and the prompt files quote those paths; FOLDER_ARRANGEMENT
maps each to the arrangement name the run files carry. With a
transcripts folder, each reader's tokens are read from its transcript, found by the prompt path it was
launched with; a chain's tokens are kept on its opening module. Cost is an estimate at $8.00 a million input
tokens read new, $0.64 read from cache and $20.00 written. The order in which a chain reader read and wrote
its files is printed, with any file opened before the reply before it was written."""
import glob, json, os, sys

agents, mat_dir, out = sys.argv[1:4]
FOLDER_ARRANGEMENT = {"rounds": "chain", "messages": "multi-turn"}
RATE = (8e-6, 0.64e-6, 20e-6)
use, order = {}, {}
if len(sys.argv) > 4:
    for f in glob.glob(f"{sys.argv[4]}/agent-*.jsonl"):
        first, msgs, seq = None, {}, []
        for line in open(f, errors="replace"):
            try:
                o = json.loads(line)
            except ValueError:
                continue
            m = o.get("message") or {}
            if o.get("type") == "user" and first is None:
                c = m.get("content")
                first = (c if isinstance(c, str) else " ".join(b.get("text", "") for b in c if isinstance(b, dict))).strip()
            if o.get("type") == "assistant":
                if m.get("id"):
                    msgs[m["id"]] = m.get("usage") or {}
                seq += [(c["name"], (c.get("input") or {}).get("file_path", "")) for c in m.get("content", []) if isinstance(c, dict) and c.get("type") == "tool_use"]
        if first and first.endswith(".prompt") and os.path.abspath(agents) in first:
            u = {k: sum(int(x.get(k) or 0) for x in msgs.values()) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}
            use[first], order[first] = u, seq
os.makedirs(out, exist_ok=True)
n = 0
for reply in sorted(glob.glob(f"{agents}/*/*/*.reply")):
    mid, arr = reply.split(os.sep)[-3:-1]
    arr = FOLDER_ARRANGEMENT.get(arr, arr)
    module, run = os.path.basename(reply)[:-6].rsplit(".", 1)
    text = open(reply).read()
    head = os.path.abspath(reply[:-6] + ".prompt")
    u = use.get(head)
    cost = (u["input_tokens"] + u["cache_creation_input_tokens"]) * RATE[0] + u["cache_read_input_tokens"] * RATE[1] + u["output_tokens"] * RATE[2] if u else None
    json.dump({"material": mid, "arrangement": arr, "call": module, "modules": [module], "mode": "agent", "run": int(run), "model": "claude-opus-5-5",
               "complete": "END" in text, "result": text, "usage": u, "cost": cost, "rows": {}, "misfit_rows": 0},
              open(f"{out}/{mid}__{arr}__{module}__agent__r{run}.json", "w"), indent=1, ensure_ascii=False)
    n += 1
print(n, "replies;", len(use), "transcripts matched")
for head, seq in sorted(order.items()):
    if os.sep + "rounds" + os.sep not in head:
        continue
    written, early = set(), []
    for name, path in seq:
        if name == "Write":
            written.add(path.rsplit(".", 1)[0])
        elif name == "Read" and path.endswith(".turn"):
            files = sorted(glob.glob(os.path.dirname(path) + "/*." + path.rsplit(".", 2)[1] + ".*"))
    reads = [p for nm, p in seq if nm == "Read"]
    writes = [p for nm, p in seq if nm == "Write"]
    pos = {p: i for i, (nm, p) in enumerate(seq) if nm == "Read"}
    wpos = {}
    for i, (nm, p) in enumerate(seq):
        if nm == "Write":
            wpos.setdefault(p.rsplit(".", 1)[0], i)
    for a, b in zip(reads, reads[1:]):
        if wpos.get(a.rsplit(".", 1)[0], 1e9) > pos[b]:
            early.append(os.path.basename(b))
    print(os.sep.join(head.split(os.sep)[-3:]), "| files read", len(reads), "| replies written", len(set(writes)), "| opened early:", early or "none")
