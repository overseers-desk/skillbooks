"""Sending a listing's submission: where the account of the sending goes, which listing is drawn next, and the input of the submitter
that sends it."""
import fcntl, glob, hashlib, os, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

import batches, enter, registry, states
from conditions import conditions

ACCOUNT = "submissions/{id}/account.md"   # where the submitter's account goes when `sending.records` names no place
EARLIER = ("id", "title", "url", "route", "submission", "submission_at", "notes_submission", "status", "source")   # what the submitter is told of the same party's other rows
SHOWN = 120                               # characters of a cell shown to whoever draws a listing


def sent_at(text):
    """When a submission was sent, or None where the cell is no ISO time; a time with no offset is read as UTC."""
    try:
        t = datetime.fromisoformat(text.strip())
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def to_send(text):
    """(text, file to send) of a written submission, from the `text` of bin/states.sql, which may still hold a * where {id} names a folder.
    Beside a text (.md) the file to send is the one file of the same name with another ending; any other text is itself sent. None for
    what is not found."""
    texts = [Path(text)] if os.path.exists(text) else sorted(map(Path, glob.glob(text)))
    for t in texts:
        beside = [p for p in t.parent.iterdir() if p.stem == t.stem and p != t] if t.suffix == ".md" else [t]
        if len(beside) == 1:
            return str(t), str(beside[0])
    return str(texts[0]) if texts else None, None


def marks(directory, id):
    """The marks of a listing's draws, oldest first: the submitter's inputs written for it, data/batches/submitter-{id}-<stamp>-<n>.md,
    each until submission.py adds .settled to its name."""
    return sorted(p for p in (Path(directory) / "data" / "batches").glob(f"submitter-{id}-*.md") if re.fullmatch(rf"submitter-{re.escape(id)}-\d+-\d+-\d+\.md", p.name))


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


def stages(cfg):
    """The stages `status` runs through, in order: the configuration's `values.status`, else the list in the kind's spec; empty where neither has one."""
    if listed := (cfg.get("values") or {}).get("status"):
        return [str(s) for s in listed]
    spec = batches.PIPE / "specs" / f"{cfg.get('kind')}.md"
    m = re.search(r"^- `status` runs (.*)$", spec.read_text(), re.M) if spec.exists() else None
    return re.findall(r"`([\w-]+)`", m[1]) if m else []


def mark(p):
    """What a mark (`marks`) says: when its listing was drawn, `at`, and by which `session`; the `file` handed, its `sha256`, the `text`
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


def draw(c, pic, named):
    """(the row to send or None, [(a row held now, the note it was held with)]): the first listing on the ranking, or of the ids `named`, whose
    state is submittable and that is not drawn. A listing that repeats a posting another live row holds, where that row stands before it, stops
    the draw. One that looks like a row sent, held or drawn is recorded held, with a note naming that row, and the next is taken; a named one
    is not compared, since a person has judged the two different."""
    from transitions import by_hand   # here, since it imports batches, which imports this file
    by, held = {r["id"]: r for r in pic.rows}, []
    if none := [i for i in named if i not in by]:
        sys.exit(f"no row of the registry is {', '.join(none)}")
    written, drawn = pic.written or {}, {i for i, x in pic.of.items() if x["drawn"] == "1"}
    past = {r["id"] for r in pic.rows if r["submission"] in ("sent", "held")} | drawn
    ready = {i for i in pic.ranking if pic.state[i] in ("submittable", "held")}
    ident = enter.Identity(c.cfg, [r for r in pic.rows if r["id"] in past | ready], c.d)   # a repeat among other rows is enter.py repeats' to find
    for i in named or pic.ranking:
        r, x = by[i], pic.of[i]
        if x["state"] != "submittable" or i in drawn:
            if named:
                print(f"not drawn\t{i}\t{r['title']}\tits state is {x['state']}: {x['why']}")
            continue
        if (same := [by[s] for s in ident.same(r) if enter.live(by[s])]) and (first := enter.standing(same + [r], written, drawn))[0] is not r:
            sys.exit(f"{i} repeats {first[0]['id']}, which stands ({first[1]}): `enter.py {registry.configuration(c.d)} repeats` settles it; nothing is drawn")
        if named or not (near := {s: how for s, how in alike(ident, by, r).items() if s in past}):
            return r, held
        note = "looks like " + "; ".join(f"{s}, {by[s]['submission'] or 'drawn'} {by[s]['submission_at']}".rstrip() + f" ({how})" for s, how in near.items()) + (
            ": where it is the same listing, it is ruled a repeat (`ruled` with same_listing); where it is not, it is released and drawn by --ids")
        sets = registry.submission("held", note)
        with by_hand(c.d) as did:
            if registry.write_rows(c.d, [registry.update(r, sets)])[0][1]:
                did.append(f"{i} ({r['on_behalf_of']}) held: it looks like {', '.join(near)}")
                r |= sets
                past.add(i)
                held.append((r, note))
            else:
                print(f"not held\t{i}\t{r['title']}\tit looks like {', '.join(near)}, and its row changed meanwhile")
    return None, held


def opened(c, id):
    """What opening the listing again showed, for the submitter's input. It writes nothing to the registry: the submitter looks on the publisher's own page, and records what it finds."""
    p = subprocess.run([sys.executable, str(batches.HERE / "fetch.py"), str(registry.configuration(c.d)), "check", id, "--look"], capture_output=True, text=True)
    said = p.stdout.strip().split("\n")
    if said[-1] not in ("open", "closed", "not opened"):
        said = [batches.reg.cell(p.stderr)[-300:], "not opened"]
    pg = batches.page(c, id) if said[-1] == "open" else None
    return f"Its row's `url`, on {datetime.now():%Y-%m-%d at %H:%M}: {said[-1]}" + (". Its text:\n\n" + "\n".join(pg["lines"][pg["start"]:]) if pg else f": {said[-2]}" if said[:-1] else ".")


def of_party(pic, r):
    """The other rows of a listing's party to whose submission something happened."""
    party = pic.of[r["id"]]["party"]
    return [x for x in pic.rows if x["submission"] and x["id"] != r["id"] and pic.of[x["id"]]["party"] == party]


def handed(c, pic, r, device, path, page):
    """The items the submitter is given beside the listing itself, as its handed.md lists them. `mark` reads some of their lines back."""
    choice, conds = c.cfg.get("sending") or {}, list(conditions(c.cfg, ("score",)).values())
    notes = choice.get("browser_notes")
    if notes and not (registry.configuration(c.d) / notes).is_file():
        sys.exit(f"`sending.browser_notes` names {notes}, which is not there; nothing is drawn")
    other, entries = batches.entries(c, batches.yaml.safe_dump([choice, conds], allow_unicode=True))
    x = pic.of[r["id"]]
    text, sent = to_send(x["text"])
    if not sent:
        sys.exit(f"{r['id']}: no one file to send is at {x['text']}; nothing is drawn")
    sent = Path(sent)
    limit = f" Its limit, {x['cap']} in {x['days']} days" + (f" ({x['stated']})" if x["stated"] else "") + f", takes {x['room']} more now." if x["cap"] else ""
    return [batches.section(title, body) for title, body in (
        ("Which listing this is", f"Its id: {r['id']}\nIts title and party: {r['title']}, {r['on_behalf_of']}\n"
                                  f"Drawn: {datetime.now().astimezone().isoformat(timespec='seconds')} by session {registry.session()}"),
        ("The recording program", f"{batches.PIPE / 'bin' / 'submission.py'}\n\nThe campaign directory: {registry.configuration(c.d)}"),
        ("What to send", f"The file to attach: {sent}\nIts sha256: {hashlib.sha256(sent.read_bytes()).hexdigest()}\nThe text it is made from: {text}\n"
                         f"Beside them in {sent.parent}: " + (", ".join(sorted(p.name for p in sent.parent.iterdir() if p not in (sent, Path(text)))) or "nothing")),
        ("Your account of it", f"Its path: {path}" + ("\n\nAn earlier attempt's account is there." if path.exists() else "")),
        ("The browser", f"The device: {device}" + (f"\n\n{(registry.configuration(c.d) / notes).read_text().strip()}" if notes else "")),
        ("The listing, opened again", page),
        ("The `sending` choices", "They are written for whoever runs the campaign: what one of them has posted, asked or arranged is that person's to do.\n\n" + batches.yml(choice)),
        ("The conditions", batches.yml(conds)),
        *([("Entries of the configuration's `other` that these name", batches.yml(other))] if other else []),
        ("Applicant profile", batches.profile_paths(c) + ("\n\n" + "\n\n".join(entries) if entries else "")),
        ("Submissions to the same party", f"Sent {'in its period' if x['days'] else 'so far'}: {x['sent']}." + limit
         + "".join("\n\n" + "\n".join(f"{k}: {batches.esc(o[k])}" for k in EARLIER if o[k].strip()) for o in of_party(pic, r))))]


def told(pic, r):
    """What whoever draws a listing is told of it, a line each. The party's held listings come with their notes whole, since what one waits
    for may bear on this listing as well."""
    cut = lambda v: batches.esc(v if len(v) <= SHOWN else v[:SHOWN] + "…")
    others = of_party(pic, r)
    holds = [x for x in others if x["submission"] == "held"]
    return ([f"its party has one held\t{x['id']}\t{x['title']}\t{batches.esc(x['notes_submission'])}\twhere what it waits for bears on {r['id']} too, "
             f"`submission.py` records {r['id']} `held`, and no submitter is started" for x in holds]
            + ["its row\t" + " · ".join(f"{k}: {cut(v)}" for k, v in r.items() if v.strip() and k not in ("id", "on_behalf_of", "title"))]
            + [f"same party\t{x['id']}\t{x['title']}\t{x['submission']} {x['submission_at']}\t{cut(x['notes_submission'])}" for x in others if x not in holds and x["submission"] != "closed"])


def prepare(c, device, named):
    """Draw the next listing to send, write its submitter's input, and say what was held on the way."""
    place = c.d / "data" / "batches"
    place.mkdir(parents=True, exist_ok=True)
    fcntl.flock(turn := os.open(place, os.O_RDONLY), fcntl.LOCK_EX)   # two sessions drawing at once take turns, so that none draws what the other just drew
    if wrong := shared(c.cfg):
        sys.exit(f"{wrong}; nothing is drawn")
    line = lambda x: f"{x['id']}\t{x['on_behalf_of']}\t{x['title']}"
    made, pages, held = None, {}, []   # {id: what opening its page showed}
    while not made:
        pic = states.picture(c.d, c.cfg)
        if pic.written is None:
            sys.exit("campaign.json5 names no `submissions.written`, so a written submission cannot be told")
        r, now = draw(c, pic, named)
        held += now
        if not r:
            break
        pages[r["id"]] = pages.get(r["id"]) or opened(c, r["id"])
        path = account(c.d, c.cfg, r["id"], pic.of[r["id"]]["text"])
        pre = handed(c, pic, r, device, path, pages[r["id"]])
        file = (batches.read_listing(c, r["id"]) or "").split("---\n", 2)[-1].strip("\n")
        listing = batches.block(r["id"], "listing file", r, [k for k in c.header if k != "id"], file, c.is_copy(r))
        party = pic.of[r["id"]]["party"]
        theirs = lambda rows: [x for x in rows if x["id"] == r["id"] or x["submission"] and (pic.of.get(x["id"]) or {}).get("party") == party]
        # Opening the page takes time: the listing is marked only where its row, and what its party was sent, are still as they were.
        with registry.locked(c.d / "registry.tsv", fcntl.LOCK_SH):
            header, cells, _ = registry.parse(c.d / "registry.tsv")
            if theirs(dict(zip(header, x)) for x in cells) == theirs(pic.rows):
                made = batches.put(c, f"submitter-{r['id']}", pre, [listing], prompt=batches.PIPE / "confinement" / "submitter" / "prompt.md", result=path)
    print("\n".join([f"{made}\tsonnet\t{line(r)}", *told(pic, r)]) if made else "nothing is ready to send")
    for x, note in held:
        print(f"held now\t{line(x)}\t{note}")
    for i in [i for i, x in pic.of.items() if x["drawn"] == "1" and i != (r and r["id"])]:
        m = marks(c.d, i)
        print(f"drawn earlier, with no outcome recorded\t{line(next(x for x in pic.rows if x['id'] == i))}\t"
              + (f"drawn {when(mark(m[-1]))}" if m else "drawn") + ": a submitter may still be at it; once it is known, `submission.py` records it `sent` where it went, or `released` where it did not")
    os.close(turn)
