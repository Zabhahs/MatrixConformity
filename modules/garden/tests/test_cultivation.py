"""The meters, the ladder and the maxim. Run from modules/: python -m unittest discover -s garden/tests -t . -v"""
import datetime as dt
import unittest

import jsonschema

from garden import cultivation as C
from visualizer.resolver import garden as layer


def run(start, n):
    return [(dt.date.fromisoformat(start) + dt.timedelta(days=i)).isoformat() for i in range(n)]


class Meters(unittest.TestCase):
    def test_streak_breaks_and_total_never_falls(self):
        days = run("2026-01-30", 4)  # over a month's end
        self.assertEqual((C.total(days), C.streak(days, "2026-02-02")), (4, 4))
        self.assertEqual(C.streak(days, "2026-02-03"), 4)  # today not yet recorded
        self.assertEqual((C.total(days), C.streak(days, "2026-02-04")), (4, 0))
        days.append("2026-02-09")
        self.assertEqual((C.total(days), C.streak(days, "2026-02-09")), (5, 1))

    def test_ladder_of_one_year(self):
        ladder = layer.load()["levels"]
        self.assertEqual([r["days"] for r in ladder], [7, 30, 90, 180, 365])
        self.assertIsNone(C.level(6, ladder)[0])
        self.assertEqual(C.level(7, ladder)[0]["number"], 1)
        self.assertEqual(C.level(7, ladder)[1]["days"], 30)
        self.assertEqual((C.level(400, ladder)[0]["number"], C.level(400, ladder)[1]), (5, None))


class Maxims(unittest.TestCase):
    def test_the_file_fits_its_schema_and_holds_what_the_owner_wrote(self):
        data = C.load_maxims()
        jsonschema.validate(data["maxims"], data["schema"])
        if not data["maxims"]:
            self.assertIsNone(C.maxim(data, "2026-01-01", "2026-01-01"))

    def test_order(self):
        data = {"counted_from": "first_day", "maxims": ["a", "b", "c"]}
        self.assertEqual([C.maxim(data, "2026-01-01", d) for d in run("2026-01-01", 4)], ["a", "b", "c", "a"])
        data["counted_from"] = "date"
        self.assertEqual(C.maxim(data, "2026-01-01", "2026-03-05"), C.maxim(data, "2025-06-01", "2026-03-05"))


if __name__ == "__main__":
    unittest.main()
