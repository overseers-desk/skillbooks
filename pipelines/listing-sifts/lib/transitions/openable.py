"""Openable: no AI has read the listing, and its page is not saved. fetch.py opens its page."""
import re, subprocess, sys

import fetch, order
from transitions import LIB

SEEN = r"^\S+ \S+ (?:opened by|closed:) "   # how fetch.py's log says that a page was opened, or found closed
WAIT = 300   # seconds between two counts of the pages opened, while they are being opened


def ready(run, pic):
    others = fetch.under_way(run.directory, "open")
    return [r for r in pic.rows if pic.state[r["id"]] == "openable"], f"pages are being opened (pid {', '.join(str(r.pid) for r in others)})" if others else ""


def run(run):
    """fetch.py opens the pages: of the listings --ids or --limit leaves, in that order, or of all that wait, in the campaign's `open_order`
    (lib/order.py). None is started where another run is opening pages, or where this run has tried every listing that waits."""
    pic = run.picture()
    rows = ready(run, pic)[0]
    ids = [r["id"] for r in run.narrowed("openable", order.ordered(pic.cfg, rows, lambda: pic)[0] if run.limit else rows)]
    if not set(ids) - run.tried:   # what an opening before this one could not open waits for a later run, or for new rows
        return
    if others := fetch.under_way(run.directory, "open"):
        return run.say(f"openable: pages are being opened by another run (pid {', '.join(str(r.pid) for r in others)}); none is started beside it")
    named = []
    if run.ids or run.limit:
        file = run.directory / "data" / "transition-open.ids"
        file.write_text("\n".join(ids) + "\n")
        named = ["--ids", str(file)]
    if run.shut:
        named += ["--without", ",".join(sorted(run.shut))]
    run.whole()
    opener = subprocess.Popen([sys.executable, str(LIB / "fetch.py"), str(run.directory), "open", *named], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    run.tried |= set(ids)
    run.say(f"openable: opening pages (pid {opener.pid}; its progress is in data/fetch.log)")
    n = 0
    while opener.poll() is None and not run.stopped("openable"):
        for _ in range(WAIT // 2):   # count again when it ends, or after WAIT at the latest
            if opener.poll() is not None or run.stopped("openable"):
                break
            run.stop.wait(2)
        n, _ = run.follow(opener, SEEN, "pages", n)
    if opener.poll() is None:
        run.end(opener)   # fetch.py ends the rows it has in hand, which can take minutes at a paced site, and writes its log line
    n, why = run.follow(opener, SEEN, "pages", n)
    told = run.logged(opener)
    run.shut |= {m[1] for *_, text in (told.lines if told else ()) if (m := re.match(r"(\S+) (?:refused|stopped): ", text))}
    run.say(f"openable: {n:,} pages opened or found closed; the opening ended: {why or 'its log does not say why'}")
    with run.keep() as did:
        did.append("what opening the pages found")
    if " refused: " in why or why.startswith("HOLD") or not n and "stopped for failures" in why:
        run.refused.append(why)
