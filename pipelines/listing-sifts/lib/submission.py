#!/usr/bin/env python3
"""Record what happened to the submission of one listing of a SIFTS campaign, in its registry row, through registry.py.

Usage: submission.py <campaign-directory> <id> sent <time> "<note>" [<url filed at>] [--status <stage>] --file <file sent> --account <file>
       submission.py <campaign-directory> <id> held|tried|closed <time> "<note>"
       submission.py <campaign-directory> <id> ruled <time> "<note>" <condition id>
       submission.py <campaign-directory> <id> released
  sent      the publisher confirmed it; the note is its reference or its words. A url given, for a submission filed on the publisher's
            own page after the row's copy closed, becomes the row's `url`, and --status, the first stage of the kind's list, its `status`.
            Once the row is written, the record of the sending goes at the head of the submitter's account, the file --account
            names: its fields, and how its `commit` is found, are in specs/working-folder.md, "The record of a sending". A commit
            that cannot be found leaves `commit` empty and is no reason to refuse, since the sending has happened.
  held      it waits on someone; the note says on whom and for what. It is not sent until it is released.
  tried     it did not go through and waits on nobody; the note says what went wrong. It is to be sent again.
  closed    the listing takes no more submissions; the note is the page's words.
  ruled     the form or the listing shows that a condition removes the listing: `tried`, and removed_by becomes the condition's id.
            For a row that repeats a listing another row holds, the id is `same_listing` and the note names that row first. That row
            gains the source and any value it lacks, and where it gained a value, conditions.py settles the conditions values decide.
  released  the four cells are emptied: a hold is over, or a listing recorded as closed is open.
<time> is an ISO date-time with its offset, or `now`; for a submission made earlier it is the time it was made. `submission`,
`submission_at`, `submission_session` (this session's id, or `user`) and `notes_submission` are written anew each time, except that a
row whose submission was sent takes no other word.
One UPDATE restates every cell it reads, so it takes effect only on the row as it was read. Where it changes no row, the program
says so and exits 1: someone else changed the row meanwhile.
"""
import hashlib, re, subprocess, sys
from datetime import datetime
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import enter
from conditions import REPEAT
from registry import git, id_parts, lit, sql, submission, update, write_rows
from states import config, written

WORD = {"sent": "sent", "held": "held", "tried": "tried", "closed": "closed", "ruled": "tried"}
READ = ("submission", "submission_at", "submission_session", "notes_submission", "status", "removed_by", "url", "route")


def option(args, name):
    """(the value of --name or "", args without it)."""
    if name not in args:
        return "", args
    n = args.index(name)
    if n + 1 == len(args):
        sys.exit(__doc__)
    return args[n + 1], args[:n] + args[n + 2:]


def cells(args):
    """(campaign, id, outcome, the cells to write, the --file and --account given) of the command line."""
    stage, args = option(args, "--status")
    sent, args = option(args, "--file")
    account, args = option(args, "--account")
    if len(args) == 3 and args[2] == "released" and not (stage or sent or account):
        return *args, dict.fromkeys(READ[:4], ""), "", ""
    if len(args) not in (5, 6) or args[2] not in WORD:
        sys.exit(__doc__)
    campaign, id, outcome, at, note, *extra = args
    if (outcome == "ruled") != bool(extra) and outcome != "sent" or (outcome == "sent") != bool(sent) or bool(sent) != bool(account) or stage and outcome != "sent":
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
    return campaign, id, outcome, sets, sent, account


def text_commit(campaign, id):
    """The last commit that changed the file `submissions.written` finds for the listing, in the repository that holds it, followed
    by +dirty where the file has changes not committed; None where there is none. Prints why where it gives None or +dirty. A sending
    is recorded whatever this finds, since it has happened."""
    found = (written(campaign, config(campaign)) or {}).get(id)
    if not found:
        print(f"{id}: `submissions.written` finds no file for it; the record's commit is empty")
        return None
    p = git(Path(found).parent, "log", "-1", "--format=%H", "--", found)
    if p.returncode or not p.stdout.strip():
        print(f"{found}: no commit of it is found ({' '.join(p.stderr.split()) or 'never committed'}); the record's commit is empty")
        return None
    if git(Path(found).parent, "status", "--porcelain", "--", found).stdout.strip():
        print(f"{found} has changes not committed; the record's commit is its last one, marked +dirty")
        return p.stdout.strip() + "+dirty"
    return p.stdout.strip()


def stands(campaign, id, note):
    """(the row a repeat's note names, what that row gains from the repeat); exits where the note names no row that can stand."""
    _, cfg, _, rows = enter.load(campaign)
    by = {r["id"]: r for r in rows}
    named = [i for i in re.findall(rf"\b{re.escape(id_parts(cfg['id_format'])[0])}\d+\b", note) if i in by and i != id]
    if not named or id not in by:
        sys.exit(f"{id}: the note names no other row of the registry, and `{REPEAT}` needs the one that stands; nothing written")
    first = by[named[0]]
    if not enter.live(first):
        sys.exit(f"{id}: {first['id']} is {first['submission'] if first['submission'] == 'closed' else 'removed by ' + first['removed_by']}, and cannot stand for another; nothing written")
    return first, enter.gains(first, by[id], enter.republishers(cfg))


def main():
    campaign, id, outcome, sets, sent, account = cells(sys.argv[1:])
    if outcome == "sent":   # both found before anything is written
        if not Path(sent).is_file():
            sys.exit(f"{sent}: no such file; nothing written")
        sha256, commit = hashlib.sha256(Path(sent).read_bytes()).hexdigest(), text_commit(campaign, id)
    found = sql(campaign, f"SELECT {', '.join(READ)} FROM registry WHERE id = {lit(id)};")
    if len(found) != 1 or not found[0]:  # no row prints one empty line; a row prints its tabs
        sys.exit(f"{id}: not exactly one row in the registry")
    was = dict(zip(READ, found[0].split("\t")))
    if was["submission"] == "sent" and outcome != "sent":
        sys.exit(f"{id}: its submission was sent on {was['submission_at']}; nothing written")
    first, more = stands(campaign, id, sets["notes_submission"]) if sets.get("removed_by") == REPEAT else (None, {})
    said = write_rows(campaign, [update({"id": id, **was}, sets, also=READ), *([update(first, more)] if more else [])])
    if not said[0][1]:
        sys.exit(f"{id}: the row changed meanwhile or is gone; nothing written")
    if more:
        print(f"{first['id']} gained {', '.join(f'{k} {v}' for k, v in more.items())}" if said[1][1] else f"{first['id']} changed meanwhile and gained nothing")
    if set(more) - {"source"}:
        print("conditions.py:", subprocess.run([sys.executable, str(HERE / "conditions.py"), campaign], capture_output=True, text=True).stdout.strip())
    if outcome == "sent":
        record = {"id": id, "outcome": outcome, "at": sets["submission_at"], "session": sets["submission_session"],
                  "route": sets.get("url") or was["route"], "file": str(Path(sent).absolute()), "sha256": sha256, "commit": commit,
                  "confirmation": sets["notes_submission"]}
        head = Path(account)
        head.parent.mkdir(parents=True, exist_ok=True)
        rest = head.read_text() if head.exists() else ""
        if rest.startswith("---\n") and "\n---\n" in rest[3:]:   # a sending recorded again replaces its record
            rest = rest[rest.index("\n---\n", 3) + 5:].lstrip("\n")
        head.write_text("---\n" + yaml.safe_dump(record, sort_keys=False, allow_unicode=True, width=10**6) + "---\n\n" + rest)
    print(id, outcome, "recorded")


if __name__ == "__main__":
    main()
