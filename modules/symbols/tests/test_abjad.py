"""Tests for symbols/abjad.py and the number register symbols/numbers.json.

Run from modules/:  python3 -m unittest symbols.tests.test_abjad -v

Every abjad entry of numbers.json is recomputed twice: from its listed letters, and from its Arabic text
through abjad.letters(). Any mismatch with the entry's number fails.
"""
import json, os, unittest

from symbols import abjad

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(os.path.dirname(HERE), "numbers.json")
TRADITIONS = ("shared Islamic", "Twelver Shia", "Ismaili", "Sufi")
KINDS = {"abjad", "count", "date", "structure"}
CONFIDENCE = {"arithmetic", "attested", "common", "contested"}


def load():
    with open(REGISTER, encoding="utf-8") as f:
        return json.load(f)


def prime_factors(n):
    f, d = [], 2
    while d * d <= n:
        while n % d == 0:
            f.append(d)
            n //= d
        d += 1
    if n > 1:
        f.append(n)
    return f


class TestLetterTable(unittest.TestCase):
    def test_eastern_table(self):
        self.assertEqual(len(abjad.EASTERN), 28)
        self.assertEqual([v for _, v in abjad.EASTERN],
                         list(range(1, 10)) + list(range(10, 100, 10)) + list(range(100, 1001, 100)))
        self.assertEqual("".join(c for c, _ in abjad.EASTERN), "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ")

    def test_western_values(self):
        w = abjad.table("western")
        self.assertEqual(sorted(w.values()), sorted(abjad.EASTERN_VALUE.values()))
        self.assertEqual({c: w[c] for c in "صضسظغش"}, {"ص": 60, "ض": 90, "س": 300, "ظ": 800, "غ": 900, "ش": 1000})
        self.assertEqual(abjad.value("صبر"), 292)
        self.assertEqual(abjad.value("صبر", system="western"), 262)

    def test_register_table_matches_module(self):
        a = load()["abjad"]
        self.assertEqual([tuple(p) for p in a["eastern"]], abjad.EASTERN)
        self.assertEqual({c: (e, w) for c, e, w in a["western_differs"]},
                         {c: (abjad.EASTERN_VALUE[c], w) for c, w in abjad.WESTERN_DIFFERS.items()})
        self.assertEqual(a["order"].replace(" ", ""), "".join(c for c, _ in abjad.EASTERN))


class TestConventions(unittest.TestCase):
    def test_hamza_seats(self):
        self.assertEqual(abjad.value("أحد"), 13)
        self.assertEqual(abjad.value("إ"), 1)
        self.assertEqual(abjad.value("آ"), 1)
        self.assertEqual(abjad.value("ؤ"), 6)
        self.assertEqual(abjad.value("ئ"), 10)

    def test_standalone_hamza(self):
        self.assertEqual(abjad.value("سماء"), 60 + 40 + 1 + 1)
        self.assertEqual(abjad.value("سماء", hamza=0), 60 + 40 + 1)

    def test_ta_marbuta(self):
        self.assertEqual(abjad.value("فاطمة"), 135)
        self.assertEqual(abjad.value("فاطمة", ta_marbuta=400), 530)

    def test_alif_maqsura(self):
        self.assertEqual(abjad.value("موسى"), 40 + 6 + 60 + 10)

    def test_dagger_alif_shadda_and_vowels(self):
        bare, voweled = "الرحمن", "ٱلرَّحْمَٰنِ"
        self.assertEqual(abjad.value(bare), 329)
        self.assertEqual(abjad.value(voweled), 329)
        self.assertEqual(abjad.value(voweled, dagger_alif=True), 330)
        self.assertEqual(abjad.value(voweled, shadda=2), 529)

    def test_definite_article_and_sun_letters(self):
        self.assertEqual(abjad.value("الشمس"), 1 + 30 + 300 + 40 + 60)

    def test_presentation_forms_and_persian_variants(self):
        self.assertEqual(abjad.value("ﷲ"), 66)          # the single-character Allah ligature
        self.assertEqual(abjad.value("ﻻ"), 31)          # lam-alif ligature
        self.assertEqual(abjad.value("علی"), 110)            # Persian ya
        self.assertEqual(abjad.value("کل"), 50)              # Persian kaf

    def test_unknown_letter_raises(self):
        with self.assertRaises(ValueError):
            abjad.value("پ")

    def test_cli(self):
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            abjad.main(["بسم", "الله", "الرحمن", "الرحيم"])
        self.assertTrue(buf.getvalue().rstrip().endswith("786"))


class TestRegister(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()
        cls.numbers = cls.data["numbers"]

    def test_version(self):
        self.assertEqual(self.data["version"], self.data["changes"][-1]["version"])

    def test_ascending_and_unique(self):
        ns = [x["number"] for x in self.numbers]
        self.assertEqual(ns, sorted(set(ns)))

    def test_owner_numbers_present(self):
        ns = {x["number"] for x in self.numbers}
        self.assertTrue({12, 13, 313, 786} <= ns)

    def test_fields(self):
        for x in self.numbers:
            self.assertTrue(x["title"] and x["meanings"], x["number"])
            for m in x["meanings"]:
                where = f"{x['number']}: {m['meaning'][:40]}"
                self.assertTrue(m["meaning"] and m["source"], where)
                self.assertTrue(m["tradition"].startswith(TRADITIONS), where)
                self.assertIn(m["kind"], KINDS, where)
                self.assertIn(m["confidence"], CONFIDENCE, where)
                if m["confidence"] == "contested":
                    self.assertTrue(m.get("note"), f"{where}: a contested meaning must say how sources differ")
                if m["kind"] == "abjad":
                    self.assertIn(m.get("convention"), abjad.CONVENTIONS, where)

    def test_every_abjad_entry(self):
        checked = 0
        for x in self.numbers:
            n = x["number"]
            for m in x["meanings"]:
                if m["kind"] != "abjad":
                    continue
                with self.subTest(number=n, arabic=m["arabic"]):
                    listed = [tuple(p) for p in m["letters"]]
                    # 1. each listed letter carries its table value
                    for c, v in listed:
                        self.assertEqual(abjad.EASTERN_VALUE[c], v, f"{n}: letter {c} listed as {v}")
                    # 2. the listed letters sum to the number
                    self.assertEqual(sum(v for _, v in listed), n, f"{n}: listed letters sum to {sum(v for _, v in listed)}")
                    # 3. the Arabic text, read by the module, gives the same letters and the same number
                    self.assertEqual(abjad.letters(m["arabic"], m["convention"]), listed, f"{n}: letters differ from the Arabic text")
                    self.assertEqual(abjad.value(m["arabic"], m["convention"]), n, f"{n}: Arabic text sums to {abjad.value(m['arabic'])}")
                    checked += 1
        self.assertGreaterEqual(checked, 10)

    def test_basmala_has_19_letters(self):
        x = next(x for x in self.numbers if x["number"] == 19)
        m = next(m for m in x["meanings"] if m.get("arabic") == "بسم الله الرحمن الرحيم")
        self.assertEqual(len(abjad.letters(m["arabic"])), 19)

    def test_fourteen_letter_saying(self):
        x = next(x for x in self.numbers if x["number"] == 14)
        m = next(m for m in x["meanings"] if m.get("arabic"))
        used = {c for c, _ in abjad.letters(m["arabic"])}
        listed = {c for c, _ in m["letters"]}
        self.assertEqual(len(listed), 14)
        self.assertEqual(used, listed)

    def test_arithmetic(self):
        for x in self.numbers:
            n, a = x["number"], x["arithmetic"]
            with self.subTest(number=n):
                f = prime_factors(n)
                self.assertEqual(a["factors"], f)
                self.assertEqual(a["prime"], len(f) == 1)
                self.assertEqual(a["digit_sum"], sum(map(int, str(n))))
                self.assertEqual(a["prime"], "prime" in a["notable"])


if __name__ == "__main__":
    unittest.main()
