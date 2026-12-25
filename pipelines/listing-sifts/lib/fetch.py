#!/usr/bin/env python3
"""Open the listings a SIFTS campaign has found and not yet read, and make the searches its sources list.

Usage: fetch.py <campaign-directory> open [--source NAME] [--ids FILE] [--without SITE,...] [--refresh] [--limit N] [--dry-run]
       fetch.py <campaign-directory> check (<id> | --ids FILE) [--look]
       fetch.py <campaign-directory> search [--source NAME] [--search 3,5-7] [--dry-run]
`transition.py <campaign-directory> readable`, or `search`, calls these and does what follows them; called by hand they do this and no more.
`open` takes the rows waiting to be read (an empty route, an empty removed_by, submission neither sent nor closed) in the campaign's
`open_order`, optionally only those whose first source is NAME, and looks every half hour for rows entered since, ordering them anew; or
the rows whose ids --ids lists, one per line, in the order they stand there. --without names sites to leave alone, as the log names them.
--refresh, with --ids, fetches the listings again where a page is saved and replaces it. Each row is tried by the routes of its site in resources/fetch/<kind>.yaml (kind is the
campaign configuration's `kind`), in order, until one returns the listing's text: the site's skill through the overseer command
(the yaml's `overseer_command`), the platform's own interface for programs, a plain GET of the url, the overseer command's --dump
of the url. Of a fetched page it saves the schema.org object the yaml names where the page carries one, else its <main> or
<article>, else all of it. A route that is refused, comes back empty or gives a page without the listing's title hands the row to the next. The text is saved to
<campaign>/data/pages/{id}.md (a skill's answer, as it came, to {id}.json); a row with a page saved there is skipped. A listing a
route shows closed gets submission = closed, unless it was sent; one no route opened gets a line in notes_sweep. Both go through registry.py. Progress goes to
stderr and a count per host to stdout at the end.
A host that fails the yaml's `stop_after` rows in a row is left alone for a quarter of an hour and then tried once more. One whose words
refuse the caller (HTTP 429 or 999, a sign-in, a challenge), or that the overseer does not run, is not called again in the run.
`check` opens one listing again, as `open --refresh` does, for whoever is about to write its submission; the last line it prints is
`open`, `closed`, or `not opened`, where no route could tell. With --look it writes nothing to the registry, and what showed a listing
closed, or kept it from being opened, is on the line before the last. With --ids it opens many again before they are used, and prints a
line for each, `id<TAB>open`, `closed` or `not opened`; one opened or found closed today is not fetched again, so that a call cut off
can be made again.
`search` makes each source's searches (specs/searches.md) and writes its files into data/searches/, nothing to the registry, printing
`searches file: PATH` for each searches file as it starts it; --source
takes one source, and --search the searches of its list with those numbers, so that a source searched as a visitor would is taken search by search.
After a search that ends on a failed fetch, no other search of its site is made, but for a platform's boards, each asked on its own until
the platform refuses the caller.
--dry-run lists the searches and makes none.
A person or a session that wants a long run of either command to stop before its next call writes a file named HOLD in
<campaign>/data/pages/; the run stops and exits 9.
A run that is not a --dry-run appends to <campaign>/data/fetch.log (lib/runlog.py), which several runs share: START with the host's name,
the boot and the command with its arguments; LOG for each progress line printed to stderr; END with why the run ended: done, HOLD, a site
that refused (its words), interrupted (SIGINT or SIGTERM), or error and its message. To stop a run, write data/pages/HOLD (it stops before
its next call, and the file is removed by hand afterwards), or send it SIGTERM. The log is append-only and is not a state of any listing.
"""
import argparse, html as html_lib, json, random, re, shutil, signal, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import order, runlog
from enter import FETCH, first_source, host_of, kind_yaml, load, page_files, republishers, site_of, words
from registry import cell, lit, sql, submission, update, write_rows
from shortlist import Fault
from states import picture, unread

HERE = Path(__file__).resolve().parent
ROUTES = ("skill", "interface", "plain", "dump")
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:130.0) Gecko/20100101 Firefox/130.0"
THREADS = 8            # hosts opened side by side, one thread each; a default, no measurement sets it
WRITE_EVERY = 60       # seconds between two writes of what was found: registry.py rewrites the whole registry for each call, so what is found meanwhile goes in one, and a run that is killed loses at most this much
AGAIN = 30 * 60        # seconds after which `open` looks again for the rows that wait, and orders them anew
REST = 15 * 60         # seconds a host that failed `stop_after` rows in a row is left alone before it is tried once more
BESIDE = 20            # seconds between two looks at how many runs of this file share the sites' pace
SHARE = 0.05           # of the rows opened in the learned order, how many are drawn at random from all that wait, by which that order can be checked
AT_RANDOM = "(drawn at random)"   # what the log says of one
REFUSES = re.compile(r"HTTP (?:429|999)\b|\bsign.?in\b|authwall|checkpoint|challenge|blocking this address", re.I)   # a site's words that refuse the caller, not the row


RUNLOG = None          # <campaign>/data/fetch.log while a run that is not a dry run is under way
INTERRUPTED = None     # the name of the signal that interrupted the run


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, file=sys.stderr, flush=True)
    if RUNLOG:
        runlog.write(RUNLOG, "LOG", " ".join(str(x) for x in a))


def interrupt(signum, frame):
    global INTERRUPTED
    INTERRUPTED = signal.Signals(signum).name
    raise KeyboardInterrupt


def ended(code):
    """Why a run that exited with this code or message ended."""
    if INTERRUPTED:
        return f"interrupted ({INTERRUPTED})"
    if code in (None, 0):
        return "done"
    return f"error: {code}"


def under_way(campaign, command):
    """The runs of a command of this file on a campaign that are alive, as its fetch.log tells them."""
    return [r for r in runlog.runs(Path(campaign) / "data" / "fetch.log", "fetch.py") if r.state == "working" and command in r.cmd.split()]


# ---- the registry, only through registry.py

class Writes:
    """Statements for registry.py, gathered and sent together; each restates the state its row had to be in."""

    def __init__(self, campaign, look=False):
        self.campaign, self.look, self.pending, self.at, self.lock = campaign, look, [], time.time(), threading.Lock()

    def add(self, row, sets):
        with self.lock:
            self.pending.append(update(row, sets))

    def flush(self, every=0):
        """Write what has gathered, where the last write is that many seconds ago."""
        if time.time() < self.at + every:
            return
        with self.lock:
            batch, self.pending = self.pending, []
        self.at = time.time()
        if not batch or self.look:
            return
        try:
            said = write_rows(self.campaign, batch)
        except KeyboardInterrupt:   # the stop ended registry.py with it: made again, since a write restates its rows and changes none twice
            write_rows(self.campaign, batch)
            raise
        for i, ok in said:
            if not ok:
                log(i, "the row changed meanwhile; nothing written for it")


# ---- the rows

def load_rows(campaign, args):
    """(the rows to open, in their order, whether that order was learned)."""
    _, cfg, _, rows = load(campaign)
    learned = False
    if args.ids or args.want:
        want = args.want or Path(args.ids).read_text().split()
        by = {r["id"]: r for r in rows}
        for i in want:
            if i not in by:
                log(i, "is not in the registry")
        rows = [by[i] for i in dict.fromkeys(want) if i in by]
    else:
        rows, learned = order.ordered(cfg, [r for r in rows if unread(r)], lambda: picture(campaign))
    if args.source:
        rows = [r for r in rows if first_source(r["source"]) == args.source]
    return rows[: args.limit] if args.limit else rows, learned


class Waiting:
    """The rows to open, each host's in their order. Where nobody named them, they are looked for and ordered again every AGAIN seconds, so
    that a row entered, or a judgement made, while the run goes on counts."""

    def __init__(self, campaign, args, sites):
        self.campaign, self.args, self.sites = campaign, args, sites
        self.fixed = bool(args.ids or args.want or args.limit)
        self.taken, self.hosts, self.lock, self.learned = set(), {}, threading.Lock(), None
        self.look()

    def look(self):
        rows, learned = load_rows(self.campaign, self.args)
        hosts = {}
        for r in rows:
            if r["id"] not in self.taken:
                site = site_of(self.sites, r["url"])
                hosts.setdefault(site["name"] if site else host_of(r["url"]) or "(no host)", []).append((r, site))
        if learned != self.learned and not self.fixed:
            log("order:", "learned" if learned else "newest first")
        with self.lock:
            self.hosts = {h: [x for x in items if x[0]["id"] not in self.taken] for h, items in hosts.items()}
            self.learned, self.at = learned, time.time()

    def again(self):
        if self.fixed or time.time() < self.at + AGAIN:
            return
        try:
            self.look()
        except (Exception, SystemExit) as e:   # a configuration someone is in the middle of changing does not end days of opening
            log(f"the rows were not looked for again, and the order they had is kept: {type(e).__name__}: {e}")
            self.at = time.time()

    def take(self, host):
        """The next row of a host, its site, and whether it was drawn at random; None where the host has none left."""
        with self.lock:
            if not (items := self.hosts.get(host)):
                return None
            drawn = self.learned and random.random() < SHARE
            row, site = items.pop(random.randrange(len(items)) if drawn else 0)
            self.taken.add(row["id"])
            return row, site, drawn


# ---- the sites

def fill(obj, groups):
    """A copy of a template (strings, lists, dicts) with {name} replaced by the url's groups."""
    if isinstance(obj, str):
        return re.sub(r"\{(\w+)\}", lambda m: groups.get(m.group(1), m.group(0)), obj)
    if isinstance(obj, list):
        return [fill(x, groups) for x in obj]
    if isinstance(obj, dict):
        return {k: fill(v, groups) for k, v in obj.items()}
    return obj


def dig(obj, path):
    for k in path.split("."):
        if isinstance(obj, list) and k.isdigit():
            obj = obj[int(k)] if int(k) < len(obj) else None
        elif isinstance(obj, list):
            obj = [x for x in (dig(o, k) for o in obj) if x not in (None, "")]
            obj = ", ".join(map(str, obj)) if obj and all(isinstance(x, (str, int, float)) for x in obj) else (obj or None)
        elif isinstance(obj, dict):
            obj = obj.get(k)
        else:
            return None
    return obj


# ---- pace and requests

class Pace:
    """One request at a time to a host, a gap after each. `runs` counts the runs of this file under way on the campaign: they do not see each
    other's requests, so each leaves as many gaps after its own as there are runs."""

    def __init__(self, runs):
        self.runs, self.share, self.at, self.locks, self.guard = runs, 1, 0, {}, threading.Lock()

    def lock(self, host):
        with self.guard:
            return self.locks.setdefault(host, threading.Lock())

    def get(self, host, gap, do):
        with self.lock(host):
            try:
                return do()
            finally:
                if time.time() > self.at + BESIDE:
                    self.at, self.share = time.time(), max(1, self.runs())
                time.sleep(gap * self.share * random.uniform(0.9, 1.3))


class Refused(Exception):
    pass


class SiteStop(Exception):
    """A site must not be called again in this run: the overseer's pace for it is below the safe interval, or the overseer's breaker holds it."""


class Hold(Exception):
    """A HOLD file stands in data/pages."""


def request(url, pace, gap, method="GET", headers=None, data=None, timeout=45):
    """(status, body bytes, final url). A 403, 429 or 999 raises Refused; other errors are retried twice and then raised."""
    h = {"User-Agent": UA, "Accept-Language": "en,es;q=0.8"}
    h.update(headers or {})
    last = None
    for attempt in range(3):
        def do():
            req = urllib.request.Request(url, data=data, headers=h, method=method)
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return r.status, r.read(), r.geturl()
            except urllib.error.HTTPError as e:
                return e.code, e.read(), url
        try:
            code, body, final = pace.get(host_of(url), gap, do)
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(3 * (attempt + 1))
            continue
        if code in (403, 429, 999):
            raise Refused(f"HTTP {code}")
        if code >= 500:
            last = f"HTTP {code}"
            time.sleep(3 * (attempt + 1))
            continue
        return code, body, final
    raise RuntimeError(last)


def markdown(html):
    if not html or not html.strip():
        return ""
    p = subprocess.run(["pandoc", "-f", "html", "-t", "gfm-raw_html", "--wrap=none"], input=html.encode(), capture_output=True, timeout=120)
    out = p.stdout.decode(errors="replace").replace("\xa0", " ")
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"(?m)^&nbsp;\s*$", "", out)).strip()


def one(s):
    return re.sub(r"\s+", " ", str(s)).strip() if s is not None else ""


# ---- routes: each returns ("ok", text, extension) | ("closed", why) | ("fail", why)

class Opener:
    def __init__(self, cfg, campaign):
        self.cfg = cfg
        self.pace = Pace(lambda: sum(len(under_way(campaign, command)) for command in COMMANDS))
        self.command = cfg.get("overseer_command")
        self.have_serialiser = bool(self.command) and shutil.which(self.command) is not None
        self.queues = {}   # a lock per site for the overseer, which paces the calls itself
        self.guard = threading.Lock()
        self.hold = campaign / "data" / "pages" / "HOLD"
        self.last_list = {}    # the last list an interface answered with, by address

    def gap(self, site):
        return (site or {}).get("pace", self.cfg.get("pace", 2.0))

    def closed_phrase(self, text, site):
        own = (site or {}).get("closed", [])
        for rx in own + self.cfg.get("closed", []):
            for m in re.finditer(rx, text, re.I):
                if rx in own or not re.search(self.cfg["not_yet"], text[max(0, m.start() - 60):m.start()], re.I):
                    return one(m.group(0))[:80]
        return None

    def refused_phrase(self, text):
        if len(text) < 1500:
            low = text.lower()
            for p in self.cfg.get("refused", []):
                if p in low:
                    return p
        return None

    def check(self):
        if self.hold.exists():
            raise Hold()

    def interval(self, gate):
        """The seconds the overseer waits between calls to a site, or None where it does not say."""
        try:
            with urllib.request.urlopen(self.cfg["overseer"], timeout=5) as r:
                return json.load(r)["gates"][gate]["interval_s"]
        except Exception:
            return None

    def serialiser(self, site, args, timeout, url):
        if not self.have_serialiser:
            return None, f"{self.command or 'no overseer command'} is not on PATH"
        self.check()
        gate = site["skill"].split("/")[0] if site and site.get("skill") else host_of(url)
        least = (site or {}).get("min_interval")
        now = self.interval(gate) if least else None
        if now is not None and now < least:
            raise SiteStop(f"the overseer's pace for {gate} ({now} s) is below the safe interval ({least} s)")
        with self.guard:
            lock = self.queues.setdefault(site["name"] if site else "-", threading.Lock())
        with lock:
            try:
                p = subprocess.run([self.command, *args], capture_output=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                return None, f"timed out after {timeout} s"
        br = self.cfg.get("breaker", {})
        said = p.stderr.decode(errors="replace").strip()   # stdout carries the page, whose own words may be the breaker's
        if p.returncode in br.get("exit", []) or (p.returncode and br.get("text") and br["text"] in said):
            raise SiteStop(f"the overseer does not run {gate} (exit {p.returncode}): {said[:200]}")
        return p, None

    def skill(self, row, site):
        arg = row["url"]
        if site.get("skill_arg"):
            m = re.search(site["skill_arg"], arg)
            if not m:
                return "fail", "no id in the url for the skill"
            arg = m.group(1)
        for attempt in range(3):   # no envelope means the overseer or its browser failed, not the site: wait and ask again
            p, why = self.serialiser(site, [site["skill"], arg], 2400, row["url"])
            if p is None:
                return "fail", why
            try:
                env = json.loads(p.stdout)
            except ValueError:
                env = None
            if env is not None:
                break
            log(row["id"], "skill gave no envelope, exit", p.returncode, p.stderr.decode(errors="replace").strip()[:100])
            time.sleep(60)
        else:
            return "fail", f"skill gave no envelope (exit {p.returncode})"
        fault = env.get("fault") if isinstance(env, dict) else None
        if fault:
            ftxt = one(json.dumps(fault, ensure_ascii=False) if not isinstance(fault, str) else fault)
            if site.get("gone") and re.search(site["gone"], ftxt, re.I):
                return "closed", ftxt[:100]
            return "fail", "skill fault " + ftxt[:100]
        result = env.get("result") if isinstance(env, dict) else None
        if not result:
            return "fail", "skill returned nothing"
        text = result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)
        why = self.closed_phrase(text, site)
        if why:
            return "closed", why
        if isinstance(env, dict):
            env["fetched"], env["fetched_by"] = time.strftime("%Y-%m-%d"), "skill"
        return "ok", json.dumps(env, ensure_ascii=False), "json"

    def interface(self, row, site):
        spec = site["interface"]
        m = re.search(spec["match"], row["url"])
        if not m:
            return "fail", "url does not fit the interface"
        groups = {k: urllib.parse.quote(v, safe="") for k, v in m.groupdict().items()}
        addr = fill(spec["url"], groups)
        data = json.dumps(fill(spec["send"], m.groupdict())).encode() if "send" in spec else None
        headers = dict(spec.get("headers") or {})
        cached = self.last_list.get(addr) if spec.get("list") else None
        if cached is not None:
            code, body = 200, cached
        else:
            code, body, _ = request(addr, self.pace, self.gap(site), spec.get("method", "GET"), headers, data)
            if code in spec.get("closed_status", [404, 410]):
                return "closed", f"HTTP {code} from the interface"
            if code != 200:
                return "fail", f"HTTP {code}"
        try:
            doc = json.loads(body)
        except ValueError:
            return "fail", "answer is not JSON"
        if spec.get("list"):
            self.last_list = {addr: body}
            key, want = spec["pick"]["key"], fill(spec["pick"]["value"], m.groupdict())
            doc = next((j for j in dig(doc, spec["list"]) or [] if str(j.get(key)) == want), None)
            if doc is None:
                return ("closed", "not in the interface's list") if spec.get("absent") == "closed" else ("fail", "not in the interface's list")
        if isinstance(doc, dict) and doc.get("errors"):
            return "fail", "errors: " + one(doc["errors"])[:100]
        for c in spec.get("closed_when", []):
            v = dig(doc, c["path"])
            if (c.get("empty") and not v) or (c.get("set") and v) or ("in" in c and v in c["in"]):
                return "closed", f"{c['path']} is {one(v) or 'empty'}"
        head = "\n".join(f"{k}: {one(dig(doc, p))}" for k, p in spec.get("head", {}).items() if one(dig(doc, p)))
        parts = []
        for t in spec.get("text", []):
            v = dig(doc, t["path"])
            if not v:
                continue
            if "each" in t:
                for item in v:
                    body_md = markdown(item.get(t["each"]["html"], ""))
                    parts.append((f"## {one(item.get(t['each']['label']))}\n\n" if item.get(t["each"]["label"]) else "") + body_md)
                continue
            if t.get("join") == "list":
                s = "\n".join("- " + one(x) for x in v)
            else:
                s = v if isinstance(v, str) else json.dumps(v)
                if t.get("unescape"):
                    s = html_lib.unescape(s)
                if t.get("html"):
                    s = markdown(s)
            parts.append((f"## {t['label']}\n\n" if t.get("label") else "") + s)
        text = "\n\n".join(p for p in parts if p.strip())
        if len(text) < 40:
            return "fail", "interface text is empty"
        return "ok", f"{head}\nUrl: {row['url']}\n---\n\n{text}\n", "md"

    def page(self, html, row, site, how):
        """A fetched page to Markdown, or its closed, refused or empty verdict."""
        text = markdown(html)
        why = self.closed_phrase(text, site)
        if why:
            return "closed", why
        if self.refused_phrase(text):
            return "fail", "challenge page"
        if len(text) < self.cfg.get("min_chars", 200):
            return "fail", f"empty ({len(text)} chars)"
        title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
        head = (f"Title: {one(re.sub('<[^>]+>', '', title.group(1)))}\n" if title else "") + f"Url: {row['url']}\n"
        got = self.schema(html, row)
        if got:
            return "ok", got, "md"
        for tag in ("main", "article"):
            m = re.search(rf"<{tag}\b.*?</{tag}>", html, re.S | re.I)
            part = markdown(m.group(0)) if m else ""
            if len(part) >= self.cfg.get("min_chars", 200):
                return "ok", f"{head}---\n\n{part}\n", "md"
        return "ok", f"{head}---\n\n{text}\n", "md"

    def schema(self, html, row):
        """The page's schema.org object of the type the yaml names, as head lines and a Markdown description; None where there is none."""
        spec = self.cfg.get("schema")
        if not spec:
            return None
        for blob in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S | re.I):
            try:
                doc = json.loads(blob)
            except ValueError:
                continue
            todo = [doc]
            while todo:
                d = todo.pop()
                if isinstance(d, list):
                    todo += d
                elif isinstance(d, dict):
                    t = d.get("@type")
                    if spec["type"] in (t if isinstance(t, list) else [t]):
                        desc = d.get(spec["text"])
                        desc = html_lib.unescape(desc) if isinstance(desc, str) else ""
                        desc = markdown(desc) if "<" in desc else desc
                        if len(str(desc)) < 80:
                            return None
                        head = "\n".join(f"{k}: {v}" for k, paths in spec["head"].items()
                                         if (v := " ".join(x for x in (one(dig(d, p)) for p in ([paths] if isinstance(paths, str) else paths)) if x)))
                        return f"{head}\nUrl: {row['url']}\n---\n\n{desc}\n"
                    todo += list(d.get("@graph") or [])
        return None

    def plain(self, row, site):
        code, body, _ = request(row["url"], self.pace, self.gap(site))
        if code in (404, 410):
            return "closed", f"HTTP {code} from the publisher"
        if code != 200:
            return "fail", f"HTTP {code}"
        return self.page(body.decode("utf-8", "replace"), row, site, "plain")

    def dump(self, row, site):
        p, why = self.serialiser(site, ["--dump", "-t", "30", row["url"]], 300, row["url"])
        if p is None:
            return "fail", why
        if p.returncode or not p.stdout.strip():
            return "fail", f"dump exit {p.returncode}: {p.stderr.decode(errors='replace').strip()[:80]}"
        return self.page(p.stdout.decode("utf-8", "replace"), row, site, "dump")

    def routes(self, row, site):
        """The routes this row can take, in order."""
        out = []
        for r in (site or {}).get("routes", ROUTES):
            if r == "skill" and not (site and site.get("skill")):
                continue
            if r == "interface" and not (site and site.get("interface") and re.search(site["interface"]["match"], row["url"])):
                continue
            if r == "skill" and not self.have_serialiser:
                continue
            if r == "dump" and not self.have_serialiser:
                continue
            out.append(r)
        return out

    def open(self, row, site):
        """(route, "ok", text, ext) | (route, "closed", why) | (None, "fail", note)."""
        tried = []
        for r in self.routes(row, site):
            try:
                res = getattr(self, r)(row, site)
            except Refused as e:
                res = ("fail", f"refused ({e})")
            except (SiteStop, Hold):
                raise
            except Exception as e:
                res = ("fail", f"{type(e).__name__}: {one(e)[:80]}")
            if res[0] == "ok" and r in ("plain", "dump") and " ".join(words(row["title"])) not in " ".join(words(res[1])):
                res = ("fail", "answered with a page that does not hold the listing's title")
            if res[0] != "fail":
                return (r, *res)
            tried.append(f"{r} {res[1]}")
            log(row["id"], f"{r}: {res[1]}")
        if not self.have_serialiser:
            tried.append(f"{self.command or 'no overseer command'} is not on PATH, so the skill and the dump were skipped")
        return (None, "fail", "; ".join(tried) or "no route fits the row")


# ---- the command

def load_kind(campaign):
    """(the campaign's configuration, the yaml of its kind of listing)."""
    camp = yaml.safe_load((campaign / "campaign.yaml").read_text()) or {}
    if (spec := kind_yaml(camp)) is None:
        kind = str(camp.get("kind") or "")
        sys.exit(f"{campaign / 'campaign.yaml'} has kind {kind!r}, and {FETCH / f'{kind}.yaml'} does not exist: write that file to fetch this kind of listing")
    return camp, spec


# ---- search

def value(item, spec, params):
    """What a column's spec makes of a result: a path, `{path}` pieces in a template, `$name` an entry's parameter,
    `=text` the text itself, or a list of those, the first that gives something."""
    if isinstance(spec, list):
        return next((v for v in (value(item, x, params) for x in spec) if v), "")
    if spec.startswith("="):
        return spec[1:]
    if spec.startswith("$"):
        return cell(params.get(spec[1:]))
    if "{" in spec:
        parts = [cell(dig(item, m) if dig(item, m) is not None else params.get(m)) for m in re.findall(r"\{([^}]+)\}", spec)]
        return "" if not all(parts) else re.sub(r"\{([^}]+)\}", lambda m: parts.pop(0), spec)
    v = dig(item, spec)
    if isinstance(v, list):
        v = ", ".join(cell(x) for x in v if isinstance(x, (str, int, float)))
    return cell(v) if not isinstance(v, dict) else ""


class Search:
    """One source's run: its two files and the pages its results carried."""

    def __init__(self, campaign, source, header):
        self.dir = campaign / "data" / "searches"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.base = f"{source}-{time.strftime('%Y%m%d-%H%M%S')}"
        self.cols = ["search", "key", "page", *header]
        self.out = open(self.dir / f"{self.base}.tsv", "w")
        self.rep = open(self.dir / f"{self.base}.report.tsv", "w")
        self.out.write("\t".join(self.cols) + "\n")
        self.rep.write("search\treturned\ttotal\tpages\tstopped\tearlier\n")
        self.totals = {}    # search -> the site's own count of matches, where its result gave one
        self.seen = {}      # key -> the search that returned it first
        self.earlier = {}   # search -> how many of its results an earlier search had returned

    def add(self, n, key, row, text=None, by="skill"):
        if key in self.seen:
            if self.seen[key] < n:
                self.earlier[n] = self.earlier.get(n, 0) + 1
            return
        self.seen[key] = n
        page = ""
        if text:
            safe = re.sub(r"[^A-Za-z0-9._-]+", "_", key)[:150]
            d = self.dir / f"{self.base}.pages"
            d.mkdir(exist_ok=True)
            (d / f"{safe}.md").write_text(f"fetched: {time.strftime('%Y-%m-%d')}\nfetched_by: {by}\nTitle: {row.get('title', '')}\nUrl: {row.get('url', '')}\n---\n\n{text}\n")
            page = f"searches/{self.base}.pages/{safe}.md"
        row = {**row, "search": str(n), "key": key, "page": page}
        self.out.write("\t".join(cell(row.get(c)) for c in self.cols) + "\n")
        self.out.flush()

    def report(self, n, returned, pages, stopped):
        total = self.totals.get(n)
        if total is not None and returned < total and stopped == "page budget":
            stopped = "page budget (truncated)"
        self.rep.write(f"{n}\t{returned}\t{'' if total is None else total}\t{pages}\t{stopped}\t{self.earlier.get(n, 0)}\n")
        self.rep.flush()


def made(item, spec, params, source):
    """(key, row, text) for one result by the search's spec of columns, key and text; None where the result is left out."""
    for d in spec.get("drop", []):
        if dig(item, d["path"]) == d["is"]:
            return None
    row = {c: value(item, v, params) for c, v in spec["columns"].items()}
    row["source"] = source
    if re.fullmatch(r"\d{12,13}", row.get("date_posted", "")):   # a Unix time in milliseconds
        row["date_posted"] = time.strftime("%Y-%m-%d", time.gmtime(int(row["date_posted"]) / 1000))
    if row.get("date_posted"):
        row["date_posted"] = row["date_posted"][:10] if re.match(r"\d{4}-\d\d-\d\d", row["date_posted"]) else ""
    key = value(item, spec["key"], params) or row.get("url", "")
    text = ""
    if spec.get("text"):
        t = dig(item, spec["text"]["path"])
        if isinstance(t, str) and t.strip():
            t = html_lib.unescape(t) if spec["text"].get("unescape") else t
            text = markdown(t) if spec["text"].get("html") else t.strip()
    return key, row, text


STOPS = {"end": "end", "maxPages": "page budget", "since": "older than the window"}


def search_skill(op, site, spec, n, entry, out, source):
    """A skill's search, read call by call from the cursor, up to the entry's page budget. Returns (returned, pages, stopped)."""
    budget = int(entry.get(spec["budget"]) or spec.get("default_budget", 10))
    args = {k: v for k, v in entry.items() if k != spec["budget"]}
    used = returned = fails = 0
    cursor = None
    while True:
        a = dict(args)
        a[spec["budget"]] = min(spec.get("call_pages", budget), budget - used)
        if cursor:
            a[spec["cursor"]] = cursor
        p, why = op.serialiser(site, [spec["skill"], json.dumps(a, ensure_ascii=False)], 2400, "")
        env = None
        if p is not None:
            try:
                env = json.loads(p.stdout)
            except ValueError:
                pass
        fault = env.get("fault") if env else (why or p.stderr.decode(errors="replace").strip()[-200:] or "no envelope")
        res = (env or {}).get("result") or {}
        if str(res.get(spec.get("total", "total")) or "").isdigit():
            out.totals[n] = int(res[spec.get("total", "total")])
        if fault:
            log(f"search {n}: fault {one(fault)[:150]}")
            if "nav got no page" in one(fault) and cursor and not res.get("results"):
                return returned, used, "end"   # past the end of what the site serves for one search
            fails += 1
            if fails >= op.cfg.get("stop_after", 2):
                return returned, used, "fetch failed"
            time.sleep(spec.get("retry_wait", 300))
            continue
        fails = 0
        got = res.get("results") or []
        for item in got:
            m = made(item, spec, entry, source)
            if m:
                out.add(n, m[0], m[1], m[2], "skill")
        returned += len(got)
        used += int(res.get("pages") or spec.get("call_pages", 1))
        more = env.get("hasMore", res.get("hasMore"))
        cursor = env.get("cursor") or res.get("cursor")
        log(f"search {n}: {len(got)} results, {used} of {budget} pages, {'more' if more else 'end'}")
        if spec.get("ceiling") and max(returned, int(cursor or 0)) >= spec["ceiling"]:
            return returned, used, "ceiling (truncated)"
        if not more or not cursor:
            return returned, used, STOPS.get(res.get("stopped_by"), "end")
        if used >= budget:
            return returned, used, "page budget"
        op.check()


def get_json(op, url, gap):
    code, body, _ = request(url, op.pace, gap, headers={"Accept": "application/json"})
    return code, json.loads(body) if code == 200 else None


def search_api(op, site, spec, n, entry, out, source):
    """A site's own listing API, page by page. The entry's parameters fill the address; `since` bounds a newest-first list."""
    params = {**spec.get("defaults", {}), **entry}
    budget = int(params.pop(spec.get("budget", "maxPages"), 0) or spec.get("default_budget", 5))
    since = str(params.get("since") or "")
    quoted = {k: urllib.parse.quote_plus(str(v)) for k, v in params.items()}
    returned = 0
    for page in range(1, budget + 1):
        op.check()
        try:
            code, doc = get_json(op, fill(spec["url"], {**quoted, "page": str(page), "offset": str((page - 1) * int(spec.get("page_size", 0)))}), op.gap(site))
        except Exception as e:
            log(f"search {n}: page {page}: {one(e)[:100]}")
            return returned, page - 1, "fetch failed"
        if doc is None:
            log(f"search {n}: page {page}: HTTP {code}")
            return returned, page - 1, "fetch failed"
        items = (dig(doc, spec["list"]) if spec.get("list") else doc) or []
        if not items:
            return returned, page, "end"
        new = old = 0
        for item in items:
            m = made(item, spec, entry, source)
            if not m:
                continue
            if since and m[1].get("date_posted") and m[1]["date_posted"] < since:
                old += 1
                continue
            new += m[0] not in out.seen
            out.add(n, m[0], m[1], m[2], "interface")
            returned += 1
        total = dig(doc, spec["total"]) if spec.get("total") else None
        if str(total or "").isdigit():
            out.totals[n] = int(total)
        log(f"search {n}: page {page}, {len(items)} results of {total}")
        if since and old == len(items):
            return returned, page, "older than the window"
        if total is not None and page * int(spec.get("page_size", len(items))) >= int(total):
            return returned, page, "end"
        if not new:
            return returned, page, "no new rows on a page"
    return returned, budget, "page budget"


def search_boards(op, site, spec, n, entry, out, source):
    """Each board of the platform, one request each: every listing the board holds."""
    boards = entry.get("boards") or [entry.get("board")]
    returned = pages = 0
    failed = False
    for e in boards:
        op.check()
        code = doc = None
        try:
            code, doc = get_json(op, fill(spec["url"], {"board": urllib.parse.quote(str(e), safe="")}), op.gap(site))
        except Exception as ex:
            log(f"search {n}: {e}: {one(ex)[:100]}")
            if REFUSES.search(str(ex)):   # the platform's answer to the caller, whichever board is asked for
                raise SiteStop(f"{site['name']} refused: {one(ex)[:100]}")
        pages += 1
        if doc is None:
            failed = failed or code != 404   # a board the platform does not have is nothing to read, not a failure
            log(f"search {n}: {e}: no such board (HTTP {code})")
            continue
        for item in (dig(doc, spec["list"]) if spec.get("list") else doc) or []:
            m = made(item, spec, {**entry, "board": e}, source)
            if m:
                out.add(n, m[0], m[1], m[2], "interface")
                returned += 1
    return returned, pages, "fetch failed" if failed else "end"


AGO = (("hour", 0), ("hora", 0), ("day", 1), ("dia", 1), ("día", 1), ("week", 7), ("semana", 7), ("month", 30), ("mes", 30))


def ago(text):
    """The date a relative age ("3 Days Ago", "hace 1 día") implies, today less the age; '' where the text gives none."""
    m = re.search(r"(\d+)\s*([a-zíé]+)", text.lower())
    days = next((d for w, d in AGO if m and m.group(2).startswith(w)), None)
    if days is None:
        return ""
    return time.strftime("%Y-%m-%d", time.localtime(time.time() - days * 86400 * int(m.group(1))))


def field(chunk, spec):
    """A text of the page by a regex (its first group, or the `as` expansion), tags dropped, entities read, spaces cut."""
    spec = {"re": spec} if isinstance(spec, str) else spec
    m = re.search(spec["re"], chunk, re.S)
    if not m:
        return ""
    v = m.expand(spec["as"]) if spec.get("as") else m.group(1)
    v = cell(re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", " ", v))))
    return ago(v) if spec.get("ago") else v


def fetch_page(op, site, spec, url):
    """(the page's text, or None; why not). A plain GET; where that is refused or is a challenge, the overseer command's render if the spec allows it."""
    why = ""
    try:
        code, body, _ = request(url, op.pace, op.gap(site))
        text = body.decode("utf-8", "replace")
        if code == 200 and not op.refused_phrase(re.sub(r"<[^>]+>", " ", text)[:1500]) and "Just a moment" not in text[:2000]:
            return text, ""
        why = f"HTTP {code}"
    except Refused as e:
        why = str(e)
    except Exception as e:
        return None, one(e)[:100]
    if spec.get("render") == "fallback":
        p, w = op.serialiser(site, ["--dump", "-t", "40", url], 300, url)
        text = p.stdout.decode("utf-8", "replace") if p is not None else ""
        if text.strip() and "Just a moment" not in text[:2000]:
            return text, ""
        why += "; render " + (w or "gave a challenge page")
    return None, why


def search_page(op, site, spec, n, entry, out, source):
    """A search page a visitor would use, read page by page. The spec's patterns cut each page into results (`cards`: a regex the page is
    split at, or `embedded`: JSON the page carries) and each result into fields; `columns` and `key` then read the fields."""
    params = {**spec.get("defaults", {}), **entry}
    budget = int(params.get(spec.get("budget", "maxPages")) or spec.get("default_budget", 5))
    since = str(params.get("since") or "")
    quoted = {k: urllib.parse.quote_plus(str(v)) for k, v in params.items()}
    seen_page, returned, today = set(), 0, time.strftime("%Y-%m-%d")
    for page in range(1, budget + 1):
        op.check()
        url = fill(spec["url"] + (spec.get("next", "") if page > 1 else ""), {**quoted, "page": str(page)})
        text, why = fetch_page(op, site, spec, url)
        if text is None:
            log(f"search {n}: page {page}: {why}")
            return returned, page - 1, "fetch failed"
        if spec.get("end_when") and re.search(spec["end_when"], text[:1500]):
            return returned, page, "end"
        total = pages = None
        if "embedded" in spec:
            m = re.search(spec["embedded"]["re"], text, re.S)
            try:
                doc = json.loads(m.group(1)) if m else None
            except ValueError:
                doc = None
            if doc is None:
                log(f"search {n}: page {page}: no data in the page")
                return returned, page - 1, "fetch failed"
            items = dig(doc, spec["embedded"]["list"]) or []
            total, pages = dig(doc, spec["embedded"].get("total", "_")), dig(doc, spec["embedded"].get("pages", "_"))
        else:
            chunks = re.split(spec["cards"], text)[1:]
            items = [{k: field(c, f) for k, f in spec["fields"].items()} for c in chunks]
            t = re.search(spec["total"], text) if spec.get("total") else None
            total = int(re.sub(r"\D", "", t.group(1))) if t else None
        if not items:
            return returned, page, "end"
        new = old = 0
        for item in items:
            m = made(item, spec, entry, source)
            if not m or m[0] in seen_page:
                continue
            seen_page.add(m[0])
            if since and m[1].get("date_posted") and m[1]["date_posted"] < since:
                old += 1
                continue
            new += m[0] not in out.seen
            out.add(n, m[0], m[1], m[2], "page")
            returned += 1
        if total:
            out.totals[n] = int(total)
        log(f"search {n}: page {page}, {len(items)} results" + (f" of {total}" if total else ""))
        if since and spec.get("newest_first") and old == len(items):
            return returned, page, "older than the window"
        if (pages and page >= int(pages)) or (total and spec.get("page_size") and page * int(spec["page_size"]) >= int(total)):
            return returned, page, "end"
        if not new:
            return returned, page, "no new rows on a page"
    return returned, budget, "page budget"


def windowed(spec, entry):
    """The entry with `within_days: N` (the window of posting dates, relative to today) turned into what the site's search takes:
    the site's `window` names the parameter (default `since`, a date) and, where it takes periods, the periods by their days
    (`periods: {day: 1, week: 7, month: 30}`); the smallest period that holds N days, else the date N days back."""
    if "within_days" not in entry:
        return entry
    entry = dict(entry)
    days, w = int(entry.pop("within_days")), spec.get("window") or {}
    param = w.get("param", "since")
    fits = sorted((d, name) for name, d in (w.get("periods") or {}).items() if d >= days)
    entry[param] = fits[0][1] if fits else time.strftime("%Y-%m-%d", time.localtime(time.time() - days * 86400))
    return entry


KINDS = {"skill": search_skill, "api": search_api, "boards": search_boards, "page": search_page}


def cmd_search(campaign, args):
    camp, cfg = load_kind(campaign)
    op = Opener(cfg, campaign)
    if not op.have_serialiser:
        log(f"{op.command or 'no overseer command'} is not on PATH: the skill searches are skipped")
    if args.source:
        lists = {s["name"]: len(s["searches"]) for s in camp.get("sources") or [] if s.get("name") and isinstance(s.get("searches"), list)}
        if args.source not in lists:
            sys.exit(f"no source named {args.source!r} lists searches; those that do: {', '.join(lists)}")
        if max(args.search or [1]) > lists[args.source]:
            sys.exit(f"{args.source} lists {lists[args.source]} searches, and not number {max(args.search)}")
    regcols = load(campaign)[2]
    held, stopped, shut = None, None, {}   # why no search is made any more; why one was not; a site that stopped -> why
    for src in camp.get("sources") or []:
        name, searches = src.get("name"), src.get("searches")
        if not searches or (args.source and name != args.source):
            continue
        site = next((s for s in cfg["sites"] if s.get("search") and s["name"] == (src.get("site") or name)), None)
        if not site:
            log(f"{name}: the kind's yaml defines no search for this source; skipped")
            continue
        spec = site["search"]
        if not isinstance(searches, list):
            log(f"{name}: `searches` is not a list of entries; skipped")
            continue
        bad = [c for c in spec["columns"] if c not in regcols]
        if bad:
            sys.exit(f"{name}: the yaml's columns {bad} are not columns of the registry")
        if args.dry_run:
            for n, e in enumerate(searches, 1):
                if args.search and n not in args.search:
                    continue
                print(f"{name}\t{n}\t{spec['type']}\t{json.dumps(windowed(spec, e), ensure_ascii=False)}")
            continue
        if spec["type"] == "skill" and not op.have_serialiser:
            continue
        if not (held or "").startswith("HOLD"):   # a site that stopped stops the sources searched there alone
            held = shut.get(site["name"])
        out = Search(campaign, name, [c for c in regcols if c in spec["columns"] or c == "source"])
        asked = [n for n in range(1, len(searches) + 1) if not args.search or n in args.search]
        log(f"{name}: {len(asked)} searches into {out.base}")
        print("searches file:", (out.dir / f"{out.base}.tsv").absolute(), flush=True)
        brought = lambda n: sum(first == n for first in out.seen.values())
        for n, e in enumerate(searches, 1):
            if args.search and n not in args.search:
                continue
            if held:
                out.report(n, 0, 0, "held")
                continue
            try:
                op.check()
                r, pg, why = KINDS[spec["type"]](op, site, spec, n, windowed(spec, e), out, name)
            except (SiteStop, Hold) as ex:
                held = stopped = shut[site["name"]] = str(ex) or f"HOLD: {op.hold} exists"
                log(f"{name}: search {n} stopped: {held}")
                r, pg, why = brought(n), "", "held"
            except KeyboardInterrupt:   # what it had returned is in the searches file, and its line in the report says so
                out.report(n, brought(n), "", "interrupted")
                raise
            out.report(n, r, pg, why)
            log(f"{name}: search {n}: {r} returned, {pg} pages, {why}")
            if why == "fetch failed" and spec["type"] != "boards":
                held = stopped = shut[site["name"]] = f"{name}: search {n} ended on a failed fetch, and the site's searches after it were not made"
                log(held)
    if stopped:
        args.refused.append(stopped)
        print("STOP", stopped)
        sys.exit(9 if stopped.startswith("HOLD") else 8 if "safe interval" in stopped else 3)


def cmd_open(campaign, args):
    if args.refresh and not (args.ids or args.want):
        sys.exit("--refresh needs --ids: it fetches the listings named, whether or not a page is saved")
    camp, cfg = load_kind(campaign)
    copies = republishers(camp)
    try:
        rows = Waiting(campaign, args, cfg["sites"])
    except Fault as e:
        sys.exit(str(e))
    pages = campaign / "data" / "pages"
    op = Opener(cfg, campaign)
    if not op.have_serialiser:
        log(f"{op.command or 'no overseer command'} is not on PATH: the skill and dump routes are skipped")
    have = lambda i: any(p.exists() for p in page_files(campaign, i))

    if args.dry_run:
        for g, items in rows.hosts.items():
            for r, site in items:
                print(f"{r['id']}\t{g}\t{'already saved' if not args.refresh and have(r['id']) else (op.routes(r, site) or ['none'])[0]}")
        return

    pages.mkdir(parents=True, exist_ok=True)
    writes, guard, stats = Writes(campaign, args.look), threading.Lock(), {}

    def count(group, what, n=1):
        with guard:
            s = stats.setdefault(group, {})
            s[what] = s.get(what, 0) + n

    stop = threading.Event()
    refused, over, rests = args.refused, set(args.without), {}   # why a site refused; the hosts not called again in the run; a host left alone -> until when

    def refuse(g, why):
        log(g, "refused:", why)
        refused.append(f"{g} refused: {cell(why)}")
        over.add(g)

    def work(g):
        failures = 0
        while not stop.is_set() and (item := rows.take(g)):
            r, site, drawn = item
            i, tail = r["id"], [AT_RANDOM] * drawn
            if not args.refresh and have(i):
                count(g, "already saved")
                continue
            try:
                op.check()
                res = op.open(r, site)
            except Hold:
                stop.set()
                refused.append(f"HOLD: {op.hold} exists; stopped before the next call")
                return
            except SiteStop as e:
                return refuse(g, e)
            route, kind = res[0], res[1]
            args.saw[i] = kind, res[2]
            if kind == "ok":
                text, ext = res[2], res[3]
                tmp = pages / f".{i}.{ext}.part"
                tmp.write_text(text if ext == "json" else f"fetched: {time.strftime('%Y-%m-%d')}\nfetched_by: {route}\n{text}")
                new, old = page_files(campaign, i)[::1 if ext == "md" else -1]
                old.unlink(missing_ok=True)   # a refreshed page replaces the old one whichever form it had
                tmp.replace(new)
                count(g, f"opened by {route}")
                log(i, g, "opened by", route, *tail)
            elif kind == "closed" and first_source(r["source"]) in copies:   # the copier's mark says nothing of the original
                note = f"{time.strftime('%Y-%m-%d')} closed where it was copied"
                writes.add(r, {"notes_sweep": r["notes_sweep"] + "; " + note if r["notes_sweep"] else note})
                count(g, "copy closed, not opened")
                log(i, g, "copy closed:", res[2])
            elif kind == "closed":
                if r["submission"] != "sent":
                    writes.add(r, submission("closed", str(res[2])))
                count(g, "found closed")
                log(i, g, "closed:", res[2], *tail)
            else:
                note = f"{time.strftime('%Y-%m-%d')} not opened: {res[2]}".replace("\t", " ").replace("\n", " ").replace("\r", " ")
                writes.add(r, {"notes_sweep": r["notes_sweep"] + "; " + note if r["notes_sweep"] else note})
                count(g, "not opened")
                log(i, g, "not opened:", res[2])
                if REFUSES.search(res[2]):
                    return refuse(g, res[2])
                failures += 1
                if failures < (site or cfg).get("stop_after", cfg.get("stop_after", 2)):
                    continue
                if g in rests or args.want or args.command == "check":   # the second time, or a caller waits for the answer
                    log(g, f"stopped: {failures} rows in a row were not opened")
                    over.add(g)
                    args.failed.append(g)
                else:
                    rests[g] = time.time() + REST
                    log(g, f"left alone for {REST // 60} minutes: {failures} rows in a row were not opened")
                return
            failures = 0
            rests.pop(g, None)

    ex, working = ThreadPoolExecutor(THREADS), {}
    try:
        while not stop.is_set():
            rows.again()
            for g in sorted(rows.hosts, key=lambda g: -len(rows.hosts[g])):
                if rows.hosts[g] and g not in working and g not in over and time.time() >= rests.get(g, 0):
                    working[g] = ex.submit(work, g)
            if not working and not any(rows.hosts[g] and g not in over for g in rows.hosts):
                break
            wait(working.values(), timeout=5, return_when=FIRST_COMPLETED) if working else time.sleep(5)
            writes.flush(WRITE_EVERY)
            for g in [g for g, f in working.items() if f.done()]:
                working.pop(g).result()
    except KeyboardInterrupt:
        stop.set()
        log("interrupted; finishing the rows in hand")
        writes.flush()   # the rows in hand can take longer than a machine going down waits
        ex.shutdown(wait=True, cancel_futures=True)
    finally:
        stop.set()   # after a fault too, so that the other sites' threads end with the row in hand
        ex.shutdown(wait=True)
        writes.flush()
    for g in over:
        if left := len(rows.hosts.get(g, ())):
            count(g, "host stopped, not tried", left)
    for g in sorted(stats):
        print(g + ": " + ", ".join(f"{v} {k}" for k, v in sorted(stats[g].items())))
    if not stats:
        print("no rows to open")
    for why in refused:
        print("STOP", why)
    if refused:
        sys.exit(9 if any(w.startswith("HOLD") for w in refused) else 8 if any("overseer" in w for w in refused) else 3)


def cmd_check(campaign, args):
    since, today, done = time.time(), time.strftime("%Y-%m-%d"), {}
    if bool(args.want) == bool(args.ids):
        sys.exit("check takes one listing's id, or --ids and a file of them")
    ids = args.want = [args.want] if args.want else list(dict.fromkeys(Path(args.ids).read_text().split()))
    if args.ids:
        by = {r["id"]: r for r in load(campaign)[3]}
        done = {i: "not in the registry" for i in ids if i not in by}
        for i in [i for i in ids if i in by]:
            if by[i]["submission"] == "closed" and by[i]["submission_at"].startswith(today):
                done[i] = "closed"
            elif any(p.exists() and time.strftime("%Y-%m-%d", time.localtime(p.stat().st_mtime)) == today for p in page_files(campaign, i)):
                done[i] = "open"
        args.want = [i for i in ids if i not in done]
    try:
        if args.want:
            cmd_open(campaign, args)
    except SystemExit as e:
        print("the opening stopped:", e.code)
    unseen = ("", "the opening stopped before the listing was reached")
    word = lambda i: {"ok": "open", "closed": "closed"}.get(args.saw.get(i, unseen)[0], "not opened")
    if not args.ids:
        i = ids[0]
        if args.look:
            return print(word(i) if word(i) == "open" else f"{cell(args.saw.get(i, unseen)[1])}\n{word(i)}")
        now = sql(campaign, f"SELECT submission FROM registry WHERE id = {lit(i)};")[0]
        saved = [p for p in page_files(campaign, i) if p.exists() and p.stat().st_mtime >= since - 1]
        return print("closed" if now == "closed" else "open" if saved else "not opened")
    said, today = {i: done.get(i) or word(i) for i in ids}, sum(w in ("open", "closed") for w in done.values())
    print("\n".join(f"{i}\t{w}" for i, w in said.items()))
    print(", ".join(f"{sum(w == x for w in said.values())} {x}" for x in ("open", "closed", "not opened")) + (f"; {today} of them were opened or found closed earlier today" if today else ""))


def numbers(text):
    """The numbers a list such as 3,5-7 names."""
    return {n for part in text.split(",") for a, _, b in [part.partition("-")] for n in range(int(a), int(b or a) + 1)}


COMMANDS = {"open": cmd_open, "check": cmd_check, "search": cmd_search}


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("campaign", type=Path)
    sub = ap.add_subparsers(dest="command", required=True, prog="fetch.py <campaign-directory>")
    o = sub.add_parser("open", help="open the listings waiting to be read")
    o.add_argument("--source", help="only rows whose first source is this")
    o.add_argument("--ids", help="a file of ids, one per line, in place of the waiting rows")
    o.add_argument("--without", type=lambda text: text.split(","), default=(), help="call none of these sites: linkedin,example.org")
    o.add_argument("--refresh", action="store_true", help="with --ids: fetch again where a page is saved, replacing it")
    o.add_argument("--limit", type=int, help="at most this many rows")
    o.add_argument("--dry-run", action="store_true", help="say which route each row tries first; write nothing")
    c = sub.add_parser("check", help="open one listing again and say whether it is open")
    c.add_argument("want", nargs="?", metavar="id")
    c.add_argument("--ids", help="a file of ids, one per line, in place of the one")
    c.add_argument("--look", action="store_true", help="write nothing to the registry")
    c.set_defaults(source=None, without=(), refresh=True, limit=None, dry_run=False)
    o.set_defaults(want=None, look=False)
    q = sub.add_parser("search", help="make the searches the campaign's sources list")
    q.add_argument("--source", help="only this source")
    q.add_argument("--search", type=numbers, help="only these searches of the source's list, counted from 1: 3, or 3,5-7")
    q.add_argument("--dry-run", action="store_true", help="list the searches; make none")
    args = ap.parse_args()
    args.saw, args.refused, args.failed = {}, [], []   # what opening each listing showed, what the sites that refused said, the hosts stopped for failures
    if args.dry_run:
        return COMMANDS[args.command](args.campaign, args)
    global RUNLOG
    (args.campaign / "data").mkdir(parents=True, exist_ok=True)
    RUNLOG = args.campaign / "data" / "fetch.log"
    signal.signal(signal.SIGINT, interrupt)
    signal.signal(signal.SIGTERM, interrupt)
    runlog.start(RUNLOG, " ".join(sys.argv))
    code = None
    try:
        COMMANDS[args.command](args.campaign, args)
    except SystemExit as e:
        code = e.code
    except KeyboardInterrupt:
        pass
    except BaseException as e:
        runlog.write(RUNLOG, "END", f"error: {type(e).__name__}: {e}")
        raise
    failed = [f"{len(args.failed)} hosts stopped for failures: {', '.join(args.failed[:10])}" + ", …" * (len(args.failed) > 10)] if args.failed else []
    runlog.write(RUNLOG, "END", "; ".join([*args.refused, *([ended(code)] if INTERRUPTED or not args.refused else []), *failed]))
    if INTERRUPTED:
        sys.exit(130 if INTERRUPTED == "SIGINT" else 143)
    if code:
        sys.exit(code)


if __name__ == "__main__":
    main()
