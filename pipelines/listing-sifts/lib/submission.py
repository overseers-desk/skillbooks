#!/usr/bin/env python3
"""Record what happened to the submission of one listing of a SIFTS campaign, in its registry row, through registry.py.

Usage: submission.py <campaign-directory> <id> sent <time> "<note>" [<address filed at>]
       submission.py <campaign-directory> <id> held <time> "<note>" --for account|figure|applicant|browser|other
       submission.py <campaign-directory> <id> tried|closed <time> "<note>"
       submission.py <campaign-directory> <id> ruled <time> "<note>" <condition id>
       submission.py <campaign-directory> <id> released
       submission.py <campaign-directory> <id> status <stage>
       submission.py <campaign-directory> limit <id> <number> <days> "<its words>"
  sent      the publisher confirmed it; the note is its reference or its words. An address given, for a submission filed on the
            publisher's own page after the row's copy closed, becomes the row's `url`. A `status` still empty becomes the first stage of
            the kind's list. The record of the sending goes at the head of the submitter's account (specs/working-folder.md, "The record
            of a sending"). What cannot be found for it is said and left empty, and the sending is recorded all the same.
  held      it waits on someone; the note says on whom and for what, and --for what kind of thing it is, which opens the note. It is not
            sent until it is released.
  tried     it did not go through and waits on nobody; the note says what went wrong. It is to be sent again: once a time has passed,
            where the note opens with it (`after <ISO date or date-time>: `), and else after every other listing.
  closed    the listing takes no more submissions; the note is the page's words.
  ruled     the form or the listing shows that a condition removes the listing: `tried`, and removed_by becomes the condition's id.
            For a row that repeats a listing another row holds, the id is `same_listing` and the note names that row first. That row
            gains the source and any value it lacks, and where it gained a value, conditions.py settles the conditions values decide.
  released  the four cells are emptied: a hold is over, a listing recorded as closed is open, or one drawn for the submitter was not sent.
  status    what the publisher or the applicant did after the sending, by the kind's list of stages. The row stays `sent`, with its time.
  limit     a limit on submissions that the form of listing <id> states, for its party: how many it accepts in how many days.
<time> is an ISO date-time with its offset, or `now`; for a submission made earlier it is the time it was made. `submission`,
`submission_at`, `submission_session` (this session's id, or `user`) and `notes_submission` are written anew each time, except that a
row whose submission was sent takes no other word.
One UPDATE restates every cell it reads, so it takes effect only on the row as it was read. Where it changes no row, the program
says so and exits 1: someone else changed the row meanwhile.
Where the campaign's configuration names a `repository`, each call commits the row, or the limit, and pushes it, then reads it on the
remote and says whether it is there, since another session's commit may have carried it. After `sent` and `held` it names the rows
that repeat the listing or look like it.
"""
import hashlib, re, subprocess, sys
from datetime import datetime
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batches, enter
from conditions import REPEAT, conditions
from registry import git, id_parts, lit, sql, submission, update, write_rows
from sending import WAITS_FOR, account, alike, drawn, stages, to_send
from states import config, written
from transitions import Run

WORD = {"sent": "sent", "held": "held", "tried": "tried", "closed": "closed", "ruled": "tried"}
CELLS = ("submission", "submission_at", "submission_session", "notes_submission")
READ = (*CELLS, "status", "removed_by", "url", "route", "on_behalf_of")
TRIES = 3   # how often a sending is written again where the row changed between being read and written


def cells(args):
    """(campaign, id, outcome, the cells to write, the outcome's name in a commit) of the command line."""
    kind = ""
    if "--for" in args[:-1]:
        n = args.index("--for")
        kind, args = args[n + 1], args[:n] + args[n + 2:]
    if len(args) == 3 and args[2] == "released" and not kind:
        return *args, dict.fromkeys(CELLS, ""), "released"
    if len(args) == 4 and args[2] == "status" and args[3].strip() and not kind:
        return *args[:3], {"status": args[3]}, f"now {args[3]}"
    if len(args) not in (5, 6) or args[2] not in WORD:
        sys.exit(__doc__)
    campaign, id, outcome, at, note, *extra = args
    if (outcome == "ruled") != bool(extra) and outcome != "sent" or (outcome == "held") != bool(kind) or kind and kind not in WAITS_FOR:
        sys.exit(__doc__)
    try:
        if at != "now" and datetime.fromisoformat(at).utcoffset() is None:
            sys.exit(f"time {at} has no offset; nothing written")
    except ValueError:
        sys.exit(f"{at} is neither `now` nor an ISO date-time; nothing written")
    if not note.strip():
        sys.exit("the note is empty; nothing written")
    sets = submission(WORD[outcome], f"{kind}: {note}" if kind else note, None if at == "now" else at)
    if extra:
        sets["removed_by" if outcome == "ruled" else "url"] = extra[0]
    return campaign, id, outcome, sets, f"held for {kind}" if kind else f"ruled out by {extra[0]}" if outcome == "ruled" else outcome


def attempt(what, do, *args):
    """What `do` gives; None, after saying why, where it fails: a sending has happened, and is recorded whatever cannot be found or done after it."""
    try:
        return do(*args)
    except Exception as e:
        print(f"{what}: {type(e).__name__}: {e}")


def text_commit(text):
    """The last commit that changed the written submission, in the repository that holds it, followed by +dirty where the file has
    changes not committed; None where there is none. Prints why where it gives None or +dirty."""
    p = git(Path(text).parent, "log", "-1", "--format=%H", "--", text)
    if p.returncode or not p.stdout.strip():
        print(f"{text}: no commit of it is found ({' '.join(p.stderr.split()) or 'never committed'}); the record's commit is empty")
        return None
    if git(Path(text).parent, "status", "--porcelain", "--", text).stdout.strip():
        print(f"{text} has changes not committed; the record's commit is its last one, marked +dirty")
        return p.stdout.strip() + "+dirty"
    return p.stdout.strip()


def put_record(campaign, cfg, id, row):
    """Write the record of a sending at the head of the submitter's account, from the row as it was just written."""
    text = attempt("the written submission", lambda: (written(campaign, cfg) or {}).get(id))
    sent = attempt("the file sent", to_send, text) if text else None
    if not sent:
        print(f"{id}: " + (f"no one file stands beside {text} to be the one sent" if text else "`submissions.written` finds no file for it, so the record's commit is empty") + "; the record's file is empty")
    head = attempt("sending.records", account, campaign, cfg, id, text) or account(campaign, {}, id, text)
    record = {"id": id, "outcome": "sent", "at": row["submission_at"], "session": row["submission_session"], "route": row["address"],
              "file": sent and str(sent), "sha256": sent and hashlib.sha256(sent.read_bytes()).hexdigest(),
              "commit": attempt("the text's commit", text_commit, text) if text else None, "confirmation": row["notes_submission"]}
    rest = head.read_text() if head.exists() else ""
    if rest.startswith("---\n") and "\n---\n" in rest[3:]:   # a sending recorded again replaces its record
        rest = rest[rest.index("\n---\n", 3) + 5:].lstrip("\n")
    head.parent.mkdir(parents=True, exist_ok=True)
    head.write_text("---\n" + yaml.safe_dump(record, sort_keys=False, allow_unicode=True, width=10**6) + "---\n\n" + rest)
    print(f"{id}: the record of the sending is at the head of {head}" + ("" if rest else ", which holds nothing else: no account of the form was there"))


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


def write(campaign, cfg, id, outcome, sets):
    """Write the row, and what a `same_listing` note's row gains; the row as it then is. Exits where nothing could be written."""
    stage = next(iter(attempt("the stages of `status`", stages, cfg) or []), "") if outcome == "sent" else ""
    for n in range(TRIES if outcome == "sent" else 1):
        found = sql(campaign, f"SELECT {', '.join(READ)} FROM registry WHERE id = {lit(id)};")
        if len(found) != 1 or not found[0]:  # no row prints one empty line; a row prints its tabs
            sys.exit(f"{id}: not exactly one row in the registry; nothing written")
        was = dict(zip(READ, found[0].split("\t")))
        if was["submission"] == "sent" and outcome not in ("sent", "status"):
            sys.exit(f"{id}: its submission was sent on {was['submission_at']}; nothing written")
        if was["submission"] != "sent" and outcome == "status":
            sys.exit(f"{id}: its submission was not sent, and `status` is what follows a sending; nothing written")
        now = {**sets, **({"status": stage} if stage and not was["status"] else {})}
        first, more = stands(campaign, id, sets["notes_submission"]) if sets.get("removed_by") == REPEAT else (None, {})
        said = write_rows(campaign, [update({"id": id, **was}, now, also=READ), *([update(first, more)] if more else [])])
        if said[0][1]:
            break
    else:
        sys.exit(f"{id}: the row changed meanwhile or is gone; nothing written" + (". The sending is NOT recorded: call this again" if outcome == "sent" else ""))
    if more:
        print(f"{first['id']} gained {', '.join(f'{k} {v}' for k, v in more.items())}" if said[1][1] else f"{first['id']} changed meanwhile and gained nothing")
    if set(more) - {"source"}:
        print("conditions.py:", subprocess.run([sys.executable, str(HERE / "conditions.py"), campaign], capture_output=True, text=True).stdout.strip())
    if outcome == "sent" and not (stage or was["status"]):
        print(f"{id}: neither the configuration nor the kind's spec lists the stages of `status`, which is left empty")
    return {**was, **now, "address": now.get("url") or was["route"]}, now


def carry(campaign, cfg, name, words, what, there):
    """Commit the campaign's file of that name and push it, where the configuration names a `repository`, and say whether the remote
    now holds what was written, whichever commit carried it: `there` tells it from the lines of the remote's copy."""
    if not (repo := cfg.get("repository")):
        return
    run = Run(campaign)
    mine = run.commit(repo, [name], words)
    if run.git("rev-parse", "@{upstream}").returncode:
        return print(f"{what} is on no remote: the campaign's branch follows none")
    run.push()
    run.git("fetch", "-q")
    copy = git(run.directory, "show", f"@{{upstream}}:./{name}", text=False)
    if copy.returncode:
        print(f"{what}: the remote's copy cannot be read ({' '.join(copy.stderr.decode().split())})")
    elif there(copy.stdout.decode().split("\n")):
        print(f"{what} is on the remote" + ("" if mine else ", carried by another commit than this call's"))
    else:
        print(f"{what} is NOT on the remote; the same call made again commits and pushes once more")


def likenesses(campaign, id):
    """Name the live rows that repeat a listing whose submission was just sent or held, or that look like it, since each would be sent as well."""
    _, cfg, _, rows = enter.load(campaign)
    by, me = {r["id"]: r for r in rows if enter.live(r)}, next(r for r in rows if r["id"] == id)
    ident = enter.Identity(cfg, by.values(), campaign)
    same = {i: post for i, post in ident.same(me).items() if by[i]["submission"] != "sent"}
    for i, post in same.items():
        print(f"{i} repeats it ({post}): remove it with  submission.py {campaign} {i} ruled now \"repeats {id}\" {REPEAT}")
    for i in alike(ident, by, me):
        if i not in same and by[i]["submission"] != "sent":
            print(f"{i} looks like it, by party, title and place ({by[i]['title']}; {by[i]['location']}): where it is the same listing, remove it as a repeat, `ruled` with {REPEAT}")


def limit(campaign, id, number, days, words):
    if not (number.isdigit() and days.isdigit() and int(days) and words.strip()):
        sys.exit(__doc__)
    c = batches.Campaign(campaign)
    if id not in c.by:
        sys.exit(f"{id}: no row of the registry; nothing written")
    row = c.by[id]
    if not (held := batches.add_limit(c, row, number, days, f"{words} (listing {id}, {row['route'] or row['url']}; read {batches.today})")):
        sys.exit("nothing written")
    print(f"{held[0]} holds: {held[1]}")
    carry(campaign, c.cfg, held[0], f"{row['on_behalf_of']} takes {number} submissions in {days} days", "the limit", lambda lines: held[1] in lines)


def main():
    if len(sys.argv) == 7 and sys.argv[2] == "limit":
        return limit(sys.argv[1], *sys.argv[3:])
    campaign, id, outcome, sets, words = cells(sys.argv[1:])
    cfg = attempt("campaign.yaml", config, campaign) or {}
    if outcome == "ruled" and sets["removed_by"] not in (*conditions(cfg), REPEAT):
        sys.exit(f"{sets['removed_by']} is the id of no condition; nothing written")
    if outcome == "status" and (known := stages(cfg)) and sets["status"] not in known:
        sys.exit(f"{sets['status']} is none of the stages of `status` ({', '.join(known)}); nothing written")
    row, now = write(campaign, cfg, id, outcome, sets)
    print(id, outcome, "recorded in the registry")
    if outcome == "sent":
        attempt("the record of the sending", put_record, campaign, cfg, id, row)
    if outcome != "status":
        # `released` leaves the row no time, and an earlier submission's time is before the input file's: the file would go on marking the listing as drawn
        for p in attempt("the draw's mark", lambda: drawn(campaign, {id: row}).get(id)) or []:
            p.rename(f"{p}.settled")

    def there(lines):
        head = lines[0].split("\t")
        held = next((dict(zip(head, x.split("\t"))) for x in lines if x.startswith(f"{id}\t")), {})
        return all(held.get(k) == v for k, v in now.items())
    attempt("the commit", carry, campaign, cfg, "registry.tsv", f"{id} ({row['on_behalf_of']}) {words}", f"{id}'s row", there)
    if outcome in ("sent", "held"):
        attempt("the rows like it", likenesses, campaign, id)


if __name__ == "__main__":
    main()
