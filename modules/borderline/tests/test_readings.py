"""borderline/readings.py reads the scorer's settings as the scorer does on each run (essence.md section 3.1):
a change to the rulings file shows in worked-out readings without a restart."""
import os
import shutil
import tempfile
import unittest
from unittest import mock

from borderline import readings, rulings


class SettingsFollowTheFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.path = os.path.join(self.tmp, "rulings.json")
        if os.path.exists(rulings.RULINGS_PATH):
            shutil.copy(rulings.RULINGS_PATH, self.path)
        else:
            with open(self.path, "w", encoding="utf-8") as f:
                f.write("{}")
        readings._CACHE.clear()
        self.addCleanup(readings._CACHE.clear)

    def test_read_again_when_the_rulings_file_changes(self):
        real = readings.scorer.prepared
        with mock.patch.object(rulings, "RULINGS_PATH", self.path), \
                mock.patch.object(readings.scorer, "prepared", side_effect=lambda *a, **k: real(*a, **k)) as prep:
            first = readings._setup()
            readings._setup()
            self.assertEqual(prep.call_count, 1)  # unchanged files: read once
            st = os.stat(self.path)
            os.utime(self.path, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 9))
            again = readings._setup()
            self.assertEqual(prep.call_count, 2)  # the rulings file changed: read again
            self.assertEqual(again[0], first[0])


if __name__ == "__main__":
    unittest.main()
