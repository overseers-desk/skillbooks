"""Readable: no AI has read the listing. Its page is opened, and then read."""
import re, subprocess, sys

import fetch, order
from enter import saved
from transitions import LIB

SEEN = r"^\S+ \S+ (?:opened by|closed:) "   # how fetch.py's log says that a page was opened, or found closed
WAIT = 300   # seconds between two looks for pages that have arrived, while pages are still being opened


def ready(run, pic):
    rows = [r for r in pic.rows if pic.state[r["id"]] == "readable"]
    have = saved(run.directory)
    n = sum(r["id"] in have for r in rows)
    others = fetch.under_way(run.directory, "open")
    return rows, f"{n} pages saved; {len(rows) - n} wait for theirs" + (f"; pages are being opened (pid {', '.join(str(r.pid) for r in others)})" if others else "")


def open_pages(run, ids):
    """Start fetch.py opening pages: those of the listings given, in their order, or of all that wait, in the campaign's. None where another run is opening pages."""
    if others := fetch.under_way(run.directory, "open"):
        return run.say(f"readable: pages are being opened by another run (pid {', '.join(str(r.pid) for r in others)}); none is started beside it")
    named = []
    if ids:
        file = run.directory / "data" / "transition-open.ids"
        file.write_text("\n".join(ids) + "\n")
        named = ["--ids", str(file)]
    if run.shut:
        named += ["--without", ",".join(sorted(run.shut))]
    run.whole()
    opener = subprocess.Popen([sys.executable, str(LIB / "fetch.py"), str(run.directory), "open", *named], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    run.say(f"readable: opening pages (pid {opener.pid}; its progress is in data/fetch.log)")
    return opener


def run(run):
    opener, asked, n = None, False, 0
    while not run.stopped("readable"):
        have, pic = saved(run.directory), run.picture()
        rows = ready(run, pic)[0]
        if run.limit:
            rows = order.ordered(pic.cfg, rows, lambda: pic)[0]
        rows = run.narrowed("readable", [r for r in rows if r["id"] in have] + [r for r in rows if r["id"] not in have])   # those with a page first
        to_open = [r["id"] for r in rows if r["id"] not in have]
        if not asked and set(to_open) - run.tried:   # what an opening before this one could not open waits for a later run, or for new rows
            opener, asked = open_pages(run, to_open if run.ids or run.limit else None), True
            run.tried |= set(to_open) if opener else set()
        opening = bool(opener) and opener.poll() is None   # asked before the pages are looked for, so that none saved last is missed
        have = saved(run.directory)
        if not run.open_only and run.judged("readable", "reader", [r for r in rows if r["id"] in have]):
            continue
        if not opening:
            break
        for _ in range(WAIT // 2):   # look again when it ends, or after WAIT at the latest
            if opener.poll() is not None or run.stopped("readable"):
                break
            run.stop.wait(2)
        n, _ = run.follow(opener, SEEN, "pages", n)
    if opener:
        if opener.poll() is None:
            run.end(opener)   # fetch.py ends the rows it has in hand, which can take minutes at a paced site, and writes its log line
        n, why = run.follow(opener, SEEN, "pages", n)
        told = run.logged(opener)
        run.shut |= {m[1] for *_, text in (told.lines if told else ()) if (m := re.match(r"(\S+) (?:refused|stopped): ", text))}
        run.say(f"readable: {n:,} pages opened or found closed; the opening ended: {why or 'its log does not say why'}")
        with run.keep() as did:
            did.append("what opening the pages found")
        if " refused: " in why or why.startswith("HOLD") or not n and "stopped for failures" in why:
            run.refused.append(why)
