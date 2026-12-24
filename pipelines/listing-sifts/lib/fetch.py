#!/usr/bin/env python3
"""Open the listings a SIFTS campaign has found and not yet read, and make the searches its sources list.

Usage: fetch.py <campaign-directory> open [--source NAME] [--ids FILE] [--refresh] [--limit N] [--dry-run]
       fetch.py <campaign-directory> check <id>
       fetch.py <campaign-directory> search [--source NAME] [--search N] [--dry-run]
`open` takes the rows waiting to be read (an empty route, an empty removed_by, submission other than closed), or the rows whose ids
--ids lists, one per line, optionally only those whose first source is NAME; --refresh, with --ids, fetches the listings again
where a page is saved and replaces it. Each row is tried by the routes of its site in resources/fetch/<kind>.yaml (kind is the
campaign configuration's `kind`), in order, until one returns the listing's text: the site's skill through the overseer command
(the yaml's `overseer_command`), the platform's own interface for programs, a plain GET of the url, the overseer command's --dump
of the url. Of a fetched page it saves the schema.org object the yaml names where the page carries one, else its <main> or
<article>, else all of it. A route that is refused, comes back empty or gives a page without the listing's title hands the row to the next. The text is saved to
<campaign>/data/pages/{id}.md (a skill's answer, as it came, to {id}.json); a row with a page saved there is skipped. A listing a
route shows closed gets submission = closed, unless it was sent; one no route opened gets a line in notes_sweep. Both go through registry.py. Progress goes to
stderr and a count per host to stdout at the end.
`check` opens one listing again, as `open --refresh` does, for whoever is about to write its submission; the last line it prints is
`open`, `closed`, or `not opened`, where no route could tell.
`search` makes each source's searches (specs/searches.md) and writes its files into data/searches/, nothing to the registry; --source
takes one source, and --search N one search of its list, so that a source searched as a visitor would is taken search by search.
--dry-run lists the searches and makes none.
A person or a session that wants a long run of either command to stop before its next call writes a file named HOLD in
<campaign>/data/pages/; the run stops and exits 9.
A run that is not a --dry-run appends to <campaign>/data/fetch.log, under a lock so that runs on one campaign each add whole lines:
tab-separated date-time, pid, START / LOG / END, and the text. START gives the host's name and the command with its arguments; LOG
repeats each progress line printed to stderr; END gives why the run ended: done, HOLD, a site stopped (for failures or for its
pace), interrupted (SIGINT or SIGTERM), or error and its message. A run is alive while its START line has no END line from that
pid and the pid exists on that host (`kill -0 PID`). To stop a run, write data/pages/HOLD (it stops before its next call, and the
file is removed by hand afterwards), or send it SIGTERM. The log is append-only and is not a state of any listing.
"""
import argparse, fcntl, html as html_lib, json, os, random, re, shutil, signal, socket, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from enter import words
from registry import held, submission

HERE = Path(__file__).resolve().parent
FETCH = HERE.parent / "resources" / "fetch"
ROUTES = ("skill", "interface", "plain", "dump")
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:130.0) Gecko/20100101 Firefox/130.0"
THREADS = 8            # hosts opened side by side, one thread each; a default, no measurement sets it
WRITE_EVERY = 50       # registry.py rewrites the whole registry for each call, so row changes go to it in groups; a default


RUNLOG = None          # <campaign>/data/fetch.log while a run that is not a dry run is under way
INTERRUPTED = None     # the name of the signal that interrupted the run


def runlog(kind, text):
    """One whole line appended to the run log, under the file's lock."""
    if RUNLOG:
        line = "\t".join((time.strftime("%Y-%m-%d %H:%M:%S"), str(os.getpid()), kind, " ".join(str(text).split()))) + "\n"
        fd = os.open(RUNLOG, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            os.write(fd, line.encode())
        finally:
            os.close(fd)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, file=sys.stderr, flush=True)
    runlog("LOG", " ".join(str(x) for x in a))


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
    if code == 9:
        return "HOLD"
    if code == 8:
        return "a site stopped: the overseer does not run it, or not at a safe pace"
    if code == 3:
        return "a site stopped for failures"
    return f"error: {code}"


def alive(campaign):
    """The pids of the `open` runs on a campaign that are alive on this host, read from its fetch.log as this file's head says."""
    runs, log = {}, Path(campaign) / "data" / "fetch.log"
    for line in log.read_text(errors="replace").split("\n") if log.exists() else []:
        cells = line.split("\t", 3)
        if len(cells) == 4 and cells[2] == "START":
            runs[cells[1]] = cells[3]
        elif len(cells) == 4 and cells[2] == "END":
            runs.pop(cells[1], None)
    out = []
    for pid, text in runs.items():
        host, _, cmd = text.partition(" cmd=")
        try:
            running = "fetch.py" in Path(f"/proc/{pid}/cmdline").read_text()
        except OSError:
            running = False
        if running and host == f"host={socket.gethostname()}" and " open" in cmd:
            out.append(int(pid))
    return out


# ---- the registry, only through registry.py

def registry(campaign, sql):
    p = subprocess.run([sys.executable, str(HERE / "registry.py"), str(campaign)], input=sql.encode(), capture_output=True)
    if p.returncode:
        sys.exit(f"registry.py: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout.decode().split("\n")


def lit(s):
    """An SQL string literal; a carriage return is written as char(13), which a text read of stdin would turn into a newline."""
    return " || char(13) || ".join("'" + part.replace("'", "''") + "'" for part in s.split("\r"))


class Writes:
    """Statements for registry.py, sent in batches; each restates the state its row had to be in."""

    def __init__(self, campaign, repository_lock=None):
        self.campaign, self.pending, self.lock, self.said, self.repository_lock = campaign, [], threading.Lock(), [], repository_lock

    def add(self, row, sets):
        where = f"id = {lit(row['id'])} AND submission = {lit(row['submission'])} AND removed_by = {lit(row['removed_by'])}"
        if "notes_sweep" in sets:
            where += f" AND notes_sweep = {lit(row['notes_sweep'])}"
        sql = "UPDATE registry SET " + ", ".join(f"{k} = {lit(v)}" for k, v in sets.items()) + f" WHERE {where};"
        with self.lock:
            self.pending.append((row["id"], sql))
            if len(self.pending) >= WRITE_EVERY:
                self.flush()

    def flush(self):
        batch, self.pending = self.pending, []
        if not batch:
            return
        with held(self.repository_lock):   # whoever pulls or commits the campaign holds it, so no write falls under a pull
            said = registry(self.campaign, "\n".join(s for _, s in batch))
        for (i, _), line in zip(batch, said):
            if not line.startswith("1 "):
                log(i, "the row changed meanwhile; nothing written for it:", line)


# ---- the rows

def load_rows(campaign, args):
    out = registry(campaign, "SELECT id, url, source, submission, removed_by, notes_sweep, title, route FROM registry;")
    rows = [dict(zip(("id", "url", "source", "submission", "removed_by", "notes_sweep", "title", "route"), line.split("\t"))) for line in out if line]
    if args.ids or args.want:
        want = args.want or [x for x in Path(args.ids).read_text().split() if x]
        by = {r["id"]: r for r in rows}
        for i in want:
            if i not in by:
                log(i, "is not in the registry")
        rows = [by[i] for i in dict.fromkeys(want) if i in by]
    else:
        rows = [r for r in rows if r["removed_by"] == "" and r["submission"] != "closed" and not r["route"].strip()]
    if args.source:
        rows = [r for r in rows if r["source"].split(",")[0].strip() == args.source]
    return rows[: args.limit] if args.limit else rows


# ---- the sites

def host_of(url):
    h = (urllib.parse.urlsplit(url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def site_of(cfg, url):
    """The site entry whose host is the url's host or a parent of it, the longest such host first."""
    h, best, size = host_of(url), None, 0
    for s in cfg["sites"]:
        for sh in s["hosts"]:
            if (h == sh or h.endswith("." + sh)) and len(sh) > size:
                best, size = s, len(sh)
    return best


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
    """One request at a time to a host, a gap after each."""

    def __init__(self, default):
        self.default, self.locks, self.guard = default, {}, threading.Lock()

    def lock(self, host):
        with self.guard:
            return self.locks.setdefault(host, threading.Lock())

    def get(self, host, gap, do):
        with self.lock(host):
            try:
                return do()
            finally:
                time.sleep(gap * random.uniform(0.9, 1.3))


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
    def __init__(self, cfg):
        self.cfg = cfg
        self.pace = Pace(cfg.get("pace", 2.0))
        self.command = cfg.get("overseer_command")
        self.have_serialiser = bool(self.command) and shutil.which(self.command) is not None
        self.queues = {}   # a lock per site for the overseer, which paces the calls itself
        self.guard = threading.Lock()
        self.hold = None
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
    kind = str(camp.get("kind") or "")
    path = FETCH / f"{kind}.yaml"
    if not re.fullmatch(r"[\w-]+", kind) or not path.exists():
        sys.exit(f"{campaign / 'campaign.yaml'} has kind {kind!r}, and {path} does not exist: write that file to fetch this kind of listing")
    return camp, yaml.safe_load(path.read_text())


# ---- search

def clean(v):
    return re.sub(r"[\t\r\n]+", " ", "" if v is None else str(v)).strip()


def value(item, spec, params):
    """What a column's spec makes of a result: a path, `{path}` pieces in a template, `$name` an entry's parameter,
    `=text` the text itself, or a list of those, the first that gives something."""
    if isinstance(spec, list):
        return next((v for v in (value(item, x, params) for x in spec) if v), "")
    if spec.startswith("="):
        return spec[1:]
    if spec.startswith("$"):
        return clean(params.get(spec[1:]))
    if "{" in spec:
        parts = [clean(dig(item, m) if dig(item, m) is not None else params.get(m)) for m in re.findall(r"\{([^}]+)\}", spec)]
        return "" if not all(parts) else re.sub(r"\{([^}]+)\}", lambda m: parts.pop(0), spec)
    v = dig(item, spec)
    if isinstance(v, list):
        v = ", ".join(clean(x) for x in v if isinstance(x, (str, int, float)))
    return clean(v) if not isinstance(v, dict) else ""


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
        self.out.write("\t".join(clean(row.get(c)) for c in self.cols) + "\n")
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
            code, doc = get_json(op, fill(spec["url"], {**quoted, "page": str(page)}), op.gap(site))
        except Exception as e:
            log(f"search {n}: page {page}: {one(e)[:100]}")
            return returned, page - 1, "fetch failed"
        if doc is None:
            log(f"search {n}: page {page}: HTTP {code}")
            return returned, page - 1, "fetch failed"
        items = dig(doc, spec["list"]) or []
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
    v = clean(re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", " ", v))))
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
    op = Opener(cfg)
    op.hold = campaign / "data" / "pages" / "HOLD"
    if not op.have_serialiser:
        log(f"{op.command or 'no overseer command'} is not on PATH: the skill searches are skipped")
    regcols = (campaign / "registry.tsv").open().readline().rstrip("\n").split("\t")
    held = stopped = None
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
                if args.search and n != args.search:
                    continue
                print(f"{name}\t{n}\t{spec['type']}\t{json.dumps(windowed(spec, e), ensure_ascii=False)}")
            continue
        if spec["type"] == "skill" and not op.have_serialiser:
            continue
        if held and not held.startswith("HOLD"):   # a site that stopped stops its own source alone
            held = None
        out = Search(campaign, name, [c for c in regcols if c in spec["columns"] or c == "source"])
        log(f"{name}: {len(searches)} searches into {out.base}")
        for n, e in enumerate(searches, 1):
            if args.search and n != args.search:
                continue
            if held:
                out.report(n, 0, 0, "held")
                continue
            try:
                op.check()
                r, pg, why = KINDS[spec["type"]](op, site, spec, n, windowed(spec, e), out, name)
            except (SiteStop, Hold) as ex:
                held = stopped = str(ex) or f"HOLD: {op.hold} exists"
                log(f"{name}: search {n} stopped: {held}")
                r, pg, why = 0, 0, "held"
            out.report(n, r, pg, why)
            log(f"{name}: search {n}: {r} returned, {pg} pages, {why}")
    if stopped:
        print("STOP", stopped)
        sys.exit(9 if stopped.startswith("HOLD") else 8 if "safe interval" in stopped else 3)


def cmd_open(campaign, args):
    if args.refresh and not (args.ids or args.want):
        sys.exit("--refresh needs --ids: it fetches the listings named, whether or not a page is saved")
    camp, cfg = load_kind(campaign)
    copies = {s["name"] for s in camp.get("sources") or [] if s.get("republishes")}
    rows = load_rows(campaign, args)
    pages = campaign / "data" / "pages"
    op = Opener(cfg)
    if not op.have_serialiser:
        log(f"{op.command or 'no overseer command'} is not on PATH: the skill and dump routes are skipped")
    stats = {}

    def count(group, what):
        with stats_lock:
            s = stats.setdefault(group, {})
            s[what] = s.get(what, 0) + 1

    stats_lock = threading.Lock()
    groups = {}
    for r in rows:
        site = site_of(cfg, r["url"])
        groups.setdefault(site["name"] if site else host_of(r["url"]) or "(no host)", []).append((r, site))

    if args.dry_run:
        for g, items in sorted(groups.items()):
            for r, site in items:
                done = not args.refresh and any((pages / f"{r['id']}.{e}").exists() for e in ("md", "json"))
                first = (op.routes(r, site) or ["none"])[0]
                print(f"{r['id']}\t{g}\t{'already saved' if done else first}")
        return

    pages.mkdir(parents=True, exist_ok=True)
    writes = Writes(campaign, (camp.get("repository") or {}).get("lock"))
    stop = threading.Event()
    reasons = []
    op.hold = pages / "HOLD"

    def work(g, items):
        failures = 0
        for r, site in items:
            if stop.is_set():
                return
            i = r["id"]
            if not args.refresh and any((pages / f"{i}.{e}").exists() for e in ("md", "json")):
                count(g, "already saved")
                continue
            if failures >= (site or cfg).get("stop_after", cfg.get("stop_after", 2)):
                count(g, "host stopped, not tried")
                continue
            try:
                op.check()
                res = op.open(r, site)
            except Hold:
                stop.set()
                reasons.append(f"HOLD: {op.hold} exists; stopped before the next call")
                return
            except SiteStop as e:
                reasons.append(f"{g} stopped: {e}")
                log(g, "stopped:", e)
                failures = 99
                count(g, "host stopped, not tried")
                continue
            route, kind = res[0], res[1]
            if kind == "ok":
                text, ext = res[2], res[3]
                tmp = pages / f".{i}.{ext}.part"
                tmp.write_text(text if ext == "json" else f"fetched: {time.strftime('%Y-%m-%d')}\nfetched_by: {route}\n{text}")
                (pages / f"{i}.{'json' if ext == 'md' else 'md'}").unlink(missing_ok=True)   # a refreshed page replaces the old one whichever form it had
                tmp.replace(pages / f"{i}.{ext}")
                failures = 0
                count(g, f"opened by {route}")
                log(i, g, "opened by", route)
            elif kind == "closed" and r["source"].split(",")[0].strip() in copies:   # the copier's mark says nothing of the original
                note = f"{time.strftime('%Y-%m-%d')} closed where it was copied"
                writes.add(r, {"notes_sweep": r["notes_sweep"] + "; " + note if r["notes_sweep"] else note})
                failures = 0
                count(g, "copy closed, not opened")
                log(i, g, "copy closed:", res[2])
            elif kind == "closed":
                if r["submission"] != "sent":
                    writes.add(r, submission("closed", str(res[2])))
                failures = 0
                count(g, "found closed")
                log(i, g, "closed:", res[2])
            else:
                note = f"{time.strftime('%Y-%m-%d')} not opened: {res[2]}".replace("\t", " ").replace("\n", " ").replace("\r", " ")
                writes.add(r, {"notes_sweep": r["notes_sweep"] + "; " + note if r["notes_sweep"] else note})
                failures += 1
                count(g, "not opened")
                log(i, g, "not opened:", res[2])

    ex = ThreadPoolExecutor(THREADS)
    futures = [ex.submit(work, g, items) for g, items in sorted(groups.items(), key=lambda kv: -len(kv[1]))]
    try:
        for f in futures:
            f.result()
    except KeyboardInterrupt:
        stop.set()
        log("interrupted; finishing the rows in hand")
        ex.shutdown(wait=True, cancel_futures=True)
    finally:
        ex.shutdown(wait=True)
        with writes.lock:
            writes.flush()
    for g in sorted(stats):
        print(g + ": " + ", ".join(f"{v} {k}" for k, v in sorted(stats[g].items())))
    if not stats:
        print("no rows to open")
    for why in reasons:
        print("STOP", why)
    if reasons:
        sys.exit(9 if any(w.startswith("HOLD") for w in reasons) else 8 if any("overseer" in w for w in reasons) else 3)


def cmd_check(campaign, args):
    since, i = time.time(), args.want[0]
    try:
        cmd_open(campaign, args)
    except SystemExit as e:
        print("the opening stopped:", e.code)
    now = registry(campaign, f"SELECT submission FROM registry WHERE id = {lit(i)};")[0]
    saved = [p for e in ("md", "json") if (p := campaign / "data" / "pages" / f"{i}.{e}").exists() and p.stat().st_mtime >= since - 1]
    print("closed" if now == "closed" else "open" if saved else "not opened")


COMMANDS = {"open": cmd_open, "check": cmd_check, "search": cmd_search}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("campaign", type=Path)
    sub = ap.add_subparsers(dest="command", required=True)
    o = sub.add_parser("open", help="open the listings waiting to be read")
    o.add_argument("--source", help="only rows whose first source is this")
    o.add_argument("--ids", help="a file of ids, one per line, in place of the waiting rows")
    o.add_argument("--refresh", action="store_true", help="with --ids: fetch again where a page is saved, replacing it")
    o.add_argument("--limit", type=int, help="at most this many rows")
    o.add_argument("--dry-run", action="store_true", help="say which route each row tries first; write nothing")
    c = sub.add_parser("check", help="open one listing again and say whether it is open")
    c.add_argument("want", nargs=1, metavar="id")
    c.set_defaults(source=None, ids=None, refresh=True, limit=None, dry_run=False)
    o.set_defaults(want=None)
    q = sub.add_parser("search", help="make the searches the campaign's sources list")
    q.add_argument("--source", help="only this source")
    q.add_argument("--search", type=int, help="only this search of the source's list, counted from 1")
    q.add_argument("--dry-run", action="store_true", help="list the searches; make none")
    args = ap.parse_args()
    if args.dry_run:
        return COMMANDS[args.command](args.campaign, args)
    global RUNLOG
    (args.campaign / "data").mkdir(parents=True, exist_ok=True)
    RUNLOG = args.campaign / "data" / "fetch.log"
    signal.signal(signal.SIGINT, interrupt)
    signal.signal(signal.SIGTERM, interrupt)
    runlog("START", f"host={socket.gethostname()} cmd={' '.join(sys.argv)}")
    code = None
    try:
        COMMANDS[args.command](args.campaign, args)
    except SystemExit as e:
        code = e.code
    except KeyboardInterrupt:
        pass
    except BaseException as e:
        runlog("END", f"error: {type(e).__name__}: {e}")
        raise
    runlog("END", ended(code))
    if INTERRUPTED:
        sys.exit(130 if INTERRUPTED == "SIGINT" else 143)
    if code:
        sys.exit(code)


if __name__ == "__main__":
    main()
