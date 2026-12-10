"""Streaming and speed: a generated 200,000-message file (synthetic text, invented names)."""
import json
import os
import time
import tracemalloc
import unittest
from datetime import datetime, timedelta

from intake.adapters import meta
from intake.core import Clock
from intake.tests.helpers import fresh, log, rows, run, run_json

N = 200_000


def write_whatsapp(path, n=N):
    t = datetime(2021, 1, 1, 8, 0, 0)
    with open(path, "w", encoding="utf-8") as f:
        for i in range(n):
            who = "Alex" if i % 3 else "Sam"
            t += timedelta(seconds=37 + (i % 11) * 13)
            body = "synthetic message %d about topic %d" % (i, i % 97)
            if i % 50 == 0:
                body += "\nsecond line of %d" % i
            f.write("[%s] %s: %s\n" % (t.strftime("%d/%m/%Y, %H:%M:%S"), who, body))


def write_facebook(path, n=N):
    with open(path, "w", encoding="utf-8") as f:
        f.write('{"participants": [{"name": "Alex"}, {"name": "Sam"}], "messages": [\n')
        for i in range(n):
            m = {"sender_name": "Alex" if i % 2 else "Sam", "timestamp_ms": 1700000000000 - i * 60000,
                 "content": "synthetic cafÃ© note %d" % i, "is_geoblocked_for_viewer": False}
            f.write(("," if i else "") + json.dumps(m) + "\n")
        f.write('], "title": "Sam", "thread_path": "inbox/sam_1"}\n')


class Large(unittest.TestCase):
    def test_200k_whatsapp_ingest(self):
        s = fresh("large")
        p = os.path.join(s, "wa_200k.txt")
        write_whatsapp(p)
        size_mb = os.path.getsize(p) / 1e6
        t0 = time.time()
        info = run_json(s, "ingest", p, "--source", "big", "--tz", "Europe/London")
        dt = time.time() - t0
        self.assertEqual(info["records"], N)
        alex, sam = log(s, "big", "Alex"), log(s, "big", "Sam")
        self.assertEqual(len(alex) + len(sam), N)
        self.assertEqual(sam[0]["text"], "synthetic message 0 about topic 0\nsecond line of 0")
        self.assertEqual(rows(s, "SELECT max(seq) AS m FROM messages")[0]["m"], N)
        rate = N / dt
        print("\n[large] ingest %d messages (%.1f MB WhatsApp text): %.1f s, %.0f messages/s"
              % (N, size_mb, dt, rate))
        mid = alex[len(alex) // 2]["id"]
        t1 = time.time()
        out = run(s, "context", "--id", mid, "-n", "5")
        self.assertEqual(len([l for l in out.splitlines() if not l.startswith("\t")]), 11)
        self.assertLess(time.time() - t1, 5)
        self.assertGreater(rate, 5000)

    def test_200k_json_streams_in_bounded_memory(self):
        s = fresh("large_json")
        p = os.path.join(s, "message_1.json")
        write_facebook(p)
        size_mb = os.path.getsize(p) / 1e6

        class O:
            fix_mojibake = "auto"
            conversation = None
        tracemalloc.start()
        t0 = time.time()
        n = 0
        for rec in meta.read(p, Clock("UTC"), O()):
            n += 1
            if n == 1:
                self.assertEqual(rec["text"], "synthetic café note 0")
        dt = time.time() - t0
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        self.assertEqual(n, N)
        print("\n[large] stream-parse %d messages (%.1f MB JSON): %.1f s (traced), peak %.1f MB"
              % (N, size_mb, dt, peak / 1e6))
        self.assertLess(peak, size_mb * 1e6 / 4)


if __name__ == "__main__":
    unittest.main()
