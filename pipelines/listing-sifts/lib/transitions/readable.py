"""Readable: no AI has read the listing. Its page is opened, and then read."""
import subprocess, sys

import fetch
from transitions import LIB

WAIT = 300   # seconds between two looks for pages that have arrived, while pages are still being opened
STOP = 600   # seconds a stopped run of fetch.py is given to end by itself


def saved(run):
    pages = run.directory / "data" / "pages"
    return {p.stem for p in pages.iterdir()} if pages.exists() else set()


def ready(run, pic):
    rows = [r for r in pic.rows if pic.state[r["id"]] == "readable"]
    have = saved(run)
    n = sum(r["id"] in have for r in rows)
    return rows, f"{n} pages saved; {len(rows) - n} wait for theirs"


def run(run):
    opener = None
    while not run.stopped("readable"):
        have = saved(run)
        rows = ready(run, run.picture())[0]
        rows = run.narrowed("readable", [r for r in rows if r["id"] in have] + [r for r in rows if r["id"] not in have])   # those with a page first
        to_open = [r for r in rows if r["id"] not in have]
        if to_open and opener is None:
            if others := fetch.alive(run.directory):
                run.say(f"readable: pages are being opened by another run (pid {', '.join(map(str, others))}); none is started beside it")
                opener = False
            else:
                if not run.ids:   # the most recently posted first (methodology/sifts.md, "The order of a sweep"), unless --ids gave an order
                    to_open.sort(key=lambda r: (r["date_posted"] or r["date_found"], r["date_found"]), reverse=True)
                ids = run.directory / "data" / "transition-open.ids"
                ids.write_text("\n".join(r["id"] for r in to_open) + "\n")
                opener = subprocess.Popen([sys.executable, str(LIB / "fetch.py"), str(run.directory), "open", "--ids", str(ids)],
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                run.say(f"readable: opening {len(to_open)} pages (pid {opener.pid}; its progress is in data/fetch.log)")
        opening = bool(opener) and opener.poll() is None   # asked before the pages are looked for, so that none saved last is missed
        have = saved(run)
        if run.judged("readable", "reader", [r for r in rows if r["id"] in have]):
            continue
        if not opening:
            break
        for _ in range(WAIT // 5):   # look again when it ends, or after WAIT at the latest
            if opener.poll() is not None or run.stop.wait(5):
                break
    if opener and opener.poll() is None:
        opener.terminate()   # fetch.py ends the rows it has in hand, which can take minutes at a paced site, and writes its log line
        try:
            opener.wait(STOP)
        except subprocess.TimeoutExpired:
            opener.kill()
