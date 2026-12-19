#!/usr/bin/env python3
"""Record one submission attempt in a SIFTS campaign's registry, through registry.py.

Usage: attempt.py <campaign-directory> <id> <outcome> <time> "<note>" [<url filed at>] [--status <stage>]
       attempt.py <campaign-directory> <id> ruled <time> "<note>" <condition id>
The outcome is submitted, retry, failed, closed or already-applied, or ruled. <time> is an ISO date-time with its offset, or `now`;
for already-applied it is the earlier application's time. The row's `attempted_at` becomes the time and `attempt` becomes
"submitted", "retry" or "failed", a colon and the note (closed and ruled are failed ones). An earlier attempt moves into `notes_target`
as "Earlier attempt <time>: <attempt>." Then:
  submitted, already-applied  status becomes the --status value, where one is given; a url given, for a submission filed on the publisher's own page after the
                              row's copy closed, becomes the row's `url`.
  closed                      alive becomes no, and status becomes the --status value where it was not empty and one is given
                              (a row never submitted keeps none).
  ruled                       removed_by becomes the condition's id.
The stage names are the caller's, from the kind's list of stages; without --status, status is not touched.
One UPDATE restates every cell it reads, so it takes effect only on the row as it was read. Where it changes no row, the program
says so and exits 1: someone else changed the row meanwhile.
"""
import subprocess, sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORD = {"submitted": "submitted", "already-applied": "submitted", "retry": "retry", "failed": "failed", "closed": "failed", "ruled": "failed"}
READ = ("attempted_at", "attempt", "status", "notes_target", "alive", "removed_by", "url")


def registry(campaign, sql):
    p = subprocess.run([sys.executable, str(HERE / "registry.py"), campaign], input=sql.encode(), capture_output=True)
    if p.returncode:
        sys.exit(f"registry.py: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout.decode().split("\n")[:-1]


def lit(s):
    """An SQL string literal; a carriage return is written as char(13), which a text read of stdin would turn into a newline."""
    return " || char(13) || ".join("'" + part.replace("'", "''") + "'" for part in s.split("\r"))


def main():
    args, stage = sys.argv[1:], ""
    if "--status" in args:
        n = args.index("--status")
        if n + 1 == len(args):
            sys.exit(__doc__)
        stage, args = args[n + 1], args[:n] + args[n + 2:]
    if not 5 <= len(args) <= 6 or args[2] not in WORD:
        sys.exit(__doc__)
    campaign, id, outcome, at, note = args[:5]
    extra = args[5] if len(args) > 5 else ""
    if outcome == "ruled" and not extra:
        sys.exit("a ruled listing needs the condition's id, as campaign.yaml gives it")
    if at == "now":
        at = datetime.now().astimezone().isoformat(timespec="seconds")
    if datetime.fromisoformat(at).utcoffset() is None:
        sys.exit(f"time {at} has no offset")
    found = registry(campaign, f"SELECT {', '.join(READ)} FROM registry WHERE id = {lit(id)};")
    if len(found) != 1 or not found[0]:  # no row prints one empty line; a row prints its tabs
        sys.exit(f"{id}: not exactly one row in the registry")
    was = dict(zip(READ, found[0].split("\t")))
    sets = {"attempted_at": at, "attempt": f"{WORD[outcome]}: {note}".replace("\t", " ").replace("\r\n", "\n").replace("\n", "\r")}
    if was["attempt"]:
        earlier = f"Earlier attempt {was['attempted_at']}: {was['attempt']}."
        sets["notes_target"] = (was["notes_target"] + " " if was["notes_target"] else "") + earlier
    if WORD[outcome] == "submitted":
        if stage:
            sets["status"] = stage
        if extra:
            sets["url"] = extra
    if outcome == "closed":
        sets["alive"] = "no"
        if was["status"] and stage:
            sets["status"] = stage
    if outcome == "ruled":
        sets["removed_by"] = extra
    sql = (f"UPDATE registry SET {', '.join(f'{k} = {lit(v)}' for k, v in sets.items())} WHERE id = {lit(id)}"
           + "".join(f" AND {k} = {lit(v)}" for k, v in was.items()) + ";")
    said = registry(campaign, sql)
    if said != ["1 rows changed"]:
        sys.exit(f"{id}: the row changed meanwhile or is gone ({said[0] if said else 'no answer'}); nothing written")
    print(id, outcome, "recorded")


if __name__ == "__main__":
    main()
