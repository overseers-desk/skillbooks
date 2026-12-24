#!/usr/bin/env python3
"""Do the work that waits in a SIFTS campaign's states, or show how much waits.

Usage: transition.py <campaign-directory>                 what is in each state, and how much of it is ready
       transition.py <campaign-directory> <name>...       work those until nothing is ready
       transition.py <campaign-directory> search          make the sources' searches and enter the new finds
       transition.py <campaign-directory> --auto          the same for every state the campaign lets run unattended
  --every SECONDS   with --auto: when nothing is ready, look again after this long, until stopped
  --limit N         at most N listings of each name, for a trial
  --ids J1,J2       these listings only; or a file of ids, a line each, whose order is the order pages are opened in
  --source NAME     with search: that source alone
  --dry-run         say what would be done; write nothing and call no agent
A name is the state whose work is done: readable (the page is opened and read), scorable (the publisher is researched, the listing
scored and its fit judged) or shortlisted (the submission is written, by the command the campaign gives as `submissions.command`).
For submittable it lists what may be sent, since a session with a browser sends.
search is no state, since a find has no row yet, and runs only when it is named. It makes the searches the sources list, as
fetch.py search does, matches what this run's searches returned against the registry, has the condition checker settle the
conditions reading settles on the new finds' result lines, enters the finds, settles the conditions their values decide and
checks the registry. A searches file it did not write is not matched by it. The pairs matching could not settle are listed, for
a person to decide.
How many agents work a state at once, and for search how many condition checkers, is `at_once` in campaign.yaml and nowhere else.
It is read again on every pass, and 0, or no entry, stops that state, or search, for every run: nothing new starts, and what is running finishes. One run works a state at a time; a second one says so
and leaves it. A usage limit with a stated reset is waited out.
Unattended, with no session:  systemd-run --user --unit=sifts -p TimeoutStopSec=660 -E PATH -E CLAUDE_CODE_OAUTH_TOKEN <this file> <campaign> --auto --every 3600
                              (PATH as a session has it, so that the command that opens pages in a browser is found)
Stop it with:                 systemctl --user stop sifts      (or Ctrl-C; a listing cut off stays in its state)
"""
import argparse, signal, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
import transitions


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("campaign")
    ap.add_argument("names", nargs="*", choices=[[], *transitions.NAMES], metavar="name")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--every", type=int)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--ids")
    ap.add_argument("--source")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.auto and a.names or a.every and not a.auto or a.source and "search" not in a.names:
        ap.error("--auto takes no name, --every goes with --auto, and --source with search")
    ids = (Path(a.ids).read_text().split() if Path(a.ids).is_file() else a.ids.split(",")) if a.ids else None
    run = transitions.Run(a.campaign, a.limit, ids, a.dry_run, a.source)
    if not a.names and not a.auto:
        return print(transitions.report(run))
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: run.stop.set())
    transitions.go(run, a.names, a.every)


if __name__ == "__main__":
    main()
