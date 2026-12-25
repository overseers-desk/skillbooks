"""The runs of transition.py on a campaign, as their log tells them: how each stands, and what one call does to another."""
import hashlib, os, re, shutil, signal, subprocess, sys, time
from datetime import datetime, timedelta
from pathlib import Path

import runlog
from transitions import NAMES, STOP, UNATTENDED

ACCOUNT = ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL")   # what tells the claude command whose account it spends
ENVIRONMENT = ("PATH", *ACCOUNT, "CLAUDE_CODE_SESSION_ID", "SSH_AUTH_SOCK")   # what a detached run takes from the session: its programs, its account, who started it, and the key a push needs
HOUR = 3600


def all_of(directory):
    return runlog.runs(Path(directory) / "data" / "transition.log", "transition.py")


def names_of(cmd):
    """The states a run works, from its command."""
    words = cmd.split()
    return [w for w in words if w in NAMES] or list(UNATTENDED) * ("--auto" in words)


def paces(r):
    """What a run has finished, each with how much of it in an hour, over its last hour, and how long a batch of it took."""
    out = {}
    for at, kind, text in r.lines:
        if kind == "DONE" and (m := re.match(r"(\S+) (\d+)(?: in ([\d.]+) min)?", text)):
            out.setdefault(m[1], []).append((at, int(m[2]), float(m[3] or 0)))
    now = datetime.now() if r.state == "working" else r.last
    span = max(min((now - r.since).total_seconds(), HOUR), 60)
    said = []
    for what, all_ in out.items():
        rate = sum(n for at, n, _ in all_ if (now - at).total_seconds() <= span) * HOUR / span
        took = [m for *_, m in all_ if m]
        said.append(f"{what} {sum(n for _, n, _ in all_):,} ({rate:.0f} an hour" + (f", {sum(took) / len(took):.1f} min a batch)" if took else ")"))
    return ", ".join(said) or "nothing finished"


def standing(r):
    """How a run stands, in a few lines."""
    named = next((text for _, kind, text in r.lines if kind == "UNIT"), "")
    what = " ".join(names_of(r.cmd)) + " (pages only)" * ("--open-only" in r.cmd)
    head = {"working": f"working since {r.since:%d %b %H:%M}, pid {r.pid}", "ended": f"ended {r.last:%d %b %H:%M}", "reboot": f"{runlog.REBOOT}, last heard {r.last:%d %b %H:%M}",
            "killed": f"killed, last heard {r.last:%d %b %H:%M}" + (f"; `journalctl --user -u {named}` may say by what" if named else ""), "elsewhere": f"on {r.host}, last heard {r.last:%d %b %H:%M}"}[r.state]
    lines = [f"{what}: {head}" + (f": {r.why}" if r.state == "ended" else "") + (f" [{named}]" if named else ""), f"  {paces(r)}"]
    if r.state == "ended":
        lines += [f"  {text}" for _, kind, text in r.lines if kind == "REPORT" and not text.startswith("did: ")]
    elif said := [(at, text) for at, kind, text in r.lines if kind == "LOG"]:
        lines.append(f"  last said, {said[-1][0]:%H:%M}: {said[-1][1][:200]}")
    return "\n".join(lines)


def under_way(directory, names):
    """The runs under way on a campaign that work one of the names, or any where none is given."""
    return [r for r in all_of(directory) if r.state == "working" and (not names or set(names) & set(names_of(r.cmd)))]


def let_end(directory, names):
    """Tell the runs under way to start nothing new."""
    for r in (found := under_way(directory, names)):
        os.kill(r.pid, signal.SIGUSR1)
        print(f"told: {' '.join(names_of(r.cmd))}, pid {r.pid}, starts nothing new and ends when what is running has ended; --wait returns then")
    if not found:
        print("no such run is under way")


def wait(directory, names):
    """Return when one of the runs under way ends, or when an hour has passed with nothing finished by any, and print how it stands."""
    mine, began = {(r.pid, r.since) for r in under_way(directory, names)}, datetime.now()
    if not mine:
        return print("no such run is under way\n" + "\n".join(standing(r) for r in all_of(directory)[-1:]))
    while True:
        now = [r for r in all_of(directory) if (r.pid, r.since) in mine]
        ended = [r for r in now if r.state != "working"]
        heard = max([began] + [at for r in now for at, kind, _ in r.lines if kind == "DONE"])
        if ended or datetime.now() - heard > timedelta(hours=1):
            return print("\n".join(standing(r) for r in ended or now) + ("" if ended else "\nnothing was finished for an hour"))
        time.sleep(5)


def detach(run, names, args):
    """Start this command as a user service, with what it needs of the session's environment, and return once it has begun."""
    if not shutil.which("systemd-run"):
        sys.exit("--detach needs systemd-run, which is not on PATH")
    if subprocess.run(["loginctl", "show-user", str(os.getuid()), "--property=Linger", "--value"], capture_output=True, text=True).stdout.strip() != "yes":
        sys.exit("a logout would end the run, since the user's services end with the session: `loginctl enable-linger` keeps them, once for good")
    if busy := [r for r in under_way(run.directory, names or UNATTENDED) if ("--open-only" in r.cmd) == run.open_only]:
        sys.exit(f"{' '.join(names_of(busy[0].cmd))} is being worked by pid {busy[0].pid}, since {busy[0].since:%d %b %H:%M}")
    # the campaign's folder in the name, with what tells it from another of the same name
    slug = re.sub(r"[^A-Za-z0-9]+", "-", run.directory.name) + "-" + hashlib.sha256(str(run.directory).encode()).hexdigest()[:4]
    name = "-".join(["sifts", slug, *(["open"] if run.open_only else names or ["auto"])])
    began = datetime.now().replace(microsecond=0)
    made = subprocess.run(["systemd-run", "--user", "--quiet", "--collect", f"--unit={name}", f"--working-directory={os.getcwd()}", "--property=KillMode=mixed",
                           f"--property=TimeoutStopSec={STOP + 60}", *(f"--setenv={k}" for k in ENVIRONMENT if os.environ.get(k)),
                           *(f"--property=UnsetEnvironment={k}" for k in ACCOUNT if not os.environ.get(k)),   # the user manager may hold another account's
                           sys.executable, str(Path(sys.argv[0]).resolve()), *args], capture_output=True, text=True)
    if made.returncode:
        sys.exit(f"not started: {made.stderr.strip()}")
    for _ in range(60):
        if mine := [r for r in all_of(run.directory) if r.since >= began and any(kind == "UNIT" and text == name for _, kind, text in r.lines)]:
            return print(f"{standing(mine[-1])}\n`transition.py {run.directory.name}` shows it, --wait returns when it ends, --until now lets it end, and `systemctl --user stop {name}` cuts it off")
        time.sleep(0.5)
    sys.exit(f"{name} was started and has not begun; `journalctl --user -u {name}` says why")


def unit():
    """The name of the user service this process is the run of; empty where it is none."""
    try:
        m = re.search(r"/(sifts-[^/]+)\.service", Path("/proc/self/cgroup").read_text())
    except OSError:
        return ""
    return m[1] if m else ""


def going_down():
    """Whether the machine is being shut down."""
    try:
        return subprocess.run(["systemctl", "is-system-running"], capture_output=True, text=True, timeout=5).stdout.strip() == "stopping"
    except (OSError, subprocess.TimeoutExpired):
        return False
