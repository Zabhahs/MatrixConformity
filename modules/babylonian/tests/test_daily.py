"""babylonian.daily on the stub driver, with "today" pinned to 2026-12-10 at Seattle and at Babylon."""
import subprocess, sys, unittest

from babylonian.daily import sky_of_day
from babylonian.tests.test_babylonian import STUB

SEATTLE = ("2026-12-10", "America/Los_Angeles", 47.6, -122.3)


def drv(*a):
    return subprocess.run([sys.executable, STUB, "unused", *map(str, a)], capture_output=True, text=True,
                          check=True).stdout


class SkyOfDay(unittest.TestCase):
    def test_evening_reading_without_omens(self):
        r = sky_of_day(*SEATTLE, drv)
        for k in ("omens", "profile", "observation", "birth", "name", "beside_your_birth"):
            self.assertNotIn(k, r)
        self.assertEqual((r["input_level"], r["reading_local"]), ("full", "2026-12-10T17:17"))
        self.assertEqual(r["rise_set"]["sun_set"], "2026-12-11T00:18Z")  # the reading is an hour later
        self.assertEqual(r["reading_utc"], "2026-12-11T01:18Z")
        c = r["calendar"]
        self.assertEqual((c["month"], c["day"], c["computed_at"]), ("Kislimu", 1, "place"))
        self.assertIsNotNone(r["moon_star"])

    def test_no_place_is_read_at_babylon(self):
        r = sky_of_day("2026-12-10", None, None, None, drv)
        self.assertEqual((r["input_level"], r["calendar"]["computed_at"], r["reading_local"]),
                         ("date", "Babylon", None))
        self.assertNotIn("omens", r)

    def test_beside_your_birth(self):
        natal = {"babylonian.moon_sign": "Pabilsag", "babylonian.positions.Saturn": {"sign": "Tails"},
                 "babylonian.positions.Mars": {"sign": "Crab"}, "babylonian.month": "Kislimu", "babylonian.day": 1,
                 "babylonian.calendar.intercalary": False}
        b = sky_of_day(*SEATTLE, drv, natal)["beside_your_birth"]
        self.assertEqual((b["natal_moon_sign"], b["moon_in_natal_sign"], b["birth_day"]), ("Pabilsag", True, True))
        self.assertEqual(b["planets_in_natal_signs"], [{"body": "Saturn", "sign": "Tails"}])
        b = sky_of_day(*SEATTLE, drv, {**natal, "babylonian.day": 2})["beside_your_birth"]
        self.assertFalse(b["birth_day"])
        b = sky_of_day(*SEATTLE, drv, {})["beside_your_birth"]
        self.assertEqual((b["moon_in_natal_sign"], b["birth_day"], b["planets_in_natal_signs"]), (None, None, []))


if __name__ == "__main__":
    unittest.main()
