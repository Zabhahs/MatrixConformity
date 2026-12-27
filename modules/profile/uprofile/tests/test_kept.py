"""What the tests build once and copy (kept.py): made once, never half made, and never the one of another source."""
import os
import tempfile
import unittest
from unittest import mock

from uprofile.tests import kept


class Kept(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = d.name
        p = mock.patch.dict(os.environ, MC_TEST_KEPT=os.path.join(self.dir, "kept"))
        p.start()
        self.addCleanup(p.stop)

    def test_made_once_and_a_build_that_fails_is_not_kept(self):
        def fails(folder):
            open(os.path.join(folder, "half"), "w").close()
            raise ValueError("down")
        with self.assertRaises(ValueError):
            kept.folder("x", fails)
        made = []
        first = kept.folder("x", made.append)
        self.assertEqual((kept.folder("x", made.append), len(made), os.listdir(first)), (first, 1, []))

    def test_the_digest_follows_every_source_file(self):
        seen = set()
        for path in ("server/examrunner/app.py", "server/tests/popgen.py", "modules/exams/definitions/x.json", "docs/rulings.json"):
            f = os.path.join(self.dir, path)
            os.makedirs(os.path.dirname(f), exist_ok=True)
            for text in ("1", "2"):  # a new file, then the same file changed
                with open(f, "w") as out:
                    out.write(text)
                seen.add(kept.digest(self.dir))
        self.assertEqual(len(seen), 8)


if __name__ == "__main__":
    unittest.main()
