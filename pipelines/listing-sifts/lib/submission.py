#!/usr/bin/env python3
"""Record what happened to the submission of one listing of a SIFTS campaign, in its registry row, through registry.py.

Usage: submission.py <campaign-directory> <id> sent <time> "<note>" [<url filed at>] [--status <stage>] --file <file sent> --account <file>
       submission.py <campaign-directory> <id> held|tried|closed <time> "<note>"
       submission.py <campaign-directory> <id> ruled <time> "<note>" <condition id>
       submission.py <campaign-directory> <id> released
  sent      the publisher confirmed it; the note is its reference or its words. A url given, for a submission filed on the publisher's
            own page after the row's copy closed, becomes the row's `url`, and --status, the first stage of the kind's list, its `status`.
            Once the row is written, the record of the sending goes at the head of the submitter's account, the file --account
            names (specs/working-folder.md): with the sha256 of the file --file names, and the last commit of the file
            `submissions.written` finds for the listing, in the repository that holds it. A commit that cannot be found leaves
            the record's empty and is no reason to refuse, since the sending has happened.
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
import hashlib, subprocess, sys
from datetime import datetime
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from registry import git, submission
from states import config, written

WORD = {"sent": "sent", "held": "held", "tried": "tried", "closed": "closed", "ruled": "tried"}
READ = ("submission", "submission_at", "submission_session", "notes_submission", "status", "removed_by", "url", "route")


def registry(campaign, sql):
    p = subprocess.run([sys.executable, str(HERE / "registry.py"), campaign], input=sql.encode(), capture_output=True)
    if p.returncode:
        sys.exit(f"registry.py: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout.decode().split("\n")[:-1]


def lit(s):
    """An SQL string literal; a carriage return is written as char(13), which a text read of stdin would turn into a newline."""
    return " || char(13) || ".join("'" + part.replace("'", "''") + "'" for part in s.split("\r"))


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
    by +dirty where the file has changes not committed; None where there is none. Says why where it is either. A sending is recorded
    whatever this finds, since it has happened."""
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


def main():
    campaign, id, outcome, sets, sent, account = cells(sys.argv[1:])
    if outcome == "sent":   # both found before anything is written
        if not Path(sent).is_file():
            sys.exit(f"{sent}: no such file; nothing written")
        sha256, commit = hashlib.sha256(Path(sent).read_bytes()).hexdigest(), text_commit(campaign, id)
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
    if outcome == "sent":
        record = {"id": id, "outcome": outcome, "at": sets["submission_at"], "session": sets["submission_session"],
                  "route": sets.get("url") or was["route"], "file": str(Path(sent).absolute()), "sha256": sha256, "commit": commit,
                  "confirmation": sets["notes_submission"]}
        head = Path(account)
        head.parent.mkdir(parents=True, exist_ok=True)
        head.write_text("---\n" + yaml.safe_dump(record, sort_keys=False, allow_unicode=True, width=10**6) + "---\n\n"
                        + (head.read_text() if head.exists() else ""))
    print(id, outcome, "recorded")


if __name__ == "__main__":
    main()
