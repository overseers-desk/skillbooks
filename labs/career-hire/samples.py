#!/usr/bin/env python3
"""Sample CVs for the owner to read: each a PDF whose first page describes the job and whose other pages are the CV. They are not sent to employers.

Usage: samples.py <campaign folder> <out folder> <cv.pdf>...

The campaign folder is a SIFTS one. A CV's PDF stands in a folder whose name begins with the listing's id, with its Markdown beside it.
The first page gives what the campaign's registry holds of the listing (link, place, stars, chance, value, unmet requirements, the
reasoning of Fit) and the versions the CV's last comment names. A sample is named by the id, the publisher, the title, the stars and the chance.

The samples go to the owner's cloud folder under the day they were made: rclone copy <out folder> "<remote>:<folder>/for-owner/<yyyy-mm-dd>".
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

import pikepdf, yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipelines/listing-sifts/bin"))
import shortlist

COVER = '''#set page(paper: "a4", margin: 2cm)
#set text(size: 10pt)
#let m = json("m.json")
#text(size: 14pt, strong(m.heading))

#table(columns: (auto, 1fr), stroke: none, ..m.facts.map(f => (strong(f.at(0)), if f.at(0) == "Posting" { link(f.at(1)) } else { f.at(1) })).flatten())
'''


def facts(row, cfg, made):
    weighs = cfg["value"]["weighs"]
    stars = shortlist.evaluate(shortlist.parse_formula(cfg["value"]["formula"]), shortlist.figures_of(row, weighs))
    tags = [t for t in row["chance_tags"].split(",") if t.strip()]
    chance = min(shortlist.CAP, int(float(row["chance_base"]) * cfg["chance"]["factor"] ** len(tags) + 0.5))
    return stars, chance, [
        ("Posting", row["url"]), ("Published by", row["source_name"]), ("Location", row["location"]), ("Stars", f"{stars:.2f} of 5"),
        ("Chance", f"{chance}%, from a base of {row['chance_base']}%" + (f" and the tags {', '.join(tags)}" if tags else "")),
        ("Value", ", ".join(f"{w['name']} {v}" for w, v in zip(weighs, row["value"].split(",")))),
        ("Unmet requirements", row["unmet_requirements"]), ("Fit", row["notes_fit"]), ("Made with", made)]


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    campaign, out = Path(sys.argv[1]), Path(sys.argv[2])
    lines = (campaign / "registry.tsv").read_text(encoding="utf-8").split("\n")
    rows = {line.split("\t")[0]: dict(zip(lines[0].split("\t"), line.split("\t"))) for line in lines[1:]}
    cfg = yaml.safe_load((campaign / "campaign.yaml").read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    for cv in map(Path, sys.argv[3:]):
        row = rows[re.match(r"[A-Z]+\d+", cv.resolve().parent.name).group()]
        made = re.search(r"<!-- Made with (.*?) -->", cv.with_suffix(".md").read_text())
        stars, chance, page = facts(row, cfg, made.group(1) if made else "not recorded")
        heading = f"{row['id']} {row['on_behalf_of']} - {row['title']}"
        name = re.sub(r'[\\/:*?"<>|]', "-", f"{heading} - {stars:.2f} stars - {chance}% chance") + ".pdf"
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            (Path(tmp) / "m.json").write_text(json.dumps({"heading": heading, "facts": page}))
            (Path(tmp) / "cover.typ").write_text(COVER)
            subprocess.run(["typst", "compile", f"{tmp}/cover.typ"], check=True)
            with pikepdf.open(f"{tmp}/cover.pdf") as pdf, pikepdf.open(cv) as pages:
                pdf.pages.extend(pages.pages)
                pdf.docinfo["/Title"] = heading
                pdf.save(out / name)
        print(out / name)


if __name__ == "__main__":
    main()
