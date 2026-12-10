"""The shared logging helper (modules/mclog.py, docs/modules/logging.md): records, summaries without
values, the debug flag, and that logging never changes a function's result."""
import io
import json
import logging
import os
import unittest

import examrunner  # noqa: F401  (puts modules/ on sys.path)
import mclog


class Capture:
    def __enter__(self):
        self.buf = io.StringIO()
        lg = mclog.configure(level="DEBUG", dest="stderr", force=True)
        for h in lg.handlers:
            if getattr(h, "_mc", False):
                h.setStream(self.buf)
        return self

    def __exit__(self, *exc):
        mclog.configure(force=True)

    def records(self):
        return [json.loads(l) for l in self.buf.getvalue().splitlines() if l.strip()]


class Helper(unittest.TestCase):
    ENV = ("MC_LOG_DEBUG", "MC_LOG_LEVEL", "MC_LOG_FILE")

    def setUp(self):
        self._env = {k: os.environ.pop(k, None) for k in self.ENV}

    def tearDown(self):
        for k, v in self._env.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v
        mclog.configure(force=True)

    def test_traced_record_and_result_unchanged(self):
        @mclog.traced("t.score")
        def score(answers):
            return {"values": {"t.total": 7}, "warnings": ["item 'my secret answer' out of range"]}

        inp = {"1": "Strongly agree", "2": "Never"}
        with Capture() as cap, mclog.run("xs-test"):
            out = score(inp)
        self.assertEqual(out, {"values": {"t.total": 7}, "warnings": ["item 'my secret answer' out of range"]})
        (r,) = cap.records()
        self.assertEqual((r["stage"], r["run_id"], r["level"]), ("t.score", "xs-test", "INFO"))
        self.assertEqual(r["in"], {"type": "dict", "n": 2, "keys": ["1", "2"]})
        self.assertEqual(r["out"]["values_n"], 1)
        self.assertIn("duration_ms", r)
        self.assertEqual(r["warnings"], ["item '…' out of range"])
        text = cap.buf.getvalue()
        for secret in ("Strongly agree", "Never", "my secret answer", '"t.total": 7'):
            self.assertNotIn(secret, text)

    def test_free_text_keys_withheld(self):
        s = mclog.summarise({"Jane Doe": 1, "jane@example.test": 2, "qcae.total": 3})
        self.assertEqual(s["keys"], ["qcae.total"])
        self.assertEqual(s["keys_withheld"], 2)

    def test_debug_includes_values(self):
        os.environ["MC_LOG_DEBUG"] = "1"
        s = mclog.summarise({"a": "x"})
        self.assertEqual(s["value"], '{"a": "x"}')

    def test_error_record_and_reraise(self):
        @mclog.traced("t.fail")
        def fail(x):
            raise ValueError("bad 'answer text'")

        with Capture() as cap:
            with self.assertRaises(ValueError):
                fail({})
        (r,) = cap.records()
        self.assertEqual((r["level"], r["error"]), ("WARNING", "ValueError: bad '…'"))

    def test_nothing_built_below_level(self):
        calls = []

        @mclog.traced("t.quiet", out=lambda r: calls.append(r) or {})
        def f(x):
            return x

        mclog.configure(level="WARNING", force=True)
        self.assertEqual(f(3), 3)
        self.assertEqual(calls, [])

    def test_parent_run(self):
        with Capture() as cap, mclog.run("req-1"), mclog.run("xs-1"):
            mclog.emit("t.x")
        (r,) = cap.records()
        self.assertEqual((r["run_id"], r["parent_id"]), ("xs-1", "req-1"))

    def test_env_level_and_file(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.log")
            os.environ["MC_LOG_LEVEL"] = "DEBUG"
            try:
                lg = mclog.configure(level="ERROR", dest=path, force=True)
                self.assertEqual(lg.level, logging.DEBUG)  # the environment wins
                mclog.emit("t.file")
            finally:
                del os.environ["MC_LOG_LEVEL"]
                mclog.configure(force=True)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(json.loads(f.readline())["stage"], "t.file")


if __name__ == "__main__":
    unittest.main()
