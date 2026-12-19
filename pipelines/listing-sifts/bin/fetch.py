#!/usr/bin/env python3
"""Open the listings a SIFTS campaign has found and not yet read, saving each one's text.

Usage: fetch.py <campaign-directory> open [--source NAME] [--ids FILE] [--limit N] [--dry-run]
`open` takes the rows waiting to be read (no listings/{id}.md, an empty removed_by, alive other than no), or the rows whose ids
--ids lists, one per line, optionally only those whose first source is NAME. Each row is tried by the routes of its site in
resources/fetch/<kind>.yaml (kind is the campaign configuration's `kind`), in order, until one returns the listing's text: the
site's skill through the overseer command the yaml names, the platform's own interface for programs, a plain GET of the url, the
overseer command's --dump of the url. Of a fetched page it saves the schema.org object the yaml names where the page carries one,
else its <main> or <article>, else all of it. A route that is refused
or comes back empty hands the row to the next. The text is saved to <campaign>/data/pages/{id}.md (a skill's answer, as it came,
to {id}.json); a row with a page saved there is skipped. A listing a route shows closed gets alive = no; one no route opened gets
a line in notes_sweep. Both go through registry.py. Progress goes to stderr and a count per host to stdout at the end.
"""
import argparse, html as html_lib, json, random, re, shutil, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
FETCH = HERE.parent / "resources" / "fetch"
ROUTES = ("skill", "interface", "plain", "dump")
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:130.0) Gecko/20100101 Firefox/130.0"
THREADS = 8
WRITE_EVERY = 50


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, file=sys.stderr, flush=True)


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

    def __init__(self, campaign):
        self.campaign, self.pending, self.lock, self.said = campaign, [], threading.Lock(), []

    def add(self, row, sets):
        where = f"id = {lit(row['id'])} AND alive = {lit(row['alive'])} AND removed_by = {lit(row['removed_by'])}"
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
        said = registry(self.campaign, "\n".join(s for _, s in batch))
        for (i, _), line in zip(batch, said):
            if not line.startswith("1 "):
                log(i, "the row changed meanwhile; nothing written for it:", line)


# ---- the rows

def load_rows(campaign, args):
    out = registry(campaign, "SELECT id, url, source, alive, removed_by, notes_sweep FROM registry;")
    rows = [dict(zip(("id", "url", "source", "alive", "removed_by", "notes_sweep"), line.split("\t"))) for line in out if line]
    if args.ids:
        want = [x for x in Path(args.ids).read_text().split() if x]
        by = {r["id"]: r for r in rows}
        for i in want:
            if i not in by:
                log(i, "is not in the registry")
        rows = [by[i] for i in dict.fromkeys(want) if i in by]
    else:
        rows = [r for r in rows if r["removed_by"] == "" and r["alive"] != "no" and not (campaign / "listings" / f"{r['id']}.md").exists()]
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
    """A site must not be called again in this run: the overseer slows it, or the skill's breaker holds it."""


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
        self.queues = {}   # a lock per site for the serialiser, which paces the calls itself
        self.guard = threading.Lock()
        self.hold = None
        self.board = {}    # the last list an interface answered with, by address

    def gap(self, site):
        return (site or {}).get("pace", self.cfg.get("pace", 2.0))

    def closed_phrase(self, text, site):
        for rx in (site or {}).get("closed", []) + self.cfg.get("closed", []):
            m = re.search(rx, text, re.I)
            if m:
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
        if p.returncode in br.get("exit", []) or (br.get("text") and br["text"] in p.stdout.decode(errors="replace") + p.stderr.decode(errors="replace")):
            raise SiteStop(f"the skill's breaker holds {gate} (exit {p.returncode})")
        return p, None

    def skill(self, row, site):
        arg = row["url"]
        if site.get("skill_arg"):
            m = re.search(site["skill_arg"], arg)
            if not m:
                return "fail", "no id in the url for the skill"
            arg = m.group(1)
        for attempt in range(3):   # no envelope means the serialiser or its browser failed, not the site: wait and ask again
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
            env["fetched"] = time.strftime("%Y-%m-%d")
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
        cached = self.board.get(addr) if spec.get("list") else None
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
            self.board = {addr: body}
            key, want = spec["pick"]["key"], fill(spec["pick"]["value"], m.groupdict())
            doc = next((j for j in dig(doc, spec["list"]) or [] if str(j.get(key)) == want), None)
            if doc is None:
                return ("closed", "not in the board's list") if spec.get("absent") == "closed" else ("fail", "not in the board's list")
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
            if res[0] != "fail":
                return (r, *res)
            tried.append(f"{r} {res[1]}")
            log(row["id"], f"{r}: {res[1]}")
        if not self.have_serialiser:
            tried.append(f"{self.command or 'no overseer command'} is not on PATH, so the skill and the dump were skipped")
        return (None, "fail", "; ".join(tried) or "no route fits the row")


# ---- the command

def cmd_open(campaign, args):
    kind = str((yaml.safe_load((campaign / "campaign.yaml").read_text()) or {}).get("kind") or "")
    path = FETCH / f"{kind}.yaml"
    if not re.fullmatch(r"[\w-]+", kind) or not path.exists():
        sys.exit(f"{campaign / 'campaign.yaml'} has kind {kind!r}, and {path} does not exist: write that file to fetch this kind of listing")
    cfg = yaml.safe_load(path.read_text())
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
                done = any((pages / f"{r['id']}.{e}").exists() for e in ("md", "json"))
                first = (op.routes(r, site) or ["none"])[0]
                print(f"{r['id']}\t{g}\t{'already saved' if done else first}")
        return

    pages.mkdir(parents=True, exist_ok=True)
    writes = Writes(campaign)
    stop = threading.Event()
    reasons = []
    op.hold = pages / "HOLD"

    def work(g, items):
        failures = 0
        for r, site in items:
            if stop.is_set():
                return
            i = r["id"]
            if any((pages / f"{i}.{e}").exists() for e in ("md", "json")):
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
                tmp.write_text(text if ext == "json" else f"fetched: {time.strftime('%Y-%m-%d')}\n{text}")
                tmp.replace(pages / f"{i}.{ext}")
                failures = 0
                count(g, f"opened by {route}")
                log(i, g, "opened by", route)
            elif kind == "closed":
                writes.add(r, {"alive": "no"})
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


COMMANDS = {"open": cmd_open}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("campaign", type=Path)
    sub = ap.add_subparsers(dest="command", required=True)
    o = sub.add_parser("open", help="open the listings waiting to be read")
    o.add_argument("--source", help="only rows whose first source is this")
    o.add_argument("--ids", help="a file of ids, one per line, in place of the waiting rows")
    o.add_argument("--limit", type=int, help="at most this many rows")
    o.add_argument("--dry-run", action="store_true", help="say which route each row tries first; write nothing")
    args = ap.parse_args()
    COMMANDS[args.command](args.campaign, args)


if __name__ == "__main__":
    main()
