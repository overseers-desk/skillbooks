"""A program's runs on a campaign, as the log it appends to tells them: a line for each thing that happened, its date-time, the pid, a kind
and a text, tab-separated. A run opens with START and closes with END, which gives why it ended; the kinds between are the program's own.
Nothing else records a run, so whether one is alive is read from here."""
import fcntl, os, re, socket, time
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

REBOOT = "cut off by a reboot"


def boot():
    """What tells one start of the machine from the next; empty where it does not say."""
    try:
        return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except OSError:
        return ""


def write(path, kind, text):
    """One whole line appended to a log, under its lock, so that several runs can share it."""
    line = "\t".join((time.strftime("%Y-%m-%d %H:%M:%S"), str(os.getpid()), kind, " ".join(str(text).split()))) + "\n"
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.write(fd, line.encode())
    finally:
        os.close(fd)


def start(path, command):
    write(path, "START", f"host={socket.gethostname()} boot={boot()} cmd={command}")


def runs(path, program):
    """The runs a program's log holds, in the order they started: `pid`; `since` and `last`, when its first and last lines were written;
    `cmd`; `lines`, (when, kind, text) of what came between; `why` it ended; and `state`: working, ended, reboot (cut off by one), killed
    (it is gone, and its log does not say why) or elsewhere (on another host)."""
    out, open_ = [], {}
    for line in Path(path).read_text(errors="replace").split("\n") if Path(path).exists() else []:
        cells = line.split("\t", 3)
        if len(cells) < 4:
            continue
        at, pid, kind, text = datetime.fromisoformat(cells[0]), int(cells[1]), cells[2], cells[3]
        if kind == "START":
            m = re.match(r"host=(\S+)(?: boot=(\S*))? cmd=(.*)", text)
            open_[pid] = SimpleNamespace(pid=pid, since=at, last=at, host=m[1], boot=m[2], cmd=m[3], lines=[], why="", state="")
            out.append(open_[pid])
        elif pid in open_:
            r = open_[pid]
            r.last = at
            if kind == "END":
                r.why, r.state = text, "reboot" if text.startswith(REBOOT) else "ended"
                del open_[pid]
            else:
                r.lines.append((at, kind, text))
    here, now = socket.gethostname(), boot()
    for r in out:
        if not r.state:
            r.state = "elsewhere" if r.host != here else "reboot" if r.boot and r.boot != now else "working" if open_.get(r.pid) is r and running(r.pid, program) else "killed"
    return out


def running(pid, program):
    try:
        return program in Path(f"/proc/{pid}/cmdline").read_text()
    except OSError:
        return False
