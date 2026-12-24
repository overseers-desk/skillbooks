from pathlib import Path
import re
B = Path("/var/local/aesop/sifts-pay-by-program-2026-12-23/run/career/published-jobs.sifts/data/batches")
def split(f):
    t = f.read_text().rsplit("\nWrite your result to", 1)[0]
    head, body = t.split("## The listings\n\n", 1)
    items = re.split(r"(?=^### J\d+$)", body, flags=re.M)
    return head, [re.match(r"### (J\d+)", x)[1] for x in items if x.strip()], sorted(x.strip() for x in items if x.strip())
f = [next(B.glob(g)) for g in ("fit-judge-*.md", "try-prompt-*.md", "try-new-*.md")]
a, b, c = map(split, f)
print("same head", a[0] == b[0] == c[0], "| same listings", a[2] == b[2] == c[2], "| orders differ", a[1] != b[1] != c[1])
