"""Exercise dispatch, isolation, retries and publication without model calls."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import batch
import examine as runner
import records as rec


class Records(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "working directory"
        self.app, self.dest = batch.reserve(self.root, "J1")
        self.enterContext(patch.dict(os.environ, HOME=tmp.name))
        for folder in (rec.BRIEF.parent, rec.OPENINGS.parent, rec.DRAFTING):
            (self.app / folder).mkdir()
        (self.app / rec.BRIEF).write_text("\n".join(f"**{key}**: private inference" for key in runner.FACTS))
        (self.app / rec.OPENINGS).write_text("## A\nFirst\n## B\nSecond\n## C\nThird\n## Outline\nBody\n## Notes\nprivate reasoning")
        self.advert = self.root / "advert"
        self.advert.write_text("A post")

    def step(self, n):
        args = [str(n), str(self.app), "--advert", str(self.advert), "--party", "Employer", "--sources", str(self.root / "inputs"),
                "--skill", str(self.root / "skill"), "--writer", "Writer", "--judge", "Judge"]
        with contextlib.redirect_stdout(io.StringIO()):
            return runner.step(args)

    def choose(self, split):
        count = 0
        while True:
            due, done = self.step(2)
            if done:
                break
            self.assertEqual(len(due["now"]), 2)
            for _, p, _ in due["now"]:
                self.assertNotIn("private", p.read_text())
                vote = 1 if split or p.stem.endswith("XY") else 2
                p.with_suffix(".reply").write_text(f"Verdict\nCHOICE: {vote}\n")
                count += 1
        self.assertIn("Approach A has won", done[0])
        self.assertEqual(count, 8 if split else 4)
        self.step(2)
        self.assertEqual((self.app / rec.OPENINGS).read_text().count("## Decision"), 1)
        self.assertEqual(len(list((self.app / rec.OPENINGS.parent).iterdir())), count + 1)

    def test_split_and_tie(self):
        self.choose(True)

    def test_incomplete_judgment(self):
        due, _ = self.step(2)
        p = due["now"][0][1]
        p.with_suffix(".reply").write_text("unfinished")
        due, done = self.step(2)
        self.assertIsNone(done)
        self.assertEqual(due["now"], [("again", p, None)])
        self.assertEqual(len(due["awaited"]), 1)

    def test_private_notes(self):
        doc = rec.draft("Public sentence.", "Private note.")
        self.assertEqual(runner.rendered(rec.record(doc, author="Author"), []), "Public sentence.\n")
        with self.assertRaises(ValueError):
            rec.parts(doc.replace(rec.NOTES, ""))
        self.assertEqual(runner.sentences(doc), runner.sentences("Public sentence."))

    def test_sequence(self):
        self.choose(False)
        skill = self.root / "skill"
        skill.mkdir()
        (skill / "stethoscope.py").write_text("""import sys
from pathlib import Path
if '--prompts' in sys.argv:
    p = Path(sys.argv[-1]) / 'flow.1.prompt'
    p.parent.mkdir()
    p.write_text(Path(sys.argv[1]).read_text())
    print(p)
else:
    print('sentence\\trun\\tflow:test\\twhy\\ttext')
""")
        for i, n in enumerate((4, 5, 6)):
            f = self.app / rec.DRAFTS[i]
            f.write_text(rec.draft("CV text", "private notes"))
            due, done = self.step(n)
            self.assertFalse(done)
            for verb, p, after in due["now"]:
                if p.name == "common-sense.prompt":
                    self.assertEqual(verb, "send")
                    self.assertEqual(after.parent.name, "A-C")
                self.assertNotIn("private notes", p.read_text())
                p.with_suffix(".reply").write_text("END")
            due, done = self.step(n)
            self.assertTrue(done)
            if n in rec.TABLES:
                self.assertEqual((self.app / rec.TABLES[n]).read_bytes(), b"sentence\trun\tflow:test\twhy\ttext\n")
                self.assertEqual(rec.metadata(f.read_text())[0]["modules"], ["flow"])
            revision = self.app / rec.DRAFTS[i+1]
            self.assertNotIn("private notes", revision.read_text())
            revision.write_text(rec.draft("edited", "decision"))
            self.step(n)
            self.assertIn("edited", revision.read_text())
        self.assertFalse(runner.handoffs(self.app).exists())
        self.assertEqual(len(list((self.app / rec.DRAFTING).iterdir())), 8)

    def test_publication_and_repeated_runs(self):
        doc = "2026-01-01-1200-cv-fiction.en.md"
        (self.app / doc).write_text("first")
        run = dict(app=str(self.app), target=str(self.dest), document_name="{date}-{time}-cv-{slug}.en")
        (self.root / "run.json").write_text(json.dumps(run))
        (self.root / "end.txt").write_text(f"done: {self.dest / doc}\n")
        with self.assertRaises(ValueError):
            batch.publish(self.root)
        (self.app / doc).with_suffix(".pdf").write_bytes(b"PDF")
        batch.publish(self.root)
        batch.publish(self.root)
        _, dest = batch.reserve(self.root, "J1")
        self.assertEqual(dest.name, "J1-2")
        self.assertEqual((self.dest / doc).read_text(), "first")
        self.assertEqual(batch.reserve(self.root, "J1")[1].name, "J1-3")
        cfg = dict(working_directory=self.root.parent, applications=self.root.name, document_name=run["document_name"])
        (self.dest / "2026-02-01-1000-answers.en.md").touch()
        self.assertEqual(batch.newest_document(cfg, None, "J1"), str(Path(self.root.name) / "J1" / doc))


if __name__ == "__main__":
    unittest.main()
