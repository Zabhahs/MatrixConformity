"""The Pole Sphere explorer in headless Chromium (tools/explorer/tests/explorer_flow.js;
docs/design/polar-axes.md section d).

Runs `node explorer_flow.js --served <base_url>` on a copy of the page in a temporary folder whose sample is the
full generated population (python3 -m polar synth: 313 people, seed 786, --behind now; about 4 s to write). The
repository keeps only the compact sample (tests/test_compact_sample.py), and several checks here need more than
100 people on screen. The page is opened from disk (file://), and once over http (a static server on a free
port, started here) with ?data=. Asserts on its JSON lines, one per check, and compares the page's star-map
print with `python3 -m polar starmap` on the same export. Skipped when Node or its `playwright` package is not
available.
MC_SHOTS=<dir> saves screenshots; MC_BIG=<export.json> also loads a large export and times it.
Run: python3 -m unittest discover -s tools/explorer/tests -v   (from the repository root)"""
import functools
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
EXPLORER = os.path.dirname(HERE)
MODULES = os.path.join(os.path.dirname(os.path.dirname(EXPLORER)), "modules")
SCRIPT = os.path.join(HERE, "explorer_flow.js")
CHECKS = ("load_from_disk", "switch_groups", "sphere_view", "click_point", "filters", "as_of", "modes_and_panels", "exports",
          "refuse_bad_vector", "region_filter", "timeline_view", "small_screen", "solo_compare_empty", "trail_selected",
          "reversed_tag", "number_filter_typing", "parallel_poles", "observer_twin", "zoom_and_ticks", "starmap_orientation",
          "compare_stars", "all_lines_group_small", "labels_off_marks", "fit_leaders_and_fade", "legibility", "drop_file",
          "play_to_end", "trails_by_date", "print_with_previous", "near_links_readable", "readout_folds", "look_along_labels",
          "bar_flags_own_line", "gathered_positions", "soir_form", "print_matches_cli", "served", "big")


def _node():
    node = shutil.which("node")
    if not node:
        return None, "node is not installed"
    try:
        r = subprocess.run([node, "-e", "require('playwright')"], capture_output=True, timeout=60, cwd=HERE)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, "node could not run: %s" % e
    if r.returncode:
        return None, "the playwright package is not available to node"
    return node, None


NODE, WHY = _node()


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


PAGE_FILES = ("index.html", "explorer.css", "explorer.js", "js")


def page_with_full_sample(dst):
    """Copy the page into dst and write the full generated population there as its sample (sample/population.json
    and sample/sample.js), with the module's own command line."""
    for f in PAGE_FILES:
        src = os.path.join(EXPLORER, f)
        (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, os.path.join(dst, f))
    os.makedirs(os.path.join(dst, "sample"))
    r = subprocess.run([sys.executable, "-m", "polar", "synth", "--behind", "now", "-o", os.path.join(dst, "sample", "population.json"),
                        "--js", os.path.join(dst, "sample", "sample.js")], capture_output=True, text=True, timeout=600, cwd=MODULES)
    if r.returncode:
        raise RuntimeError("python3 -m polar synth failed: " + r.stderr)


@unittest.skipIf(NODE is None, WHY or "")
class ExplorerBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page_dir = tempfile.TemporaryDirectory(prefix="explorer-page-")
        page_with_full_sample(cls.page_dir.name)
        cls.sample = os.path.join(cls.page_dir.name, "sample", "population.json")
        handler = functools.partial(_Quiet, directory=cls.page_dir.name)
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % cls.srv.server_address[1]
        with tempfile.TemporaryDirectory(prefix="explorer-") as tmp:  # the refused file is written here
            env = dict(os.environ, PLAYWRIGHT_TRACES="0", MC_TMP=os.environ.get("MC_TMP", tmp), MC_EXPLORER=cls.page_dir.name)
            r = subprocess.run([NODE, SCRIPT, "--served", base], capture_output=True, text=True, timeout=2400, cwd=HERE, env=env)
        cls.out, cls.err = r.stdout, r.stderr
        cls.results = {}
        for line in r.stdout.splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            cls.results[rec.get("check")] = rec

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.page_dir.cleanup()

    def test_checks(self):
        self.assertTrue(self.results, "no results from explorer_flow.js:\n%s\n%s" % (self.out[-2000:], self.err[-2000:]))
        for name in CHECKS:
            with self.subTest(check=name):
                rec = self.results.get(name)
                self.assertIsNotNone(rec, "check %s did not report" % name)
                self.assertTrue(rec["ok"], json.dumps(rec.get("detail"), indent=1)[:3000])

    def test_print_matches_cli(self):
        """The page's star-map print equals python3 -m polar starmap on the same export at the same date."""
        rec = self.results.get("print_matches_cli")
        if not rec or not rec["ok"]:
            self.skipTest("print_matches_cli did not run (see test_checks)")
        page = rec["detail"]
        r = subprocess.run([sys.executable, "-m", "polar", "starmap", "--table", self.sample,
                            "--at", page["as_of_export"], "-o", "-"], capture_output=True, text=True, timeout=600, cwd=MODULES)
        self.assertEqual(r.returncode, 0, r.stderr)
        cli = json.loads(r.stdout)
        self.assertEqual((cli["print_id"], cli["as_of"]), (page["print_id"], page["as_of"]))
        for k, v in page["head"].items():  # the versions (lines and views too) and the decided wording
            self.assertEqual(cli[k], v, k)
        mine = {s["star_id"]: s for s in page["stars"]}
        self.assertEqual(set(mine), {s["star_id"] for s in cli["stars"]})
        for s in cli["stars"]:
            p = mine[s["star_id"]]
            with self.subTest(star=s["star_id"]):
                self.assertEqual((s["colour"], s["lines_placed"], s["held"], s["first_print"]), (p["colour"], p["lines_placed"], p["held"], p["first_print"]))
                for k in ("lean", "magnitude", "confidence", "fit"):
                    self.assertAlmostEqual(s[k], p[k], delta=2e-4, msg=k)
                for a, b in zip(s["dir"], p["dir"]):
                    self.assertAlmostEqual(a, b, delta=2e-5)


if __name__ == "__main__":
    unittest.main()
