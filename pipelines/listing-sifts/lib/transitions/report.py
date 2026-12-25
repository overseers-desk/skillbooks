"""What became of a campaign's listings: those to whose submission something happened, counted by what it was, and named; what the submitters
answered; what each search brought; and how the opening of pages goes."""
import json, re
from collections import Counter, defaultdict
from datetime import datetime

import enter, fetch, order, runlog, sending
from batches import esc
from conditions import REPEAT
from enter import named_in
from registry import cell
from sending import WAITS_FOR
from shortlist import sent_at

ORDER = ("sent", "held", "tried", "closed", "ruled out")   # how the counts are ordered, by the word each opens with; any other follows
IDLE = 15 * 60   # seconds between two pages of a site after which the site was not being opened


def became(r, state):
    """What became of a listing, in a few words; its state where nothing happened to its submission."""
    if r["submission"] == "sent":
        return "sent"
    if r["removed_by"]:
        return "ruled out"
    if r["submission"] == "held":
        kind = r["notes_submission"].split(":")[0]
        return f"held for {kind}" if kind in WAITS_FOR else "held, for no kind of thing named"
    return r["submission"] or state


def ordered(groups):
    return sorted(groups, key=lambda g: (next((n for n, w in enumerate(ORDER) if g.startswith(w)), len(ORDER)), g))


def text(run, since=None, top=None):
    """The report: a line of counts, how far down the shortlist submissions are written, then the listings of each count, a line each. With
    `since`, only what happened from that time on; with ids given to the run, those listings whatever happened to them, and for one id
    its row, a column a line."""
    pic = run.picture()
    by = {r["id"]: r for r in pic.rows}
    if none := [i for i in run.ids or [] if i not in by]:
        return "no row of the registry is " + ", ".join(none)
    if run.ids and len(run.ids) == 1:
        r = by[run.ids[0]]
        return "\n".join([f"state: {pic.state[r['id']]}"] + [f"{k}: {esc(v)}" for k, v in r.items() if v.strip()])
    rows = [by[i] for i in run.ids] if run.ids else [r for r in pic.rows if r["submission"]]
    if since:
        rows = [r for r in rows if (at := sent_at(r["submission_at"])) and at >= since]
    groups = {}
    for r in sorted(rows, key=lambda r: at.timestamp() if (at := sent_at(r["submission_at"])) else 0):
        groups.setdefault(became(r, pic.state[r["id"]]), []).append(r)
    names = ordered(groups)
    lines = [f"{len(rows)} listings: " + " · ".join(f"{len(groups[g])} {g}" for g in names), *([] if run.ids else reach(pic, by, top))]
    for g in names:
        lines += ["", f"{g}:"]
        for r in groups[g]:
            more = [r["submission_at"], r["status"]] if g == "sent" else [r["route"], r["notes_submission"]] if g.startswith("held") else [r["submission_at"], r["notes_submission"]]
            if g == "ruled out":
                same = named_in(pic.cfg["id_format"], r) if r["removed_by"] == REPEAT else ""
                more = [r["removed_by"] + (f": repeats {same} ({became(by[same], pic.state[same])})" if same in by else ""), r["notes_submission"]]
            lines.append("\t".join([r["id"], r["on_behalf_of"], r["title"], *more]))
    return "\n".join(lines)


def reach(pic, by, top):
    """How far down the shortlist submissions are written, in a line, and with `top` what became of its first listings."""
    if pic.written is None:
        return []
    without = [n for n, i in enumerate(pic.shortlist, 1) if i not in pic.written and by[i]["submission"] != "sent"]
    lines = [f"the shortlist holds {len(pic.shortlist):,}; " + (f"the first with no submission written is number {without[0]:,}" if without else "every submission is written")]
    if top:
        count = Counter(became(by[i], pic.state[i]) for i in pic.shortlist[:top])
        lines.append(f"of its first {min(top, len(pic.shortlist))}: " + " · ".join(f"{count[g]} {g}" for g in ordered(count)))
    return lines


def table(head, rows):
    return "\n".join("\t".join(map(str, r)) for r in [head, *rows])


def questions(text):
    """[question, answer, how it was reached, the entry it rests on] for each row of an account's tables of questions, whose header the
    submitter's prompt gives. An older account's is known by a column of questions, or of fields, beside one of answers; what it lacks is empty."""
    split = lambda x: [cell(v.replace("\\|", "|")) for v in re.split(r"(?<!\\)\|", x.strip().removeprefix("|"))]
    out, at, lines = [], None, text.split("\n")
    for x, after in zip(lines, [*lines[1:], ""]):
        if not x.lstrip().startswith("|"):
            at = None
        elif re.fullmatch(r"\s*\|[\s:|-]*-[\s:|-]*", after):
            head, at = [v.lower() for v in split(x)], []
            for words in ("question|field", "answer", r"how\b|source", "entry"):
                at.append(next((n for w in words.split("|") for n, v in enumerate(head) if n not in at and re.search(w, v)), None))
            at = None if None in at[:2] else at
        elif at and not re.fullmatch(r"[\s:|-]*", x):
            row = split(x)
            out.append(["" if n is None else "".join(row[n:n + 1]) for n in at])
    return out


def answers(run, since=None):
    """Each question the submitters answered, a line each, for a person to read down against the applicant's record: of the listings given to
    the run, else of those sent; where a time is given, of what happened from then on. The accounts not read are named under them."""
    pic, rows, left = run.picture(), [], []
    by = {r["id"]: r for r in pic.rows}
    if none := [i for i in run.ids or [] if i not in by]:
        return "no row of the registry is " + ", ".join(none)
    if wrong := sending.shared(pic.cfg):
        return wrong
    for r in [by[i] for i in run.ids] if run.ids else [r for r in pic.rows if r["submission"] == "sent"]:
        if since and not ((at := sent_at(r["submission_at"])) and at >= since):
            continue
        path = sending.account(run.directory, pic.cfg, r["id"], (pic.written or {}).get(r["id"]))
        found = questions(path.read_text()) if path.exists() else []
        rows += [[r["id"], r["on_behalf_of"], *x] for x in found]
        left += [] if found else [f"not read\t{r['id']}\t" + (f"no table of questions and answers in {path}" if path.exists() else f"no account at {path}")]
    return "\n".join([table(["id", "on_behalf_of", "question", "answer", "how reached", "entry"], rows), *left])


def searches(run, since=None):
    """What each search of a source brought, over the searches files made since a time: its place in the source's list as the campaign now
    has it, what it returned, how many of those the registry did not hold, how many of the new were read, and how many are wanted so far."""
    pic = run.picture()
    by, want = {r["id"]: r for r in pic.rows}, order.wanted(pic)
    ident = enter.Identity(pic.cfg, pic.rows)
    asked = {s["name"]: s["searches"] for s in pic.cfg.get("sources") or [] if isinstance(s.get("searches"), list)}
    found, waiting = defaultdict(Counter), {p.name for p in enter.waiting(run.directory)}
    ended = {}
    for p in enter.searches_files(run.directory):
        m = re.fullmatch(r"(.+?)-(\d{8})(?:-(\d{6}))?", p.stem)
        if since and (not m or datetime.strptime(m[2] + (m[3] or "235959"), "%Y%m%d%H%M%S").astimezone() < since):
            continue
        source, finds = m[1] if m else p.stem, run.directory / "data" / "finds" / p.name
        for line in enter.tsv(enter.report_of(p))[1] if enter.report_of(p).exists() else []:
            key = source, line.get("search", "")
            found[key].update(files=1, returned=int(line.get("returned") or 0), new=int(line.get("new") or 0), waits=p.name in waiting)
            ended[key] = line.get("stopped", "")
        for f in enter.tsv(finds)[1] if finds.exists() else []:
            row = by.get(ident.find(f)[0])
            found[source, f.get("search", "")].update(read=int(bool(row and row["route"])), wanted=int(bool(row and row["id"] in want)))   # an empty Counter would keep the True and False

    def what(source, n):
        listed = asked.get(source, [])
        return json.dumps(listed[int(n) - 1], ensure_ascii=False) if n.isdigit() and 0 < int(n) <= len(listed) else ""
    rows = [[s, n, c["files"], c["returned"], c["new"], c["read"], c["wanted"], ended.get((s, n), "") + "; not entered" * bool(c["waits"]), what(s, n)]
            for (s, n), c in sorted(found.items(), key=lambda x: (x[0][0], int(x[0][1]) if x[0][1].isdigit() else 0))]
    return table(["source", "search", "times", "returned", "new", "read", "wanted", "ended", "parameters"], rows) if rows else "no searches file"


def kind_of(words):
    """The kind of a fault: its words without what is particular to one listing."""
    words = re.sub(r'.*?"detail": "|.*?\'detail\': \'', "", words)
    return re.sub(r"\d{4,}", "#", re.sub(r"https?://\S+", "<address>", words))[:90].strip()


def fetching(run, since=None):
    """Pages an hour by site and route, over the time each site was being opened; the faults by kind; and, where pages were opened in the
    learned order, how many of those were wanted against those drawn at random."""
    pages, faults, drawn, shut = defaultdict(list), defaultdict(list), {}, Counter()
    for r in runlog.runs(run.directory / "data" / "fetch.log", "fetch.py"):
        learned = False
        for at, _, said in r.lines:
            if said.startswith("order: "):
                learned = said == "order: learned"
            if since and at.astimezone() < since:
                continue
            if m := re.match(r"(\S+) (\S+) opened by (\w+)(.*)", said):
                pages[m[2], m[3]].append(at)
                drawn[m[1]] = fetch.AT_RANDOM in m[4], learned
            elif m := re.match(r"(\S+) (\S+) closed: ", said):
                shut[m[2]] += 1
            elif m := re.match(r"\S+ (\S+) not opened: (.*)", said):
                faults[m[1], kind_of(m[2])].append(at)
            elif m := re.match(r"(search \d+: fault|\S+ refused:|\S+ stopped:) (.*)", said):
                faults[m[1].removesuffix(":").split()[0], kind_of(said)].append(at)
    rows = []
    for (site, route), ats in sorted(pages.items(), key=lambda x: -len(x[1])):
        ats.sort()
        hours = sum(gap for a, b in zip(ats, ats[1:]) if (gap := (b - a).total_seconds()) < IDLE) / 3600
        rows.append([site, route, len(ats), f"{(len(ats) - 1) / hours:.0f}" if hours > .05 else "", shut.pop(site, 0), f"{ats[-1]:%d %b %H:%M}"])
    out = [table(["site", "route", "pages", "an hour", "found closed", "last"], rows) if rows else "no page opened"]
    if faults:
        out += ["", table(["faults", "site", "kind", "last"], [[len(ats), site, kind, f"{max(ats):%d %b %H:%M}"] for (site, kind), ats in sorted(faults.items(), key=lambda x: -len(x[1]))[:40]])]
    if any(learned for _, learned in drawn.values()):
        pic = run.picture()
        want, judged = order.wanted(pic), {r["id"] for r in pic.rows if r["route"] and pic.state[r["id"]] != "scorable"}
        share = lambda ids: f"{sum(i in want for i in ids)} of {len(ids)} judged since are wanted" + (f" ({100 * sum(i in want for i in ids) / len(ids):.0f}%)" if ids else "")
        out += ["", "opened in the learned order: " + share([i for i, (random, learned) in drawn.items() if learned and not random and i in judged]),
                "drawn at random beside them: " + share([i for i, (random, learned) in drawn.items() if random and i in judged])]
    return "\n".join(out)
