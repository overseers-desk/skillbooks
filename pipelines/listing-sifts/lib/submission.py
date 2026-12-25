#!/usr/bin/env python3
"""Record what happened to the submission of one listing of a SIFTS campaign, in its registry row, through registry.py.

Usage: submission.py <campaign-directory> <id> sent <time> "<note>" [<address filed at>]
       submission.py <campaign-directory> <id> held <time> "<note>" --for account|figure|applicant|browser|other
       submission.py <campaign-directory> <id> tried|closed <time> "<note>"
       submission.py <campaign-directory> <id> ruled <time> "<note>" <condition id>
       submission.py <campaign-directory> <id> released
       submission.py <campaign-directory> <id> status <stage>
       submission.py <campaign-directory> limit <id> <number> <days> "<its words>"|--remove
  sent      the publisher confirmed it; the note is its reference or its words. An address given, for a submission filed on the
            publisher's own page after the row's copy closed, becomes the row's `url`. A `status` still empty becomes the first stage of
            the kind's list. The record of the sending goes at the head of the submitter's account (specs/working-folder.md, "The record
            of a sending"). What cannot be found for it is said and left empty, and the sending is recorded all the same. For a listing
            recorded as sent already, it writes the record its account lacks, and is refused where the account has one.
  held      it waits on someone; the note says on whom and for what, and --for what kind of thing it is, which opens the note. It is not
            sent until it is released. A form that was sent and gave no confirmation is held for `other`, since it may have gone.
  tried     it was not sent, and waits on nobody; the note says what went wrong. It is to be sent again: once a time has passed,
            where the note opens with it (`after <ISO date or date-time>: `), and else after every other listing.
  closed    the listing takes no more submissions; the note is the page's words.
  ruled     the form or the listing shows that a condition removes the listing: `tried`, and removed_by becomes the condition's id.
            For a row that repeats a listing another row holds, the id is `same_listing` and the note names that row first, which is the
            one that stands by the methodology. That row gains the source and any value it lacks, and where it gained a value,
            conditions.py settles the conditions values decide.
  released  the four cells are emptied: a hold is over, a listing recorded as closed is open, or one drawn for the submitter was not sent.
  status    what the publisher or the applicant did after the sending, by the kind's list of stages. The row stays `sent`, with its time.
  limit     a limit on submissions that the form of listing <id> states, for its party: how many it accepts in how many days over all its
            listings. With --remove in place of its words, that limit is taken out again: a wrong one is taken out, and the right one added.
Of a listing that another session drew for a submitter, with no outcome recorded, `held`, `tried` and `closed` are recorded and say so, and
`ruled` is refused, until `sent` or `released` tells whether it went. A `released` that ends a hold on such a listing leaves that open.
<time> is `now`, or an ISO date-time with its offset, or a date alone, which is taken as its noon; for a submission made earlier it is the
time it was made. `submission`,
`submission_at`, `submission_session` (this session's id, or `user`) and `notes_submission` are written anew each time, except that a
row whose submission was sent takes no other word.
One UPDATE restates every cell it reads, so it takes effect only on the row as it was read. Where it changes no row, the program
says so and exits 1: someone else changed the row meanwhile.
Where the campaign's configuration names a `repository`, each call commits the row, or the limit, and pushes it, then reads it on the
remote and says whether it is there, since another session's commit may have carried it. After `sent` and `held` it names the rows
that repeat the listing or look like it.
"""
import hashlib, re, subprocess, sys
from datetime import date, datetime, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batches, enter
from conditions import REPEAT, conditions
from registry import git, id_parts, kept, lit, session, sql, submission, update, write_rows
from sending import WAITS_FOR, account, alike, mark, stages, to_send, when
from shortlist import sent_at
from states import config, drawn, written
from transitions import OPEN, Run

WORD = {"sent": "sent", "held": "held", "tried": "tried", "closed": "closed", "ruled": "tried"}
CELLS = ("submission", "submission_at", "submission_session", "notes_submission")
READ = (*CELLS, "status", "removed_by", "url", "route", "on_behalf_of")
TRIES = 3   # how often a sending is written again where the row changed between being read and written


def time_of(at):
    """A time of the command line as the registry holds it, None for `now`. A day alone is taken as its noon, in the zone this runs in, or
    as now where that is still to come."""
    if at == "now":
        return None
    try:
        date.fromisoformat(at)
        return min(datetime.fromisoformat(at).replace(hour=12).astimezone(), datetime.now().astimezone()).isoformat(timespec="seconds")
    except ValueError:   # no day alone
        pass
    try:
        if datetime.fromisoformat(at).utcoffset() is None:
            sys.exit(f"time {at} has no offset; nothing written")
    except ValueError:
        sys.exit(f"{at} is neither `now` nor an ISO date or date-time; nothing written")
    return at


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
    at = time_of(at)
    if not note.strip():
        sys.exit("the note is empty; nothing written")
    sets = submission(WORD[outcome], f"{kind}: {note}" if kind else note, at)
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


def what_was_sent(id, at, text, m):
    """(the file sent, its sha256, the text it is made from) of a sending made at the time `at`: what the mark `m` says the submitter was
    handed, else the file the written submission `text` gives. What is not known of them is None, and it says why: there is no such file,
    or it was made after the sending."""
    if m and m["file"] and at and at >= m["at"].replace(microsecond=0):
        return m["file"], m["sha256"], text
    sent = Path(m["file"]) if m and m["file"] else attempt("the file sent", to_send, text) if text else None
    if not sent or not sent.exists():
        print(f"{id}: " + (f"no one file stands beside {text} to be the one sent" if text else "`submissions.written` finds no file for it, so the record's commit is empty") + "; the record's file is empty")
        return None, None, text
    if not at or at < datetime.fromtimestamp(sent.stat().st_mtime, timezone.utc):
        print(f"{id}: {sent} was made after this submission, so it is not what was sent; the record's file, sha256 and commit are empty")
        return None, None, None
    return str(sent), hashlib.sha256(sent.read_bytes()).hexdigest(), text


def place(campaign, cfg, id, m):
    """(the submitter's account of a listing's submission, the written submission): those the mark `m` names, else those the configuration gives."""
    if m and m["account"]:
        return Path(m["account"]), m["text"]
    text = attempt("the written submission", lambda: (written(campaign, cfg) or {}).get(id))
    return attempt("sending.records", account, campaign, cfg, id, text) or account(campaign, {}, id, text), text


def record_in(head, id):
    """The record of the listing's sending that an account opens with; None where it opens with none."""
    m = re.match(r"---\n(.*?)\n---\n", head.read_text(), re.S) if head.exists() else None
    try:
        held = yaml.safe_load(m[1]) if m else None
    except yaml.YAMLError:
        return None
    return held if isinstance(held, dict) and held.get("id") == id and held.get("outcome") == "sent" and "sha256" in held else None


def put_record(campaign, cfg, id, row, m=None):
    """Write the record of a sending at the head of the submitter's account, from the row as it was just written, and leave what the account holds under it."""
    head, text = place(campaign, cfg, id, m)
    file, sha256, text = what_was_sent(id, sent_at(row["submission_at"]), text, m)
    record = {"id": id, "outcome": "sent", "at": row["submission_at"], "session": row["submission_session"], "route": row["address"], "file": file,
              "sha256": sha256, "commit": attempt("the text's commit", text_commit, text) if text else None, "confirmation": row["notes_submission"]}
    head.parent.mkdir(parents=True, exist_ok=True)
    rest = head.read_text() if head.exists() else ""
    batches.rewrite(head, "---\n" + yaml.safe_dump(record, sort_keys=False, allow_unicode=True, width=10**6) + "---\n\n" + rest)
    print(f"{id}: the record of the sending is at the head of {head}" + ("" if rest else ", which holds nothing else: no account of the form was there"))


def stands(campaign, id, note):
    """(the row a repeat's note names, what that row gains from the repeat); exits where the note names no row that stands for the listing."""
    c = batches.Campaign(campaign)
    named = [i for i in re.findall(rf"\b{re.escape(id_parts(c.cfg['id_format'])[0])}\d+\b", note) if i in c.by and i != id]
    if not named or id not in c.by:
        sys.exit(f"{id}: the note names no other row of the registry, and `{REPEAT}` needs the one that stands; nothing written")
    first, me = c.by[named[0]], c.by[id]
    if not enter.live(first):
        sys.exit(f"{id}: {first['id']} is {first['submission'] if first['submission'] == 'closed' else 'removed by ' + first['removed_by']}, and cannot stand for another; nothing written")
    if enter.live(me):
        one, why = enter.standing([me, first], c.written, set(c.drawn) - {id})   # its own draw is this session's, which rules on it
        if one is me:
            sys.exit(f"{id} is the one that stands ({why}): it is {first['id']} that is ruled a repeat, the note naming {id}; nothing written")
    return first, enter.gains(first, me, c.copies)


def first_stage(cfg):
    return next(iter(attempt("the stages of `status`", stages, cfg) or []), "")


def look(campaign, id):
    """The row's cells that a write reads; exits where there is not exactly one such row."""
    found = sql(campaign, f"SELECT {', '.join(READ)} FROM registry WHERE id = {lit(id)};")
    if len(found) != 1 or not found[0]:  # no row prints one empty line; a row prints its tabs
        sys.exit(f"{id}: not exactly one row in the registry; nothing written")
    return dict(zip(READ, found[0].split("\t")))


def write(campaign, cfg, id, outcome, sets):
    """Write the row, and what a `same_listing` note's row gains; the row as it then is. Exits where nothing could be written."""
    stage = first_stage(cfg) if outcome == "sent" else ""
    for n in range(TRIES if outcome == "sent" else 1):
        was = look(campaign, id)
        if was["submission"] == "sent" and outcome != "status":
            sys.exit(f"{id}: its submission was sent on {was['submission_at']}; nothing written")
        if was["submission"] != "sent" and outcome == "status":
            sys.exit(f"{id}: its submission was not sent, and `status` is what follows a sending; nothing written")
        now = {**sets, **({"status": stage} if stage and not was["status"] else {})}
        first, more = stands(campaign, id, sets["notes_submission"]) if sets.get("removed_by") == REPEAT else (None, {})
        said = write_rows(campaign, [update({"id": id, **was}, now, also=READ, stands=first), *([update(first, more, adds=("source",))] if more else [])])
        if said[0][1]:
            break
    else:
        sys.exit(f"{id}: the row changed meanwhile or is gone; nothing written" + (". The sending is NOT recorded: call this again" if outcome == "sent" else ""))
    if more:
        print(f"{first['id']} gained {', '.join(f'{k} {v}' for k, v in more.items())}" if said[1][1] else f"{first['id']} changed meanwhile and gained nothing")
    if set(more) - {"source"}:
        print("conditions.py:", subprocess.run([sys.executable, str(HERE / "conditions.py"), campaign], capture_output=True, text=True, env=kept()).stdout.strip())
    if outcome == "sent" and not (stage or was["status"]):
        print(f"{id}: neither the configuration nor the kind's spec lists the stages of `status`, which is left empty")
    return {**was, **now, "address": now.get("url") or was["route"]}, now


def sent_already(campaign, cfg, id, was, m):
    """A second `sent`. Where the account opens with the record of the sending it is refused, naming the record; where it does not, the
    record is written there from the row. The row stays as it is, but for a `status` it lacks, and is carried to the remote again."""
    head, _ = place(campaign, cfg, id, m)
    held, stage = record_in(head, id), first_stage(cfg)
    if stage and not was["status"] and write_rows(campaign, [update({"id": id, **was}, {"status": stage}, also=READ)])[0][1]:
        was = {**was, "status": stage}
    if not held:
        print(f"{id} is recorded in the registry as sent already, on {was['submission_at']}: its row stays as it is, and the record it lacks is written")
        attempt("the record of the sending", put_record, campaign, cfg, id, {**was, "address": was["route"]}, m)
    attempt("the commit", carry_row, campaign, cfg, id, was, "sent", {k: was[k] for k in (*CELLS, "status")})
    if held:
        sys.exit(f"{id} is recorded in the registry as sent already: at {held.get('at')}, with the confirmation {held.get('confirmation')!r}, by the record in {head}. "
                 "Nothing is written. Where it is another listing that was sent just now, give that one's id")


def clear_marks(id, outcome, was, marks):
    """Clear the marks of a listing drawn for a submitter that the outcome settles, and say of the others that it may have been sent.
    Any outcome recorded by the session that drew it settles its mark. Another session settles it by a `released` that finds nothing
    recorded since the draw: one that finds a hold or another outcome ends that, and leaves the mark. A `sent` clears none, since the row
    then says it (states.drawn)."""
    for p, m in marks if outcome not in ("sent", "status") else ():
        since = was["submission"] and (was["submission"] == "held" or (sent_at(was["submission_at"]) or m["at"]) >= m["at"])
        if (not since) if outcome == "released" else m["session"] == session():
            p.rename(f"{p}.settled")
        else:
            print(f"{id} was drawn {when(m)}, with no outcome recorded, and may have been sent: it is not drawn again until `sent` records that it went, or `released`"
                  + (", called again," if outcome == "released" else "") + " that it did not")


def carry(campaign, cfg, name, words, what, there):
    """Commit the campaign's file of that name and push it, where the configuration names a `repository`, and say whether the remote
    now holds what was written, whichever commit carried it: `there` tells it from the lines of the remote's copy."""
    if not cfg.get("repository"):
        return
    run = Run(campaign)
    mine = run.commit([name], words)
    remote = run.git("rev-parse", "--abbrev-ref", "@{upstream}").stdout.strip()
    if not remote:
        return print(f"{what} is NOT on the remote: {OPEN}" if run.opened() else f"{what} is on no remote: the campaign's branch follows none")
    run.push()
    run.git("fetch", "-q")
    copy = git(run.directory, "show", f"{remote}:./{name}", text=False)
    if copy.returncode:
        print(f"{what}: the remote's copy cannot be read ({' '.join(copy.stderr.decode().split())})")
    elif there(copy.stdout.decode().split("\n")):
        print(f"{what} is on the remote" + ("" if mine else ", carried by another commit than this call's"))
    else:
        print(f"{what} is NOT on the remote; the same call made again commits and pushes once more")


def carry_row(campaign, cfg, id, row, words, now):
    def there(lines):
        head = lines[0].split("\t")
        held = next((dict(zip(head, x.split("\t"))) for x in lines if x.startswith(f"{id}\t")), {})
        return all(held.get(k) == v for k, v in now.items())
    carry(campaign, cfg, "registry.tsv", f"{id} ({row['on_behalf_of']}) {words}", f"{id}'s row", there)


def likenesses(campaign, id):
    """Name the live rows that repeat a listing whose submission was just sent or held, or that look like it, since each would be sent as well."""
    c = batches.Campaign(campaign)
    by, me = {r["id"]: r for r in c.rows if enter.live(r)}, c.by[id]
    same = {i: post for i, post in c.live.same(me).items() if by[i]["submission"] != "sent"}
    settled = lambda i: f", once the draw of {i} is settled" if i in c.drawn else ""
    for i, post in same.items():
        first = enter.standing([me, by[i]], c.written, c.drawn)[0]["id"]
        gone = i if first == id else id
        print(f"{i} repeats it ({post}): remove {gone}{settled(gone)} with  submission.py {campaign} {gone} ruled now \"repeats {first}\" {REPEAT}")
    for i, how in alike(c.live, by, me).items():
        if i not in same and by[i]["submission"] != "sent":
            print(f"{i} looks like it, {how} ({by[i]['title']}; {by[i]['location']}): where it is the same listing, remove it as a repeat{settled(i)}, `ruled` with {REPEAT}")


def limit(campaign, id, number, days, words):
    if not (number.isdigit() and days.isdigit() and int(days) and words.strip()):
        sys.exit(__doc__)
    c = batches.Campaign(campaign)
    if id not in c.by:
        sys.exit(f"{id}: no row of the registry; nothing written")
    row, period = c.by[id], f"{number} submissions in {days} days"
    if words == "--remove":
        name, gone, left = batches.drop_limit(c, row, number, days)
        if not gone:
            sys.exit(f"{row['on_behalf_of']} has no limit of {period}; nothing written" + "".join(f"\nit has: {x}" for x in left))
        print("\n".join([f"taken out of {name}: {x}" for x in gone] + [f"{name} still holds: {x}" for x in left]))
        return carry(campaign, c.cfg, name, f"{row['on_behalf_of']} has no limit of {period}", "the removal", lambda lines: not set(gone) & set(lines))
    if not (held := batches.add_limit(c, row, number, days, f"{words} (listing {id}, {row['route'] or row['url']}; read {batches.today})")):
        sys.exit("nothing written")
    print(f"{held[0]} holds: {held[1]}")
    carry(campaign, c.cfg, held[0], f"{row['on_behalf_of']} takes {period}", "the limit", lambda lines: held[1] in lines)


def main():
    sys.stdout.reconfigure(line_buffering=True)   # a call cut off by its caller has then said what it did
    if len(sys.argv) == 7 and sys.argv[2] == "limit":
        return limit(sys.argv[1], *sys.argv[3:])
    campaign, id, outcome, sets, words = cells(sys.argv[1:])
    cfg = attempt("campaign.yaml", config, campaign) or {}
    if outcome == "ruled" and sets["removed_by"] not in (*conditions(cfg), REPEAT):
        sys.exit(f"{sets['removed_by']} is the id of no condition; nothing written")
    if outcome == "status" and (known := stages(cfg)) and sets["status"] not in known:
        sys.exit(f"{sets['status']} is none of the stages of `status` ({', '.join(known)}); nothing written")
    was = look(campaign, id)
    marks = attempt("the marks of its draw", lambda: [(p, mark(p)) for p in drawn(campaign, {id: {**was, "submission": ""}}).get(id, [])]) or []   # the row's submission blanked, so that the marks a `sent` left are found too
    last = max((m for _, m in marks), key=lambda m: m["at"], default=None)
    if outcome == "sent" and was["submission"] == "sent":
        return sent_already(campaign, cfg, id, was, last)
    for _, m in marks if outcome == "ruled" else ():
        if m["session"] != session():
            sys.exit(f"{id} was drawn {when(m)}, with no outcome recorded, and may have been sent; nothing written. Record it `sent` where it went, or `released` where it did not, and then rule on it")
    row, now = write(campaign, cfg, id, outcome, sets)
    print(id, outcome, "recorded in the registry")
    if outcome == "sent":
        attempt("the record of the sending", put_record, campaign, cfg, id, row, last)
    attempt("the marks of its draw", clear_marks, id, outcome, was, marks)
    attempt("the commit", carry_row, campaign, cfg, id, row, words, now)
    if outcome in ("sent", "held"):
        attempt("the rows like it", likenesses, campaign, id)


if __name__ == "__main__":
    main()
