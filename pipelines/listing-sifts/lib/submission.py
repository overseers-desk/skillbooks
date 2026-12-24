#!/usr/bin/env python3
"""Record what happened to the submission of one listing of a SIFTS campaign, in its registry row, through registry.py.

Usage: submission.py <campaign-directory> <id> sent <time> "<note>" [<url filed at>] [--status <stage>]
       submission.py <campaign-directory> <id> held|tried|closed <time> "<note>"
       submission.py <campaign-directory> <id> ruled <time> "<note>" <condition id>
       submission.py <campaign-directory> <id> released
  sent      the publisher confirmed it; the note is its reference or its words. A url given, for a submission filed on the publisher's
            own page after the row's copy closed, becomes the row's `url`, and --status, the first stage of the kind's list, its `status`.
  held      it waits on someone; the note says on whom and for what. It is not sent until it is released.
  tried     it did not go through and waits on nobody; the note says what went wrong. It is to be sent again.
  closed    the listing takes no more submissions; the note is the page's words.
  ruled     the form or the listing shows that a condition removes the listing: `tried`, and removed_by becomes the condition's id.
  released  the four cells are emptied: a hold is over, or a listing recorded as closed is open.
<time> is an ISO date-time with its offset, or `now`; for a submission made earlier it is the time it was made. `submission`,
`submission_at`, `submission_session` (this session's id, or `user`) and `notes_submission` are written anew each time, except that a
row whose submission was sent takes no other word.
One UPDATE restates every cell it reads, so it takes effect only on the row as it was read. Where it changes no row, the program
says so and exits 1: someone else changed the row meanwhile.
"""
import subprocess, sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from registry import submission

WORD = {"sent": "sent", "held": "held", "tried": "tried", "closed": "closed", "ruled": "tried"}
READ = ("submission", "submission_at", "submission_session", "notes_submission", "status", "removed_by", "url")


def registry(campaign, sql):
    p = subprocess.run([sys.executable, str(HERE / "registry.py"), campaign], input=sql.encode(), capture_output=True)
    if p.returncode:
        sys.exit(f"registry.py: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout.decode().split("\n")[:-1]


def lit(s):
    """An SQL string literal; a carriage return is written as char(13), which a text read of stdin would turn into a newline."""
    return " || char(13) || ".join("'" + part.replace("'", "''") + "'" for part in s.split("\r"))


def cells(args):
    """(campaign, id, outcome, the cells to write) of the command line."""
    stage = ""
    if "--status" in args:
        n = args.index("--status")
        if n + 1 == len(args):
            sys.exit(__doc__)
        stage, args = args[n + 1], args[:n] + args[n + 2:]
    if len(args) == 3 and args[2] == "released" and not stage:
        return *args, dict.fromkeys(READ[:4], "")
    if len(args) not in (5, 6) or args[2] not in WORD:
        sys.exit(__doc__)
    campaign, id, outcome, at, note, *extra = args
    if (outcome == "ruled") != bool(extra) and outcome != "sent" or stage and outcome != "sent":
        sys.exit(__doc__)
    if at != "now" and datetime.fromisoformat(at).utcoffset() is None:
        sys.exit(f"time {at} has no offset")
    if not note.strip():
        sys.exit("the note is empty")
    sets = submission(WORD[outcome], note, None if at == "now" else at)
    if extra:
        sets["removed_by" if outcome == "ruled" else "url"] = extra[0]
    if stage:
        sets["status"] = stage
    return campaign, id, outcome, sets


def main():
    campaign, id, outcome, sets = cells(sys.argv[1:])
    found = registry(campaign, f"SELECT {', '.join(READ)} FROM registry WHERE id = {lit(id)};")
    if len(found) != 1 or not found[0]:  # no row prints one empty line; a row prints its tabs
        sys.exit(f"{id}: not exactly one row in the registry")
    was = dict(zip(READ, found[0].split("\t")))
    if was["submission"] == "sent" and outcome != "sent":
        sys.exit(f"{id}: its submission was sent on {was['submission_at']}; nothing written")
    sql = (f"UPDATE registry SET {', '.join(f'{k} = {lit(v)}' for k, v in sets.items())} WHERE id = {lit(id)}"
           + "".join(f" AND {k} = {lit(v)}" for k, v in was.items()) + ";")
    said = registry(campaign, sql)
    if said != ["1 rows changed"]:
        sys.exit(f"{id}: the row changed meanwhile or is gone ({said[0] if said else 'no answer'}); nothing written")
    print(id, outcome, "recorded")


if __name__ == "__main__":
    main()
