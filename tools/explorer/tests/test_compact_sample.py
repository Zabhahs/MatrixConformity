"""The explorer's compact bundled sample (tools/explorer/sample/sample.js) and the page around it.

- The committed sample is exactly what its documented command writes:
    cd modules && python3 -m polar synth -n 12 --seed 313 --behind none -o <a file outside the repository> \
        --js ../tools/explorer/sample/sample.js
  12 generated people, seed 313, every file and person marked generated.
- In headless Chromium (tests/compact_flow.js): the sample opens from disk with no console error, and each of
  the seven groups, the PAS view, the sphere, free, timeline and fit views, Solo and Compare draw; a page with
  no file open does nothing and throws nothing when its controls are used; at 420 px wide nothing is off screen.
The browser part is skipped when Node or its playwright package is not available.
Run: python3 -m unittest discover -s tools/explorer/tests -v   (from the repository root)"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
EXPLORER = os.path.dirname(HERE)
MODULES = os.path.join(os.path.dirname(os.path.dirname(EXPLORER)), "modules")
SAMPLE_JS = os.path.join(EXPLORER, "sample", "sample.js")
SCRIPT = os.path.join(HERE, "compact_flow.js")
N, SEED = 12, 313
PAGE_FILES = ("index.html", "explorer.css", "explorer.js", "js")

sys.path.insert(0, MODULES)
from polar import cli  # noqa: E402

sys.path.insert(0, HERE)
from test_explorer_browser import NODE, WHY  # noqa: E402


class CompactSample(unittest.TestCase):
    def test_is_what_the_documented_command_writes(self):
        with tempfile.TemporaryDirectory(prefix="compact-") as tmp:
            js, out = os.path.join(tmp, "sample.js"), os.path.join(tmp, "population.json")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["synth", "-n", str(N), "--seed", str(SEED), "--behind", "none", "-o", out, "--js", js]), 0)
            with open(js, encoding="utf-8") as a, open(SAMPLE_JS, encoding="utf-8") as b:
                self.assertTrue(a.read() == b.read(), "tools/explorer/sample/sample.js is not what the command writes now: "
                                "regenerate it (see this file's docstring)")

    def test_marked_generated_and_small(self):
        with open(SAMPLE_JS, encoding="utf-8") as f:
            text = f.read()
        doc = json.loads(text[text.index("=") + 1:].strip().rstrip(";"))
        self.assertTrue(doc["export"]["generated"])
        self.assertEqual((doc["export"]["generator"]["n"], doc["export"]["generator"]["seed"]), (N, SEED))
        self.assertEqual(len(doc["people"]), N)
        self.assertTrue(all(p["generated"] and p["person_id"].startswith("gen-") for p in doc["people"]))
        self.assertLess(os.path.getsize(SAMPLE_JS), 1.3 * 1048576)
        # what a compact sample must still show: trails, hollow points, one-sided flags, every ghost, the PAS view
        now = [p["takes"][-1] for p in doc["people"]]
        self.assertTrue(any(len(p["takes"]) >= 3 for p in doc["people"]))
        self.assertTrue(any(not l["placed"] and l["answered"] for t in now for l in t["lines"].values()))
        self.assertTrue(any(l["one_sided"] for t in now for l in t["lines"].values()))
        for g in ("observer_MF", "ideal_MF", "before16_SENSES", "before16_MANNER"):
            self.assertTrue(any(t["ghosts"].get(g) is not None for t in now), g)
        self.assertTrue(any(t["views"]["PAS"]["x"] for t in now))


SCORER_CHECK = r"""
const fs = require("fs");
const Sc = require(process.argv[1]);
const doc = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const m = new Sc.Model(doc);
const out = [];
doc.people.forEach((p) => {
  const fin = {};
  p.sessions.forEach((s) => { fin[s.session_id] = s.finished_at; });
  const rows = p.answers.map((a) => ({ k: a.exam + "|" + a.item, t: a.answered_at || "", fin: fin[a.session_id] || null, answer: a.answer,
    before_16: a.before_16, skipped: !!a.skipped, via: a.via || null, form: (a._meta && a._meta.form) || null }));
  p.takes.forEach((t) => out.push({ as_of: t.as_of, page: m.score(rows, t.as_of, {}).lines.SEX.position, export: t.lines.SEX.position }));
  // a row with no time is left out once an as-of is given (as score.py)
  const untimed = rows.map((r) => Object.assign({}, r, { t: "", fin: null }));
  out.push({ untimed_answered: m.score(untimed, "2026-12-31T00:00:00Z", {}).lines.SEX.answered, untimed_no_asof: m.score(untimed, null, {}).lines.SEX.answered });
});
process.stdout.write(JSON.stringify(out));
"""


@unittest.skipIf(NODE is None, WHY or "")
class PageScorerForms(unittest.TestCase):
    """The page's scorer reads a 5-point SOI-R answer on the 5-point scale (resolution X2), as the export does."""

    def test_five_point_take(self):
        from polar import score as S, table
        rows = [{"exam": "soir", "item": k[1], "answer": 5, "skipped": False, "at": "2026-02-01T09:30:00Z",
                 "_meta": {"form": "5-point"}} for k in S.load().on_line["SEX"]]
        later = [{"exam": r["exam"], "item": r["item"], "answer": 5, "skipped": False, "at": "2026-05-01T09:30:00Z"} for r in rows]
        person = {"account": {"subject_id": "subj-f"}, "exam_sessions": [
            {"session_id": "f-1", "exams": ["soir"], "status": "scored", "created_at": "2026-02-01T09:00:00Z",
             "finished_at": "2026-02-01T10:00:00Z", "answers": rows},
            {"session_id": "f-2", "exams": ["soir"], "status": "scored", "created_at": "2026-05-01T09:00:00Z",
             "finished_at": "2026-05-01T10:00:00Z", "answers": later}]}
        doc = table.build([table.from_export(person)], as_of="2026-06-01T12:00:00Z", made_at="m")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "doc.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(doc, f)
            r = subprocess.run([NODE, "-e", SCORER_CHECK, os.path.join(EXPLORER, "js", "scorer.js"), path],
                               capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        takes = [o for o in out if "page" in o]
        self.assertEqual([o["page"] for o in takes], [o["export"] for o in takes])
        self.assertAlmostEqual(takes[0]["page"], 0.7778, places=4)  # 5 on the 5-point form: the top
        self.assertEqual(takes[1]["page"], 0.0)  # 5 on the 9-point form: the middle
        self.assertEqual((out[-1]["untimed_answered"], out[-1]["untimed_no_asof"]), (0, 9))


@unittest.skipIf(NODE is None, WHY or "")
class CompactBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = {}
        with tempfile.TemporaryDirectory(prefix="explorer-nofile-") as bare:
            for f in PAGE_FILES:  # the page without its sample folder
                src = os.path.join(EXPLORER, f)
                (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, os.path.join(bare, f))
            runs = [[NODE, SCRIPT, "--dir", EXPLORER, "compact_sample", "narrow"], [NODE, SCRIPT, "--dir", bare, "no_file"]]
            cls.out = ""
            for argv in runs:
                r = subprocess.run(argv, capture_output=True, text=True, timeout=900, cwd=HERE)
                cls.out += r.stdout + r.stderr
                for line in r.stdout.splitlines():
                    try:
                        rec = json.loads(line)
                    except ValueError:
                        continue
                    cls.results[rec.get("check")] = rec

    def check(self, name):
        rec = self.results.get(name)
        self.assertIsNotNone(rec, "check %s did not report:\n%s" % (name, self.out[-3000:]))
        self.assertTrue(rec["ok"], json.dumps(rec.get("detail"), indent=1)[:4000])

    def test_compact_sample_every_view(self):
        self.check("compact_sample")

    def test_no_file_open(self):
        self.check("no_file")

    def test_narrow_window(self):
        self.check("narrow")


if __name__ == "__main__":
    unittest.main()
