#!/usr/bin/env python3
"""Print where a SIFTS campaign stands: how many listings are in each state, and the fetch runs still alive.

Usage: status.py <campaign-directory> [STATE ...]
With states named (Found, Read, Researched, Judged, Closed, Removed), prints the ids of the rows in them, one a line, and nothing else.
Reads the registry, the listing files and data/fetch.log, and writes nothing. Prints "state<TAB>count<TAB>what takes it next" for each state of
the methodology's table (a found listing counted apart where its page is saved), then a line for each fetch.py run with no END line:
alive where its pid is a running fetch.py on this host, "on another host" where that cannot be seen from here. A batch prepared and not
written back is not shown: its listings count in the state they are still in.
"""
import re, socket, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from batches import Campaign, read_listing

NEXT = {"Found, page not saved": "fetch.py open", "Found, page saved": "batches.py prepare condition-checker --opened, or reader",
        "Read": "batches.py prepare researcher", "Researched": "batches.py prepare scorer", "Judged": "shortlist.py", "Closed": "", "Removed": ""}


def state(c, r):
    if r["removed_by"]:
        return "Removed"
    if r["alive"] == "no":
        return "Closed"
    if r["chance_base"].strip():
        return "Judged"
    text = read_listing(c, r["id"])
    if text is None:
        return "Found, page saved" if c.has_page(r["id"]) else "Found, page not saved"
    return "Researched" if "## Source background" in text else "Read"


def runs(log):
    """The fetch runs whose START has no END after it: {pid: (start time, START's text, the time of its last line)}."""
    live = {}
    for line in log.read_text().split("\n") if log.exists() else []:
        when, pid, kind, text = (line.split("\t", 3) + [""] * 4)[:4]
        if kind == "START":
            live[pid] = (when, text, when)
        elif kind == "END":
            live.pop(pid, None)
        elif pid in live:
            live[pid] = (*live[pid][:2], when)
    return live


def standing(pid, text):
    host = re.match(r"host=(\S+)", text)
    if host and host[1] != socket.gethostname():
        return "on another host"
    try:
        cmd = Path(f"/proc/{pid}/cmdline").read_bytes() if Path("/proc/self").exists() else None
    except OSError:
        return "ended without an END line"
    return "not known here" if cmd is None else "alive" if b"fetch.py" in cmd else "ended without an END line"


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("-") or set(sys.argv[2:]) - {s.split(",")[0] for s in NEXT}:
        sys.exit(__doc__)
    c = Campaign(sys.argv[1])
    if sys.argv[2:]:
        print("\n".join(r["id"] for r in c.rows if state(c, r).split(",")[0] in sys.argv[2:]))
        return
    n = Counter(state(c, r) for r in c.rows)
    for s, then in NEXT.items():
        print(s, n[s], then, sep="\t")
    for pid, (start, text, last) in runs(c.d / "data" / "fetch.log").items():
        print("fetch run", pid, standing(pid, text), f"started {start}, last line {last}", text, sep="\t")


if __name__ == "__main__":
    main()
