"""Sending a listing's submission: the file that is sent, where the account of the sending goes, which listing is drawn next, and the
input of the submitter that sends it."""
import fcntl, hashlib, os, re, subprocess, sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import batches, enter, registry, states
from conditions import conditions
from shortlist import party, sent_at, standing

ACCOUNT = "submissions/{id}/account.md"   # where the submitter's account goes when `sending.records` names no place
SEVERAL = ("asked", "in_order")           # what `sending.several_ready` may say; the first where it says nothing
WAITS_FOR = ("account", "figure", "applicant", "browser", "other")   # the kinds of thing a held listing waits for, one of which opens its note
EARLIER = ("id", "title", "url", "route", "submission", "submission_at", "notes_submission", "status", "source")   # what the submitter is told of the same party's other rows
SHOWN = 120                               # characters of a cell shown to whoever draws a listing

# Why a listing is passed over, each as it reads after the number of listings.
HELD, OUT, REPEATS, BY_HAND = "held", "drawn earlier with no outcome recorded", "that repeat a listing another row holds", "whose party the applicant sends to by hand"
FULL, LATER, ALIKE = "whose party's limit takes no more now", "that wait for the time their note gives", "that look like one sent, held, drawn already or ready before them"
NO_FILE, CHOICE = "with no file to attach", "whose party has several ready, for the applicant to choose among"


def shared(cfg):
    """Why two listings would have the same account by `sending.records`; None where each has its own."""
    form, written = str((cfg.get("sending") or {}).get("records") or ACCOUNT), (cfg.get("submissions") or {}).get("written")
    if "{id}" in form or "{folder}" in form and (not written or "{id}" in Path(written).parent.name):
        return None
    return f"`sending.records` is {form}, by which every listing would have the same account: " + (
        f"{{folder}} is the folder of `submissions.written`, {written}, and its name does not hold the listing's {{id}}" if "{folder}" in form else "it holds neither {id} nor {folder}")


def account(directory, cfg, id, text):
    """The path of the submitter's account of a listing's submission, which need not be there: `sending.records`, its {id} the listing's
    id and its {folder} the name of the folder that holds the written submission `text`, or the id where there is none."""
    if wrong := shared(cfg):
        raise ValueError(wrong)
    form = str((cfg.get("sending") or {}).get("records") or ACCOUNT)
    return Path(os.path.normpath(os.path.join(os.path.abspath(directory), form.replace("{folder}", Path(text).parent.name if text else id).replace("{id}", id))))


def to_send(text):
    """The file that is sent, from the one `submissions.written` finds: beside a text (.md), the file of the same name with another
    ending; anything else is itself what is sent. None where the text has no such file beside it, or more than one."""
    text = Path(text)
    if text.suffix != ".md":
        return text
    beside = [p for p in text.parent.iterdir() if p.stem == text.stem and p != text and p.is_file()]
    return beside[0] if len(beside) == 1 else None


def stages(cfg):
    """The stages `status` runs through, in order: the configuration's `values.status`, else the list in the kind's spec; empty where neither has one."""
    if listed := (cfg.get("values") or {}).get("status"):
        return [str(s) for s in listed]
    spec = batches.PIPE / "specs" / f"{cfg.get('kind')}.md"
    m = re.search(r"^- `status` runs (.*)$", spec.read_text(), re.M) if spec.exists() else None
    return re.findall(r"`([\w-]+)`", m[1]) if m else []


def mark(p):
    """What a mark (states.drawn) says: when its listing was drawn, `at`, and by which `session`; the `file` handed, its `sha256`, the `text`
    it is made from and the path of the `account`. Empty where it was cut off before saying it, its time then the file's own."""
    said = p.read_text()
    line = lambda label: m[1] if (m := re.search(rf"^{label}: (.+)$", said, re.M)) else ""
    at, _, who = line("Drawn").partition(" by session ")
    return {"at": sent_at(at) or datetime.fromtimestamp(p.stat().st_mtime, timezone.utc), "session": who or "not named",
            "file": line("The file to attach"), "sha256": line("Its sha256"), "text": line("The text it is made from"), "account": line("Its path")}


def when(m):
    """When and by whom a listing was drawn, by its mark, for a sentence that says `drawn`."""
    return f"on {m['at'].astimezone():%Y-%m-%d at %H:%M} by " + ("this session" if m["session"] == registry.session() else f"session {m['session']}")


def alike(ident, by, r):
    """{id: by what} of the rows that look like `r`, for a person to rule on: by party, title and place, or by a number in an address of
    both. Not those whose route carries a posting id of a platform `r`'s route carries one of too, since that tells the two apart."""
    numbered = {i: f"by {n} in an address of both" for i, n in ident.numbered(r).items()}
    return {i: "by party, title and place" for i, _ in ident.named(r, r["id"]) if not ident.platforms(r) & ident.platforms(by[i])} | numbered


def later(r):
    """Whether a `tried` listing waits: True until the time its note opens with, `after <ISO date or date-time>:`, and False from then on. Where it
    gives none, True for a day after the attempt, and None from then on."""
    m = re.match(r"after (\S+?):?(?:\s|$)", r["notes_submission"], re.I)
    if at := sent_at(m[1]) if m else None:
        return at > datetime.now(timezone.utc)
    tried = sent_at(r["submission_at"])
    return True if tried and tried + timedelta(days=1) > datetime.now(timezone.utc) else None


def draw(c, pic, by, out, named):
    """(the row to send or None, {why: the rows passed over before it}, {id: {the row it looks like: by what}}). `by` holds the rows by their ids,
    `out` is what `states.drawn` gives, and `named` the ids asked for; with none, the shortlist's order is taken."""
    choice = c.cfg.get("sending") or {}
    several, hand = choice.get("several_ready") or SEVERAL[0], choice.get("by_hand") or []
    if several not in SEVERAL:
        sys.exit(f"`sending.several_ready` is {several!r}, neither {' nor '.join(SEVERAL)}")
    if none := [i for i in named if i not in by]:
        sys.exit(f"no row of the registry is {', '.join(none)}")
    hand, written = {party(p) for p in ([hand] if isinstance(hand, str) else hand)}, pic.written or {}
    room, key = dict(pic.room), lambda r: party(r["on_behalf_of"])
    for i in out:
        if key(by[i]) in room:
            room[key(by[i])] -= 1
    ready = [by[i] for i in named or pic.shortlist if named or pic.state[i] in ("submittable", "held")]
    if not named:
        ready.sort(key=lambda r: r["submission"] == "tried" and later(r) is None)   # last of all, in the shortlist's order among themselves
    gone = [r for r in pic.rows if r["submission"] in ("sent", "held") or r["id"] in out]
    ident, likes = enter.Identity(c.cfg, {r["id"]: r for r in gone + ready}.values(), c.d), {}
    past, kept = {r["id"] for r in gone}, set()   # `kept`: the ready rows nothing held back, which each later ready row is compared with as well

    def why(r):
        i, state = r["id"], pic.state[r["id"]]
        if r["submission"] == "held":
            return HELD
        if state in ("submitted", "closed", "dismissed", "discarded"):
            return state
        if i not in written:
            return "with no submission written"
        if i in out:
            return OUT
        if (same := [by[x] for x in ident.same(r) if enter.live(by[x])]) and (past & {x["id"] for x in same} or enter.standing(same + [r], written)[0] is not r):
            return REPEATS
        if key(r) in hand:
            return BY_HAND
        if room.get(key(r), 1) < 1:
            return FULL
        if not named and r["submission"] == "tried" and later(r):
            return LATER
        likes[i] = {x: how for x, how in alike(ident, by, r).items() if x in past or x in kept}
        if likes[i] and not named:
            return ALIKE
        if not to_send(written[i]):
            return NO_FILE
        kept.add(i)

    reasons = {r["id"]: why(r) for r in ready}
    count, passed = Counter(key(r) for r in ready if not reasons[r["id"]]), {}
    for r in ready:
        reason = reasons[r["id"]] or (CHOICE if several == "asked" and not named and count[key(r)] > 1 else None)
        if not reason:
            return r, passed, likes
        passed.setdefault(reason, []).append(r)
    return None, passed, likes


def opened(c, id):
    """What opening the listing again showed, for the submitter's input. It writes nothing to the registry: the submitter looks on the publisher's own page, and records what it finds."""
    p = subprocess.run([sys.executable, str(batches.HERE / "fetch.py"), str(c.d), "check", id, "--look"], capture_output=True, text=True)
    said = p.stdout.strip().split("\n")
    if said[-1] not in ("open", "closed", "not opened"):
        said = [batches.reg.cell(p.stderr)[-300:], "not opened"]
    pg = batches.page(c, id) if said[-1] == "open" else None
    return f"Its row's `url`, on {datetime.now():%Y-%m-%d at %H:%M}: {said[-1]}" + (". Its text:\n\n" + "\n".join(pg["lines"][pg["start"]:]) if pg else f": {said[-2]}" if said[:-1] else ".")


def of_party(rows, r):
    """The other rows of a listing's party to whose submission something happened."""
    return [x for x in rows if x["submission"] and x["id"] != r["id"] and party(x["on_behalf_of"]) == party(r["on_behalf_of"])]


def handed(c, pic, r, device, text, sent, path, page):
    """The items the submitter is given beside the listing itself, as its handed.md lists them. `mark` reads some of their lines back."""
    choice, conds = c.cfg.get("sending") or {}, list(conditions(c.cfg, ("score",)).values())
    notes = choice.get("browser_notes")
    if notes and not (c.d / notes).is_file():
        sys.exit(f"`sending.browser_notes` names {notes}, which is not there; nothing is drawn")
    other, entries = batches.entries(c, batches.yaml.safe_dump([choice, conds], allow_unicode=True))
    had, left = standing(party(r["on_behalf_of"]), pic.sent, pic.room)
    limits = [x for f in c.d.glob("*-limits.tsv") for x in f.read_text().split("\n")[1:] if party(x.split("\t")[0]) == party(r["on_behalf_of"])]
    return [batches.section(title, body) for title, body in (
        ("Which listing this is", f"Its id: {r['id']}\nIts title and party: {r['title']}, {r['on_behalf_of']}\n"
                                  f"Drawn: {datetime.now().astimezone().isoformat(timespec='seconds')} by session {registry.session()}"),
        ("The recording program", f"{batches.PIPE / 'bin' / 'submission.py'}\n\nThe campaign directory: {c.d}"),
        ("What to send", f"The file to attach: {sent}\nIts sha256: {hashlib.sha256(sent.read_bytes()).hexdigest()}\nThe text it is made from: {text}\n"
                         f"Beside them in {sent.parent}: " + (", ".join(sorted(p.name for p in sent.parent.iterdir() if p not in (sent, Path(text)))) or "nothing")),
        ("Your account of it", f"Its path: {path}" + ("\n\nAn earlier attempt's account is there." if path.exists() else "")),
        ("The browser", f"The device: {device}" + (f"\n\n{(c.d / notes).read_text().strip()}" if notes else "")),
        ("The listing, opened again", page),
        ("The `sending` choices", "They are written for whoever runs the campaign: what one of them has posted, asked or arranged is that person's to do.\n\n" + batches.yml(choice)),
        ("The conditions", batches.yml(conds)),
        *([("Entries of the configuration's `other` that these name", batches.yml(other))] if other else []),
        ("Applicant profile", batches.profile_paths(c) + ("\n\n" + "\n\n".join(entries) if entries else "")),
        ("Submissions to the same party", f"Sent so far: {had}." + (f" Its limits take {left} more now:\n\n" + "\n".join(limits) if left else "")
         + "".join("\n\n" + "\n".join(f"{k}: {batches.esc(x[k])}" for k in EARLIER if x[k].strip()) for x in of_party(pic.rows, r))))]


def told(pic, r):
    """What whoever draws a listing is told of it, a line each. The party's listings held for the applicant come with their notes whole, since
    what one asks may bear on this listing as well."""
    cut = lambda v: batches.esc(v if len(v) <= SHOWN else v[:SHOWN] + "…")
    others = of_party(pic.rows, r)
    asks = [x for x in others if x["submission"] == "held" and x["notes_submission"].startswith("applicant:")]
    return ([f"its party has one held for the applicant\t{x['id']}\t{x['title']}\t{batches.esc(x['notes_submission'])}\twhere what it asks bears on {r['id']} too, "
             f"`submission.py` records {r['id']} `held` for the applicant, and no submitter is started" for x in asks]
            + ["its row\t" + " · ".join(f"{k}: {cut(v)}" for k, v in r.items() if v.strip() and k not in ("id", "on_behalf_of", "title"))]
            + [f"same party\t{x['id']}\t{x['title']}\t{x['submission']} {x['submission_at']}\t{cut(x['notes_submission'])}" for x in others if x not in asks and x["submission"] != "closed"])


def prepare(c, device, named, naming):
    """Draw the next listing to send, write its submitter's input, and say what was passed over."""
    place = c.d / "data" / "batches"
    place.mkdir(parents=True, exist_ok=True)
    fcntl.flock(turn := os.open(place, os.O_RDONLY), fcntl.LOCK_EX)   # two sessions drawing at once take turns, so that none draws what the other just drew
    if wrong := shared(c.cfg):
        sys.exit(f"{wrong}; nothing is drawn")
    line = lambda x: f"{x['id']}\t{x['on_behalf_of']}\t{x['title']}"
    made, pages = None, {}   # {id: what opening its page showed}
    while not made:
        pic = states.picture(c.d)
        if pic.written is None:
            sys.exit("campaign.json5 names no `submissions.written`, so a written submission cannot be told")
        by = {r["id"]: r for r in pic.rows}
        out = states.drawn(c.d, by)
        r, passed, likes = draw(c, pic, by, out, named)
        if not r:
            break
        pages[r["id"]] = pages.get(r["id"]) or opened(c, r["id"])
        text = pic.written[r["id"]]
        path = account(c.d, c.cfg, r["id"], text)
        pre = handed(c, pic, r, device, text, to_send(text), path, pages[r["id"]])
        file = (batches.read_listing(c, r["id"]) or "").split("---\n", 2)[-1].strip("\n")
        listing = batches.block(r["id"], "listing file", r, [k for k in c.header if k != "id"], file, c.is_copy(r))
        theirs = lambda rows: [x for x in rows if x["id"] == r["id"] or x["submission"] and party(x["on_behalf_of"]) == party(r["on_behalf_of"])]
        # Opening the page takes time: the listing is marked only where its row, and what its party was sent, are still as they were.
        with registry.locked(c.d / "registry.tsv", fcntl.LOCK_SH):
            header, cells, _ = registry.parse(c.d / "registry.tsv")
            if theirs(dict(zip(header, x)) for x in cells) == theirs(pic.rows):
                made = batches.put(c, f"submitter-{r['id']}", pre, [listing], prompt=batches.PIPE / "confinement" / "submitter" / "prompt.md", result=path)
    print("\n".join([f"{made}\tsonnet\t{line(r)}", *told(pic, r)]) if made else "nothing is ready to send")
    for i, files in out.items():
        print(f"drawn earlier, with no outcome recorded\t{line(by[i])}\tdrawn {when(mark(files[-1]))}: a submitter may still be at it; once it is known, `submission.py` records it `sent` where it went, or `released` where it did not")
    now, over = r and r["id"], {x["id"] for x in passed.get(ALIKE, [])}
    became = lambda x: "drawn now" if x == now else "drawn" if x in out else by[x]["submission"] if by[x]["submission"] in ("sent", "held") else "ready before it"
    for i in [i for i, near in likes.items() if near and (i == now or i in over or now in near)]:
        print(f"looks like another\t{line(by[i])}\t" + "; ".join(f"{x} {became(x)}, {how}" for x, how in likes[i].items())
              + ": where it is the same listing, `submission.py` records it `ruled` with same_listing; where it is not, --ids sends it")
    if passed:
        print("passed over: " + "; ".join(f"{len(rows)} {why}" for why, rows in passed.items()) + ("" if naming or named else " (--passed names them)"))
    for why, rows in passed.items() if naming or named else ():
        for x in rows:
            print(f"passed over\t{line(x)}\t{why}")
    os.close(turn)
