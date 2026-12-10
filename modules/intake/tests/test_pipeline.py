import filecmp
import glob
import json
import os
import re
import subprocess
import sys
import unittest

from intake.actors import load_map, parse_yaml
from intake.tests.helpers import HERE, fresh, fx, jload, log, readjsonl, readtext, rows, run, run_json, standard_store

MODULES = os.path.dirname(os.path.dirname(HERE))


class Separation(unittest.TestCase):
    def test_each_log_holds_only_its_speaker(self):
        s = standard_store("separation")
        for source in ("imsg", "sms", "fb"):
            sp = rows(s, "SELECT * FROM speakers WHERE source=?", (source,))
            for me in sp:
                path = os.path.join(s, me["log"])
                raw = readtext(path) + readtext(path[:-6] + ".txt")
                for other in sp:
                    if other["identity"] == me["identity"]:
                        continue
                    for name in {other["identity"], other["display"]} - {None}:
                        self.assertIsNone(re.search(r"(?<![\w+])" + re.escape(name) + r"(?!\w)", raw),
                                          (source, me["speaker"], name))
                ids = [json.loads(l)["id"] for l in raw.splitlines() if l.startswith("{")]
                owners = {r["identity"] for r in rows(s, "SELECT identity FROM messages WHERE id IN (%s)"
                                                      % ",".join("?" * len(ids)), ids)}
                self.assertEqual(owners, {me["identity"]})
                for rec in (json.loads(l) for l in raw.splitlines() if l.startswith("{")):
                    self.assertNotIn("identity", rec)
                    self.assertTrue(rec["conversation"].startswith("c_"))

    def test_index_columns(self):
        s = standard_store("index_cols")
        r = rows(s, "SELECT * FROM messages WHERE source='imsg' AND text='Which map?'")[0]
        for col in ("id", "identity", "source", "conversation", "ts_utc", "seq", "pos", "reply_to"):
            self.assertIsNotNone(r[col], col)
        seqs = [x["seq"] for x in rows(s, "SELECT seq FROM messages ORDER BY seq")]
        self.assertEqual(seqs, list(range(1, len(seqs) + 1)))
        ordered = rows(s, "SELECT epoch FROM messages ORDER BY seq")
        self.assertEqual([x["epoch"] for x in ordered], sorted(x["epoch"] for x in ordered))

    def test_reingest_keeps_ids(self):
        s = fresh("reingest")
        run(s, "ingest", fx("imessage"), "--source", "imsg", "--tz", "America/New_York")
        a = rows(s, "SELECT id FROM messages ORDER BY id")
        run(s, "ingest", fx("imessage"), "--source", "imsg", "--tz", "America/New_York")
        self.assertEqual(a, rows(s, "SELECT id FROM messages ORDER BY id"))


class FlagsContext(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = standard_store("flags")
        cls.great = rows(cls.s, "SELECT id FROM messages WHERE text='Great. Bring the map.'")[0]["id"]

    def test_flag_id_and_context_all_speakers(self):
        f = run_json(self.s, "flag", "--name", "plans", "--note", "asks about the map", "--id", self.great)
        out = run(self.s, "context", "--flag", f["flag_id"], "-n", "2", "--json")
        ctx = [json.loads(l) for l in out.splitlines()]
        flagged = [c for c in ctx if c["flagged"]]
        self.assertEqual([c["id"] for c in flagged], [self.great])
        self.assertEqual({c["who"] for c in ctx}, {"alex", "sam"})
        msgs_before = [c for c in ctx if c["seq"] < flagged[0]["seq"]]
        self.assertEqual(len(msgs_before), 2)
        self.assertEqual([c["seq"] for c in ctx], sorted(c["seq"] for c in ctx))

    def test_id_range_and_time_range(self):
        me = log(self.s, "imsg", "Me")
        msgs = [m for m in me if m["kind"] == "message"]
        f = run_json(self.s, "flag", "--name", "range", "--from-id", msgs[0]["id"], "--to-id", msgs[2]["id"])
        self.assertEqual(f["messages"], msgs[2]["pos"] - msgs[0]["pos"] + 1)
        f2 = run_json(self.s, "flag", "--name", "range", "--source", "imsg", "--speaker", "Me",
                      "--from-time", "2023-11-04T21:00:00", "--to-time", "2023-11-04T21:16:30", "--tz", "America/New_York")
        self.assertEqual(f2["messages"], 2)   # the message and the Loved tapback
        ctx = [json.loads(l) for l in run(self.s, "context", "--flag", f2["flag_id"], "--minutes", "3", "--json").splitlines()]
        self.assertTrue(any(c["who"] == "sam" and c["text"].startswith("Yes") for c in ctx))

    def test_range_across_speakers_refused(self):
        sam = rows(self.s, "SELECT id FROM messages WHERE text='Which map?'")[0]["id"]
        with self.assertRaises(SystemExit):
            run(self.s, "flag", "--name", "bad", "--from-id", self.great, "--to-id", sam)

    def test_mine(self):
        a = run_json(self.s, "flag", "--name", "mineme", "--note", "one", "--id", self.great)
        sam = rows(self.s, "SELECT id FROM messages WHERE text='Earlier SMS only'")[0]["id"]
        run_json(self.s, "flag", "--name", "mineme", "--note", "two", "--id", sam)
        out = os.path.join(self.s, "mine.txt")
        res = run_json(self.s, "mine", "--name", "mineme", "-o", out, "-n", "1")
        self.assertEqual(res["flags"], 2)
        text = readtext(out)
        self.assertEqual(text.count("## flag "), 2)
        self.assertIn(">> ", text)
        outj = os.path.join(self.s, "mine.jsonl")
        run(self.s, "mine", "--name", "mineme", "-o", outj, "--format", "jsonl", "--scope", "all")
        recs = readjsonl(outj)
        self.assertEqual(recs[0]["flag"]["flag_id"], a["flag_id"])


class ActorsSynth(unittest.TestCase):
    def test_yaml_subset(self):
        m = load_map(fx("actors.yaml"))
        self.assertEqual(m["actors"]["alex"], ["imsg:Me", "sms:Me", "Alex Doe"])
        self.assertEqual(m["actors"]["sam"], ["+15550100", "Sam River"])
        self.assertEqual(parse_yaml("a:\n  b: 'x # y'  # c\n  c: [1, \"2\"]\n"), {"a": {"b": "x # y", "c": ["1", "2"]}})

    def test_resolve_proposals(self):
        s = standard_store("resolve")
        out = os.path.join(s, "proposed.json")
        run(s, "resolve", "--format", "json", "-o", out, "--min-shared", "1")
        prop = jload(out)
        groups = [set(v["identities"]) for v in prop["actors"].values()]
        self.assertIn({"imsg:Me", "sms:Me"}, groups)
        self.assertTrue(any({"imsg:+15550100", "sms:+15550100"} <= g for g in groups))
        self.assertTrue(any("identical messages" in w for e in prop["evidence"] for w in e["why"]))

    def test_synthesize_dedup_provenance_report(self):
        s = standard_store("synth")
        rep = run_json(s, "synthesize", "--actors", "alex,sam", "--gap-days", "1")
        seq = readjsonl(os.path.join(s, "synth", "alex-sam", "sequence.jsonl"))
        texts = [m["text"] for m in seq if m["kind"] == "message"]
        self.assertEqual(texts.count("Yes! Looking forward to it."), 1)
        self.assertEqual(texts.count("Hey, are we still on for tomorrow?"), 1)
        yes = next(m for m in seq if m["text"] == "Yes! Looking forward to it.")
        self.assertEqual(sorted(p["source"] for p in yes["provenance"]), ["imsg", "sms"])
        self.assertEqual([m["seq"] for m in seq], list(range(1, len(seq) + 1)))
        self.assertEqual([m["ts_utc"] for m in seq], sorted(m["ts_utc"] for m in seq))
        self.assertIn("Earlier SMS only", texts)                         # only in one source
        self.assertIn("Caf\u00e9 at 9? \U0001F600", texts)
        by = {x["source"]: x for x in rep["sources"]}
        self.assertEqual(by["sms"]["duplicates"], 2)
        self.assertEqual(by["imsg"]["duplicates"], 0)
        ov = next(o for o in rep["overlaps"] if o["sources"] == ["imsg", "sms"])
        self.assertEqual(ov["shared_messages"], 2)
        self.assertTrue(by["fb"]["gaps"])
        self.assertTrue(rep["sequence_gaps"])
        self.assertEqual(rep["messages"], len(seq))

    def test_prefer_source_and_reaction_remap(self):
        s = standard_store("synth_prefer")
        run_json(s, "synthesize", "--actors", "alex,sam", "--prefer", "sms", "--name", "pref")
        seq = readjsonl(os.path.join(s, "synth", "pref", "sequence.jsonl"))
        yes = next(m for m in seq if m["text"] == "Yes! Looking forward to it.")
        self.assertEqual(yes["source"], "sms")
        loved = next(m for m in seq if m["kind"] == "reaction" and m["reaction"] == "Loved")
        self.assertEqual(loved["react_to"], yes["id"])

    def test_unknown_actor(self):
        s = standard_store("synth_unknown")
        with self.assertRaises(SystemExit):
            run(s, "synthesize", "--actors", "nobody")


class Export(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = standard_store("export")
        run(cls.s, "synthesize", "--actors", "alex,sam")

    def exp(self, name, *args):
        out = os.path.join(self.s, name)
        run(self.s, "export-analysis", "--synth", "alex-sam", "-o", out, *args)
        man = jload(os.path.join(out, "manifest.json"))
        return out, man, {c["file"]: readtext(os.path.join(out, c["file"])) for c in man["chunks"]}

    def test_format(self):
        out, man, files = self.exp("e1")
        self.assertEqual(len(files), 1)
        text = files["chunk_001.txt"]
        lines = text.splitlines()
        self.assertRegex(lines[0], r"^# Conversation, complete for \d{4}-\d\d-\d\d to \d{4}-\d\d-\d\d\. "
                                   r"Speakers: A and B\. Times are local\.$")
        for l in lines[1:]:
            self.assertRegex(l, r"^(## \d{4}-\d\d-\d\d (Mon|Tue|Wed|Thu|Fri|Sat|Sun)|\d\d:\d\d [AB]: .*)$")
        self.assertRegex(text, r"Yes! Looking forward to it\. / \[Loved by [AB]\]")
        self.assertNotIn("alex", text)
        self.assertNotIn("sam", text.lower().replace("same", ""))
        self.assertEqual(set(man["chunks"][0]["labels"].values()), {"alex", "sam"})
        self.assertEqual(man["coverage"], "full")
        self.assertEqual(man["reactions_unrendered"], 0)

    def test_day_offset(self):
        _, _, f5 = self.exp("e_off5")
        _, _, f0 = self.exp("e_off0", "--day-offset", "0")
        t5, t0 = f5["chunk_001.txt"], f0["chunk_001.txt"]
        # 01:30 local on Nov 5 belongs to Nov 4 with the default 5-hour offset
        self.assertLess(t5.index("## 2023-11-05"), t5.index("[unsent]"))
        self.assertGreater(t5.index("01:30"), t5.index("## 2023-11-04"))
        self.assertLess(t5.index("01:30"), t5.index("## 2023-11-05"))
        self.assertLess(t0.index("## 2023-11-05"), t0.index("01:30"))

    def test_budget_and_balance(self):
        out, man, files = self.exp("e_small", "--budget", "260", "--seed", "3")
        self.assertGreater(len(files), 4)
        for fn, t in files.items():
            self.assertLessEqual(len(t), 260, fn)
            self.assertTrue(t.splitlines()[1].startswith("## "), fn)
        firsts = [c["labels"]["A"] for c in man["chunks"]]
        self.assertLessEqual(abs(firsts.count("alex") - firsts.count("sam")), 1)
        total = sum(c["messages"] for c in man["chunks"])
        seq = readjsonl(os.path.join(self.s, "synth", "alex-sam", "sequence.jsonl"))
        self.assertEqual(total, sum(1 for m in seq if m["kind"] == "message"))

    def test_oversized_message_is_split(self):
        seq = os.path.join(self.s, "long.jsonl")
        with open(seq, "w", encoding="utf-8") as f:
            f.write(json.dumps({"id": "m_1", "actor": "alex", "kind": "message", "ts_utc": "2023-01-01T12:00:00Z",
                                "local": "2023-01-01T12:00:00+00:00", "text": "x" * 1000}) + "\n")
        out = os.path.join(self.s, "e_long")
        run(self.s, "export-analysis", "--synth", seq, "-o", out, "--budget", "300")
        for p in glob.glob(os.path.join(out, "chunk_*.txt")):
            self.assertLessEqual(len(readtext(p)), 300)
        joined = "".join(l.split(": ", 1)[1] for p in sorted(glob.glob(os.path.join(out, "chunk_*.txt")))
                         for l in readtext(p).splitlines() if re.match(r"^\d\d:\d\d", l))
        self.assertEqual(joined, "x" * 1000)

    def test_per_speaker_only(self):
        out, man, files = self.exp("e_alex", "--only-actor", "alex")
        text = "".join(files.values())
        self.assertIn("Speakers: A.", text)
        self.assertNotIn("Yes! Looking", text)
        self.assertEqual(man["actors"], ["alex"])
        out2 = os.path.join(self.s, "e_log")
        run(self.s, "export-analysis", "--log", os.path.join(self.s, "sources", "imsg", "speakers", "Me.jsonl"),
            "-o", out2, "--actor-name", "alex")
        m2 = jload(os.path.join(out2, "manifest.json"))
        self.assertEqual(m2["mode"], "per-speaker")
        self.assertEqual(m2["messages"], 5)

    def test_sample(self):
        _, man, files = self.exp("e_sample", "--budget", "260", "--sample", "2")
        self.assertEqual(len(files), 2)
        self.assertEqual(man["coverage"], "sample")


class Determinism(unittest.TestCase):
    def build(self, name):
        s = standard_store(name)
        run(s, "ingest", fx("telegram_result.json"), "--source", "tg")
        run(s, "ingest", fx("whatsapp_ios.txt"), "--source", "wa", "--tz", "Europe/London")
        run(s, "synthesize", "--actors", "alex,sam")
        run(s, "export-analysis", "--synth", "alex-sam", "-o", os.path.join(s, "export"), "--budget", "300", "--seed", "42")
        return s

    def test_byte_identical(self):
        a, b = self.build("det_a"), self.build("det_b")
        files = sorted(os.path.relpath(p, a) for p in glob.glob(os.path.join(a, "**", "*"), recursive=True)
                       if os.path.isfile(p) and not p.endswith((".sqlite", "-wal", "-shm")))
        self.assertGreater(len(files), 20)
        for rel in files:
            self.assertTrue(filecmp.cmp(os.path.join(a, rel), os.path.join(b, rel), shallow=False), rel)

    def test_seed_changes_labels_only(self):
        s = self.build("det_seed")
        out = os.path.join(s, "export7")
        run(s, "export-analysis", "--synth", "alex-sam", "-o", out, "--budget", "300", "--seed", "7")
        m42 = jload(os.path.join(s, "export", "manifest.json"))
        m7 = jload(os.path.join(out, "manifest.json"))
        self.assertEqual([c["first_day"] for c in m42["chunks"]], [c["first_day"] for c in m7["chunks"]])
        self.assertNotEqual([c["labels"] for c in m42["chunks"]], [c["labels"] for c in m7["chunks"]])


class EntryPoints(unittest.TestCase):
    def test_script_and_module(self):
        for cmd in ([sys.executable, os.path.join(MODULES, "intake", "intake.py"), "--help"],
                    [sys.executable, "-m", "intake", "--help"]):
            r = subprocess.run(cmd, cwd=MODULES, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Auditing fictitious narratives against benchmark", r.stdout)
            for sub in ("ingest", "actors", "resolve", "synthesize", "flag", "context", "mine", "export-analysis", "stats"):
                self.assertIn(sub, r.stdout)

    def test_stats(self):
        s = standard_store("stats")
        st = run_json(s, "stats")
        self.assertEqual({x["source"] for x in st["sources"]}, {"imsg", "sms", "fb"})
        self.assertEqual(set(st["actors"]), {"alex", "sam"})


if __name__ == "__main__":
    unittest.main()
