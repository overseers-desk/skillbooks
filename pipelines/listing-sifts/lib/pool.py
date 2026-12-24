"""Call an agent on each of a job's batch files, several at once, and wait out a usage limit."""
import json, os, re, shutil, signal, subprocess, time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TOOLS = {"reader": [], "researcher": ["WebSearch", "WebFetch"]}   # beside Write; any other job reads the files its batch names
LONGEST = 30 * 60        # an agent still at its batch after this long is ended; a default, nothing measured sets it
NO_NUMBER = "stopped: its number at once is 0"
BREAK = (4, 15 * 60)     # this many calls failing within this many seconds stop the work: at a limit no reset names, every call fails at once

# The usage-limit wording follows coachman's (_credit_wait_secs and _usage_window_marker in questlog's coachman), with an optional date before the reset's time.
RESET = re.compile(r"(?:resets|reinicia|restablece)\s+(?:([A-Z][a-z]{2}) (\d{1,2}),?\s+(?:at\s+)?)?(\d{1,2}(?::\d{2})?\s*[ap]\.?\s*m\.?|\d{1,2}:\d{2}(?::\d{2})?)", re.I)
WINDOW = re.compile(r"usage limit|session limit|weekly limit|monthly limit|spend limit|fast limit|hour limit|límite de", re.I)


def reset_secs(text):
    """Seconds until the reset a limit message states, two minutes over; None where it states none that reads."""
    m = RESET.search(text)
    if not m:
        return None
    t = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?(?::\d{2})?([ap]m)?", re.sub(r"[.\s]", "", m.group(3).lower()))
    zone = re.search(r"\(([^)]+)\)", text)
    try:
        now = datetime.now(ZoneInfo(zone.group(1))) if zone else datetime.now().astimezone()
    except (KeyError, ValueError):
        return None
    if not t:
        return None
    h, minute = int(t.group(1)), int(t.group(2) or 0)
    if t.group(3):
        h = h % 12 + (12 if t.group(3) == "pm" else 0)
    if h > 23 or minute > 59:
        return None
    at = now.replace(hour=h, minute=minute, second=0, microsecond=0)
    if m.group(1):
        try:
            at = at.replace(month=datetime.strptime(m.group(1), "%b").month, day=int(m.group(2)))
        except ValueError:
            return None
        if at < now - timedelta(days=1):  # a date in January, read in December
            at = at.replace(year=at.year + 1)
    else:
        at += timedelta(days=1) if at <= now else timedelta()
    return max(60, int((at - now).total_seconds()) + 120)


def limit(call):
    """What an agent's process said of the account, from the file its output went to: ("wait", seconds), ("halt", why), or None."""
    text = call.read_text(errors="replace") if call.exists() else ""
    try:
        d = json.loads(text)
    except ValueError:
        d = {}
    if d.get("terminal_reason") == "api_error" and str(d.get("api_error_status")) in ("401", "403"):
        return "halt", f"the account was refused (HTTP {d.get('api_error_status')})"
    said = str(d.get("result", "")) if d else text
    secs = reset_secs(said)
    if secs and re.search(r"limit|límite", said, re.I):
        return "wait", secs
    if WINDOW.search(said):
        return "halt", "a usage limit with no reset time that reads: " + " ".join(said.split())[:300]
    return None


def command(job, model):
    """The agent's command for one batch. The batch goes in whole on its input; the folder it runs in is the one place it may write."""
    tools = TOOLS.get(job, ["Read"])
    return [shutil.which("claude") or "claude", "-p", "--safe-mode", "--strict-mcp-config", "--permission-mode", "acceptEdits", "--model", model,
            "--tools", ",".join(["Write", *tools]), *(["--allowedTools", ",".join(tools)] if tools else []), "--output-format", "json"]


def end(p):
    try:
        os.killpg(p.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass


def run(job, batches, at_once, stop, say):
    """Call an agent on each batch, [(input file, model)], at most at_once() at a time, and return (the result files that came back,
    why the work is to stop or None). A batch whose agent fails or meets a usage limit has no result file: its listings stay as they
    were. A limit with a stated reset is waited out, and the batches not yet called are called after it."""
    todo, running, back, failed, paused_until, halted = list(batches), {}, [], [], 0.0, None
    env = dict(os.environ, CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS="1")
    while (todo or running) and not halted:
        if stop.is_set():
            halted = "stopped"
            break
        for path, (p, since, model) in list(running.items()):
            if p.poll() is None:
                if time.time() - since > LONGEST:
                    end(p)
                continue
            del running[path]
            call, result = path.with_suffix(".call"), path.with_suffix(".jsonl")
            why = limit(call)
            if why and why[0] == "wait":
                paused_until = max(paused_until, time.time() + why[1])
                say(f"{job}: usage limit, waiting until {datetime.fromtimestamp(paused_until):%Y-%m-%d %H:%M}")
                todo.append((path, model))
            elif why:
                halted = why[1]
            elif result.exists() and result.stat().st_size:
                back.append(result)
            else:
                failed.append(time.time())
                say(f"{job}: {path.name} came back with no result ({call.name} holds what its agent said)")
                if len([t for t in failed if t > time.time() - BREAK[1]]) >= BREAK[0]:
                    halted = f"{BREAK[0]} calls failed within {BREAK[1] // 60} minutes"
        while todo and not halted and len(running) < at_once() and time.time() >= paused_until:
            path, model = todo.pop(0)
            path.with_suffix(".jsonl").unlink(missing_ok=True)
            with path.open() as batch, path.with_suffix(".call").open("w") as out:
                p = subprocess.Popen(command(job, model), cwd=path.parent, env=env, stdin=batch, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
            running[path] = (p, time.time(), model)
        if todo and not running and at_once() < 1:
            halted = NO_NUMBER
        stop.wait(2)
    for p, _, _ in running.values():   # stopped with agents at work: they finish where the number went to 0, and are ended otherwise
        if halted == NO_NUMBER:
            p.wait()
        else:
            end(p)
    back += [r for path in running if (r := path.with_suffix(".jsonl")).exists() and r.stat().st_size and r not in back]
    return back, halted
