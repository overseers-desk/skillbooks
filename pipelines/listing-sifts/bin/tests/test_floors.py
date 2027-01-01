"""Offline regression tests. Run with python3 -m unittest discover -s bin/tests."""
import gzip
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lib"))
import batches, enter, registry, repository, sending, states, transitions

HEADER = ("id date_found date_posted source_name on_behalf_of title location url source notes_sweep "
          "value fit notes_fit removed_by route submission submission_at submission_session notes_submission "
          "status notes_target work_mode seniority comp_estimate role_family commitment approach_channel "
          "contact_notes assay").split()
A = {"name": "a", "scale": {"0": "low", "1": "high", "2": "highest"}}
B = {"name": "b", "scale": {"0": "low", "1": "high"}}


def row(i=1, **change):
    return dict(id=f"J{i:03}", on_behalf_of="Example", source_name="Example", source="greenhouse",
                title=f"Design {i}", location="Lyon", date_found="2026-12-01",
                url=f"https://boards.greenhouse.io/example/jobs/{12000+i}",
                route="none stated", value="1", fit="80,80") | change


class CampaignTest(unittest.TestCase):
    def campaign(self, rows, **options):
        tmp, state = tempfile.TemporaryDirectory(), tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(state.cleanup)
        kept = patch.dict(os.environ, XDG_STATE_HOME=state.name)
        kept.start()
        self.addCleanup(kept.stop)
        d = Path(tmp.name)
        for folder in ("data/batches", "data/pages", "data/searches", "docs", "listings"):
            (d / folder).mkdir(parents=True)
        cfg = dict(kind="jobs", id_format="J001", sources=[dict(name="greenhouse", place="board")],
                   applicant_profile=["profile.yml"], value={"weighs": [A]}, shortlist={"size": 10},
                   submissions={"written": "docs/{id}-*.md"}) | options
        (d / "profile.yml").write_text('private: Café "Hidden"\n')
        (d / "campaign.json5").write_text(json.dumps(cfg))
        registry.write(d / "registry.tsv", HEADER, [[r.get(k, "") for k in HEADER] for r in rows], True)
        for r in rows:
            i = r["id"]
            (d / f"data/pages/{i}.md").write_text("fetched: 2026-12-01\nfetched_by: test\nExample text\n")
            if r["route"]:
                (d / f"listings/{i}.md").write_text(f"---\nid: {i}\n---\n\n## Listing description\n\n"
                                                    "Example text\n\n## Source background\n\nExample background\n")
        return d

    def command(self, d, program, *args, status=0):
        p = subprocess.run([ROOT / "bin" / program, d, *args], text=True, capture_output=True, timeout=20)
        self.assertEqual(p.returncode, status, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def prepare(self, d, job, *args):
        out = self.command(d, "batches.py", "prepare", job, *args)
        path = Path(out.split("\t")[0])
        self.assertTrue(path.is_file(), out)
        return path.with_suffix(".jsonl")

    def apply(self, campaign, job, path, **result):
        path.write_text(json.dumps(dict(key="J001", **result)))
        with redirect_stdout(io.StringIO()) as out:
            batches.apply(campaign, SimpleNamespace(job=job, results=[path], redo=False))
        return out.getvalue()

    def test_working_directory_and_compressed_evidence(self):
        for relative in (".", "records", "../other files", "../applicant's records"):
            with self.subTest(relative=relative):
                d = self.campaign([row(route="", fit="", value="")], working_directory=relative)
                config = d / "config"
                work = (config / relative).resolve()
                config.mkdir()
                work.mkdir(exist_ok=True)
                for path in d.iterdir():
                    if path not in (work, config):
                        base = config if path.name in ("profile.yml", "campaign.json5") else work
                        path.rename(base / path.name)
                rows = self.command(config, "states.sql", "rows")
                page = work / "data/pages/J001.md"
                page.with_suffix(".md.gz").write_bytes(gzip.compress(page.read_bytes()))
                page.unlink()
                self.assertEqual(rows, self.command(config, "states.sql", "rows"))
                self.assertIn("Example text", self.prepare(config, "reader").with_suffix(".md").read_text())
                self.assertIn("J001", self.command(config, "registry.py", "cat", "registry.tsv"))
                self.command(config, "transition.py")
                self.assertEqual(self.prepare(config, "reader").parent, registry.run_directory(work) / "batches")
                (work / "data/searches/greenhouse-20261201-100000.tsv").write_text(
                    "key\ttitle\tsource_name\turl\tsource\nnew\tDesign\tOther\thttps://boards.greenhouse.io/other/jobs/99999\tgreenhouse\n")
                (work / "data/searches/greenhouse-20261201-100000.report.tsv").write_text("search\treturned\n1\t1\n")
                self.command(config, "enter.py", "match", work / "data/searches/greenhouse-20261201-100000.tsv")
                self.assertTrue((work / "data/finds/greenhouse-20261201-100000.tsv").is_file())
                if work != config:   # a run leaves nothing beside the settings
                    self.assertEqual({p.name for p in config.iterdir()} - {work.name}, {"campaign.json5", "profile.yml"})

    def test_withheld_checked_before_notes_and_nested_serialization(self):
        d = self.campaign([row(value="", fit="")], withheld=[dict(profile="profile.yml", entry="private")])
        path = self.prepare(d, "scorer")
        secret = 'CAFÉ "Hidden"'
        judged = {"a": dict(figure=1, why=secret)}
        for result in [dict(judged=judged), dict(judged=json.dumps(judged)),
                       dict(note=secret, judged={"a": dict(figure=1, why="safe")})]:
            out = self.apply(batches.Campaign(d), "scorer", path, **result)
            self.assertIn("withheld", out)
            self.assertNotIn("hidden", out.casefold())
            self.assertNotIn("hidden", (d / "listings/J001.md").read_text().casefold())
            self.assertEqual(enter.load(d)[3][0]["value"], "")

    def test_withheld_condition_result_cannot_enter_registry(self):
        d = self.campaign([], withheld=[dict(profile="profile.yml", entry="private")],
                          score={"conditions": [dict(id="exclude", removes="excluded")]})
        finds, result = d / "finds.tsv", d / "result.jsonl"
        finds.write_text("key\ttitle\tsource_name\turl\tsource\nnew\tDesign\tExample\thttps://example.invalid\tgreenhouse\n")
        result.write_text(json.dumps(dict(key="new", removed_by="exclude", words='Café "Hidden"')))
        out = self.command(d, "enter.py", "enter", finds, result)
        self.assertIn("withheld", out)
        self.assertNotIn("Hidden", out)
        self.assertEqual(enter.load(d)[3], [])

    def test_unicode_manual_and_shared_limit(self):
        d = self.campaign([row(on_behalf_of="ÉCOLE"), row(2, on_behalf_of="STRASSE", submission="sent",
                                                          submission_at="2026-12-01T10:00:00Z")],
                          sending={"by_hand": ["école"]})
        for ext in ("md", "pdf"):
            (d / f"docs/J001-text.{ext}").write_text("sample")
        self.assertEqual(states.rows(d)["J001"]["state"], "held")
        (d / "employers.tsv").write_text("names\tcap\tdays\tstated\nécole; Straße\t1\t30\tcap\n")
        x = states.rows(d, "2026-12-02")["J001"]
        self.assertEqual((x["state"], x["room"], x["sent"]), ("shelved", "0", "1"))
        self.assertEqual(states.output(d, "names"), [])

    def test_set_membership_across_states(self):
        d = self.campaign([row(route="", value="", fit=""), row(2, removed_by="limit"),
                           row(3, fit=""), row(4, submission="closed"), row(5, submission="sent"),
                           row(6, route="", value="", fit="", assay="-1")])
        for i in (1, 4, 6):
            (d / f"data/pages/J{i:03}.md").unlink()
        (d / "listings/J006.md").write_text("## Listing description\n\nExample text\n")
        self.assertEqual(self.command(d, "sets.sql").splitlines(),
                         ["openable\t6", "readable\t5", "scorable\t3", "submittable\t2"])
        self.assertEqual([line.split("\t")[0] for line in self.command(d, "sets.sql", "submittable").splitlines()],
                         ["id", "J004", "J005"])
        self.assertIn("expected counts", self.command(d, "sets.sql", "scoring", status=1))

    def test_workflow_and_outstanding_draw(self):
        d = self.campaign([row(route="", value="", fit=""), row(2, fit=""),
                           row(3, submission="closed"), row(4)])
        (d / "data/pages/J001.md").unlink()
        (d / "docs/J004-text.md").touch()
        pic = states.picture(d)
        self.assertEqual(pic.state, {"J001": "opening", "J002": "scoring",
                                     "J003": "closed", "J004": "staged"})
        campaign = batches.Campaign(d)
        self.assertEqual(sending.draw(campaign, pic, [])[0]["id"], "J004")
        (d / "data/batches/submitter-J004-1-2-3.md").touch()
        pic = states.picture(d)
        self.assertEqual(pic.state["J004"], "staged")
        self.assertIsNone(sending.draw(campaign, pic, [])[0])

    def test_folder_shows_a_submission_and_is_opened_to_send(self):
        d = self.campaign([row(), row(2)], submissions={"written": "docs/{id}-*/*.en.md"})
        self.assertEqual([x["state"] for x in states.rows(d).values()], ["shortlisted"] * 2)
        (folder := d / "docs/J001-example").mkdir()
        text = states.rows(d)["J001"]["text"]
        self.assertEqual((Path(text).parent, states.rows(d)["J002"]["text"]), (folder.resolve(), ""))
        self.assertEqual(sending.to_send(text), (None, None))
        for name in ("cv.en.md", "cv.en.pdf", "cv.en.md.sc", "brief.md"):
            (folder / name).write_text("sample")
        self.assertEqual(sending.to_send(text), (str(folder.resolve() / "cv.en.md"), str(folder.resolve() / "cv.en.pdf")))

    def test_missing_and_zero_are_distinct_in_either_order(self):
        for scores in [("1,0", "1"), ("1", "1,0")]:
            d = self.campaign([row(i, value=v) for i, v in enumerate(scores, 1)],
                              value=dict(weighs=[A, B], formula="a+b"))
            rows = states.rows(d)
            for i, v in enumerate(scores, 1):
                x = rows[f"J{i:03}"]
                self.assertEqual((x["state"], x["stars"]), ("shelved", "") if v == "1" else ("shortlisted", "1.0"))

    def test_posting_id_precedes_name_match(self):
        d = self.campaign([row()])
        _, cfg, _, rows = enter.load(d)
        index = enter.Identity(cfg, rows, d)
        self.assertEqual(index.find(row(2, title="Design 1")), (None, ""))
        self.assertEqual(index.find(row(2, title="Design 1", url="", key="greenhouse:12002")), (None, ""))
        self.assertEqual(index.find(row(2, url="", key="greenhouse:12001"))[0], "J001")
        self.assertEqual(index.find(row(2, title="Design 1", url=""))[0], "J001")

    def test_range_enforces_both_sides_in_ranking_and_fill(self):
        bound = dict(id="range", field="stars", floor=1, ceiling=1, removes="outside interval")
        d = self.campaign([row(i+1, value=str(i)) for i in range(3)], shortlist=dict(conditions=[bound]))
        self.assertEqual(states.picture(d).ranking, ["J002"])
        d = self.campaign([row(value="0"), row(2, value="2")], shortlist=dict(conditions=[bound]),
                          value=dict(weighs=[A, B]))
        self.assertEqual(states.output(d, "fill"), [{"id": "J001", "ask": "b"}])

    def test_undefined_bound_fails_in_ranking_and_fill(self):
        bound = dict(id="threshold", field="fit", floor="100 / stars", removes="low fit")
        d = self.campaign([row(value="0,0"), row(2, value="0")], shortlist=dict(conditions=[bound]),
                          value=dict(weighs=[A, B], formula="a*b"))
        x = states.rows(d)["J001"]
        self.assertEqual(x["state"], "shelved")
        self.assertIn("undefined", x["why"])
        self.assertIn("undefined bound", self.command(d, "registry-check.py", status=1))
        self.assertEqual(states.output(d, "fill"), [])

    def test_stale_judgement_cannot_replace_evidence(self):
        for job, field, initial, first, second in [
                ("scorer", "value", "", dict(judged={"a": dict(figure=1, why="winner")}),
                 dict(judged={"a": dict(figure=2, why="loser")})),
                ("fit-judge", "fit", "1", dict(subject=80, role=80, why="winner"),
                 dict(subject=90, role=90, why="loser"))]:
            with self.subTest(job=job):
                d = self.campaign([row(value=initial, fit="")])
                path = self.prepare(d, job)
                a, b = batches.Campaign(d), batches.Campaign(d)
                self.apply(a, job, path, **first)
                evidence = (d / "listings/J001.md").read_text()
                self.assertIn("winner", evidence)
                self.assertIn("0\tjudged", self.apply(b, job, path, **second))
                self.assertEqual((d / "listings/J001.md").read_text(), evidence)
                self.assertEqual(enter.load(d)[3][0][field], row()[field])

    def test_reader_replays_after_failure_at_either_write(self):
        for target in ["batches.write_listing", "registry.os.replace"]:
            with self.subTest(target=target):
                d = self.campaign([row(route="", value="", fit="")])
                path = self.prepare(d, "reader")
                result = dict(page="listing", lines="3", route="none stated")
                with patch(target, side_effect=OSError("interrupted")), self.assertRaises(OSError):
                    self.apply(batches.Campaign(d), "reader", path, **result)
                self.assertEqual(states.rows(d)["J001"]["state"], "reading")
                self.apply(batches.Campaign(d), "reader", path, **result)
                self.assertEqual(states.rows(d)["J001"]["state"], "scoring")
                self.assertIn("Example text", (d / "listings/J001.md").read_text())
                self.assertIn("0 findings", self.command(d, "registry-check.py"))

    def test_checker_detects_incomplete_writes(self):
        d = self.campaign([row(), row(2)])
        (d / "listings/J001.md").unlink()
        with (d / "listings/J002.md").open("a") as f:
            f.write("\n## Fit\n\n| a | 2 | explanation |\n")
        out = self.command(d, "registry-check.py", status=1)
        self.assertIn("listings/J001.md is missing", out)
        self.assertIn("Fit\tJ002", out)

    def test_defer_copier_metadata_but_keep_amounts(self):
        conds = [dict(id="place", field="location", among=["Lyon"]),
                 dict(id="date", field="date_posted", among=["2026-01-01"]),
                 dict(id="amount", field="comp_estimate", floor="60k")]
        d = self.campaign([row(removed_by="place"), row(2, location="", date_posted="2026-01-01"),
                           row(3, comp_estimate="40k"), row(4, source="original, greenhouse")],
                          sources=[dict(name="greenhouse", place="board", republishes=True), dict(name="original")],
                          score={"conditions": conds})
        self.command(d, "conditions.py")
        self.assertEqual([x["removed_by"] for x in enter.load(d)[3]], ["", "", "amount", "place"])

    def test_fill_default_addition_agrees_with_formula(self):
        for options in [{}, {"formula": "a+b"}]:
            d = self.campaign([row()], value=dict(weighs=[A, B], **options))
            self.assertEqual(states.output(d, "fill"), [{"id": "J001", "ask": "b"}])
            self.prepare(d, "scorer", "--fill")

    def test_ruled_accepts_only_removal_conditions(self):
        d = self.campaign([row()], shortlist={"conditions": [dict(id="enough", field="stars", floor=1)]},
                          score={"conditions": [dict(id="excluded", removes="excluded")]})
        self.command(d, "submission.py", "J001", "ruled", "now", "too low", "enough", status=1)
        self.assertEqual(enter.load(d)[3][0]["removed_by"], "")
        self.command(d, "submission.py", "J001", "ruled", "now", "reason", "excluded")
        self.assertEqual(enter.load(d)[3][0]["removed_by"], "excluded")

    def test_size_explains_shelving(self):
        d = self.campaign([row(), row(2)], shortlist=dict(size=1))
        x = states.rows(d)["J002"]
        self.assertEqual(x["state"], "shelved")
        self.assertIn("shortlist.size 1", x["why"])
        self.assertIn("position 2", x["why"])


class ReconciliationTest(unittest.TestCase):
    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.d, text=True, capture_output=True,
                              check=True, timeout=10).stdout.strip()

    def commit(self, name):
        (self.d / name).write_text(name)
        self.git("add", name)
        self.git("commit", "-qm", name)

    def setUp(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="")
        isolate = patch.dict(os.environ, env, clear=True)
        isolate.start()
        self.addCleanup(isolate.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Local test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "core.hooksPath", os.devnull)
        self.commit("baseline")
        self.git("switch", "-qc", "upstream")
        self.commit("remote")
        self.git("switch", "-q", "main")
        self.git("branch", "--set-upstream-to=upstream")
        self.git("branch", "side")
        self.commit("local")

    def test_linear_history_replays(self):
        self.assertIsNone(repository.rebased(transitions.Run(self.d)))
        self.assertEqual(self.git("rev-parse", "HEAD^"), self.git("rev-parse", "upstream"))
        self.assertEqual(self.git("ls-files").split(), ["baseline", "local", "remote"])

    def test_merge_only_changes_survive_divergence(self):
        self.git("switch", "-q", "side")
        self.commit("other")
        self.git("switch", "-q", "main")
        self.git("merge", "--no-ff", "--no-commit", "side")
        self.commit("merge-only")
        tip = self.git("rev-parse", "HEAD")
        self.assertIn("local merge", repository.rebased(transitions.Run(self.d)))
        self.assertEqual(self.git("rev-parse", "HEAD"), tip)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual((self.d / "merge-only").read_text(), "merge-only")
