"""The Babylonian sky rules (rules/babylonian.json; docs/modules/babylonian.md): they fire on the
Babylonian samples and engine fixtures, quote the omen tablets verbatim, and fire beside the Jyotish
rules when a Jyotish chart exists too (the two readings complement each other, implementation_plan.md D7)."""
import json
import os
import re
import unittest

from insights import engine, keys, profile

from .helpers import (BAB_DATE, BAB_ECLIPSE, BAB_PLACE, MODULES, SAMPLE_BAB, SAMPLE_BAB_PLACE, SAMPLE_FULL,
                      SAMPLE_JYOTISH, fired, load_json, rules, run)

OMENS = os.path.join(MODULES, "babylonian", "data", "omens.json")
BAB_RULES = {"BAB-SKY", "BAB-MONTH", "BAB-VISIBILITY", "BAB-ECLIPSE", "BAB-OMEN-PLACE", "BAB-OMEN-COME-FORTH",
             "BAB-OMEN-SIGN-PLACE", "BAB-OMEN-SIGN-REGION", "NEXT-BABYLONIAN-TO-JYOTISH"}


def user_text(a):
    return " ".join([a["title"], a["text"]] + a["actions"])


def with_jyotish(path):
    data = load_json(path)
    data["modules"]["jyotish"] = load_json(SAMPLE_JYOTISH)["modules"]["jyotish"]
    return data


def full_with_babylonian():
    """sample_full with a full-level Babylonian reading (the date + place fixture with the time given)."""
    data = load_json(SAMPLE_FULL)
    b = load_json(BAB_PLACE)["modules"]["babylonian"]
    b["observation"].update(confidence=0.55, items_answered=3, input_level="full")
    b["values"]["babylonian.input_level"] = "full"
    data["modules"]["babylonian"] = b
    return data


class TestRuleFile(unittest.TestCase):
    def test_the_rules_exist_in_their_own_file(self):
        rs = {r["id"]: r for r in rules()[0]}
        for rid in BAB_RULES:
            self.assertEqual(rs[rid]["_file"], "babylonian.json", rid)
            self.assertEqual(rs[rid]["modules"], ["babylonian"], rid)
            self.assertTrue(all(k.startswith("babylonian.") for k in rs[rid]["requires"]), rid)
        self.assertEqual(rs["NEXT-BABYLONIAN-TO-JYOTISH"]["group"], "next_step")

    def test_calanus_is_not_in_the_reading(self):
        """Decision D5: Calanus stays in the research and module documents, out of the subject's reading."""
        rs, tables, _ = rules()
        for r in rs:
            for _, text in keys.user_strings(r):
                self.assertNotIn("Calanus", text, r["id"])
        for name, tab in tables.items():
            self.assertNotIn("Calanus", json.dumps(tab, ensure_ascii=False), name)


class TestOmenTable(unittest.TestCase):
    """bab_omen holds each omen of modules/babylonian/data/omens.json as protasis and apodosis, verbatim;
    only the translation's numerals are written as words (docs/modules/insights.md 10.1)."""

    @classmethod
    def setUpClass(cls):
        with open(OMENS, encoding="utf-8") as f:
            cls.omens = json.load(f)["omens"]
        cls.tables = rules()[1]

    def test_every_omen_has_its_text_and_family(self):
        for o in self.omens:
            self.assertIn(o["id"], self.tables["bab_omen"])
            self.assertIn(self.tables["bab_omen_family"][o["id"]], ("place", "come_forth", "sign_place", "sign_region"))
        self.assertEqual(set(self.tables["bab_omen"]), {o["id"] for o in self.omens})

    def test_texts_are_verbatim(self):
        for o in self.omens:
            src = o["protasis"] + " " + o["apodosis"]
            want = re.sub(r"\d+", lambda m: engine.number_words(int(m.group())), src)
            self.assertEqual(self.tables["bab_omen"][o["id"]], want, o["id"])
        self.assertIn("(then his life? will be) brave, lordly …………", self.tables["bab_omen"]["TCL6-14-OBV31-MERCURY"])
        self.assertIn("exceptionally (?) calm", self.tables["bab_omen"]["TCL6-14-OBV30-VENUS"])
        self.assertIn("at thirty he will have sons", self.tables["bab_omen"]["TCL6-14-PLACE-GREATONE"])

    def test_families_follow_the_sources(self):
        fam = self.tables["bab_omen_family"]
        for o in self.omens:
            src = o["source"]["text"]
            want = "place" if src.startswith("MLC 2190") else "sign_region" if src.startswith("LBAT 1593") else None
            if o["condition"]["type"] == "sign" and src.startswith("TCL"):
                want = "sign_place"
            elif src.startswith("TCL"):
                want = "come_forth"
            self.assertEqual(fam[o["id"]], want, o["id"])


class TestDateOnly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample = fired(run(SAMPLE_BAB))
        cls.fix = fired(run(BAB_DATE))

    def test_rules_fire_on_the_sample(self):
        for rid in ("BAB-SKY", "BAB-MONTH", "BAB-ECLIPSE", "BAB-VISIBILITY", "NEXT-BABYLONIAN-TO-JYOTISH"):
            self.assertIn(rid, self.sample)
            self.assertIn(rid, self.fix)

    def test_sky_in_the_horoscopes_order_with_two_moon_signs(self):
        t = self.fix["BAB-SKY"]["text"]
        pos = [t.index(g) for g in ("Sîn", "Šamaš", "Marduk", "Ištar", "Nabû", "Ninurta", "Nergal")]
        self.assertEqual(pos, sorted(pos))
        self.assertTrue(t.startswith("That day Sîn (the Moon) stood in the Goat-fish (SUḪUR.MÁŠ, Capricorn) or the "
                                     "Great One (GU.LA, Aquarius), passing from the one into the other"), t)
        self.assertIn("no ascendant and no houses", t)

    def test_month_and_day(self):
        # the 50-hour date-only window covers three Babylonian days (calendar.dates)
        self.assertIn("on 2, 3 or 4 Ṭebētu, year 2300 of the Seleucid Era", self.fix["BAB-MONTH"]["text"])
        self.assertIn("sunset at Babylon", self.fix["BAB-MONTH"]["text"])

    def test_eclipse_land_and_jupiter_absent(self):
        t = self.fix["BAB-ECLIPSE"]["text"]
        self.assertIn("an annular eclipse of the sun on 29 Ṭebētu (26 January 1990), which passed by unseen at Babylon", t)
        self.assertIn("In Enūma Anu Enlil an eclipse in Ṭebētu concerns Elam.", t)
        self.assertIn("Jupiter was not present in it.", t)
        self.assertEqual(self.fix["BAB-ECLIPSE"]["status"], "proposed")

    def test_invisible_planets_in_the_horoscopes_idiom(self):
        self.assertEqual(self.fix["BAB-VISIBILITY"]["text"], "Ninurta (Saturn), which had set, was invisible.")
        self.assertEqual(self.sample["BAB-VISIBILITY"]["text"],
                         "Nabû (Mercury) and Ninurta (Saturn), which had set, were invisible.")

    def test_place_omens_introduced_by_the_place(self):
        t = self.fix["BAB-OMEN-PLACE"]["text"]
        self.assertIn("Marduk (Jupiter) in the Great Twins (MAŠ.TAB.BA.GAL.GAL, Gemini): “The place of Jupiter: "
                      "(the native's life[?] will be) prosperous, at peace(?); his wealth will be long-lasting, "
                      "long days (i.e., life).”", t)
        self.assertIn("“If (the moon) sets its face from the middle toward positive latitude, prosperity (and) "
                      "greatness.”", t)
        self.assertNotIn("BAB-OMEN-SIGN-PLACE", self.fix)  # the Moon's sign is uncertain by date alone

    def test_sample_omen_ids_render(self):
        """The visualizer samples carry the MLC 2190 place-of ids: the place card renders; the sign omens
        stay out because the sample's Moon sign is uncertain."""
        self.assertIn("BAB-OMEN-PLACE", self.sample)
        self.assertIn("“The place of Jupiter:", self.sample["BAB-OMEN-PLACE"]["text"])
        for rid in ("BAB-OMEN-SIGN-PLACE", "BAB-OMEN-SIGN-REGION"):
            self.assertNotIn(rid, self.sample)

    def test_next_step_names_what_is_missing(self):
        a = self.fix["NEXT-BABYLONIAN-TO-JYOTISH"]
        self.assertEqual(a["title"], "Add your birth time and place for the Jyotish reading")
        self.assertIn("It stands beside this one: the two readings complement each other", a["text"])
        self.assertNotIn("takes the place", a["text"])

    def test_birth_data_is_not_an_unfinished_exam(self):
        """items_answered and confidence of the Babylonian reading count the birth data given."""
        for rid in ("NEXT-INCOMPLETE", "NEXT-CONFIDENCE-LOW"):
            self.assertNotIn(rid, self.sample)

    def test_jyotish_listed_as_the_exam_that_adds(self):
        exams = [u["exam"] for u in run(SAMPLE_BAB)["unlock"]]
        self.assertIn("Jyotish (birth date, time and place)", exams)
        self.assertNotIn("Babylonian sky (birth date, and place if known)", exams)


class TestPlaceAndEclipse(unittest.TestCase):
    def test_date_and_place(self):
        f = fired(run(BAB_PLACE))
        self.assertTrue(BAB_RULES - {"BAB-VISIBILITY"} <= set(f) | {"BAB-VISIBILITY"})
        self.assertIn("That day Sîn (the Moon) stood in the Great One (GU.LA, Aquarius); Šamaš", f["BAB-SKY"]["text"])
        self.assertIn("“If a child is born when Mercury has come forth, (then his life? will be) brave, lordly …………”",
                      f["BAB-OMEN-COME-FORTH"]["text"])
        self.assertIn("“The place of Aquarius: at thirty he will have sons; death by water”.", f["BAB-OMEN-SIGN-PLACE"]["text"])
        self.assertIn("“Born in the region of Aquarius: … death of (their) destiny,”", f["BAB-OMEN-SIGN-REGION"]["text"])
        self.assertEqual(f["BAB-OMEN-SIGN-REGION"]["status"], "proposed")
        self.assertEqual(f["NEXT-BABYLONIAN-TO-JYOTISH"]["title"], "Add your birth time for the Jyotish reading")
        self.assertIn("sunset at your birthplace", f["BAB-MONTH"]["text"])
        self.assertIn("BAB-SKY", fired(run(SAMPLE_BAB_PLACE)))

    def test_jupiter_present_quotes_the_series(self):
        a = fired(run(BAB_ECLIPSE))["BAB-ECLIPSE"]
        self.assertIn("a total eclipse of the moon on 13 Šabāṭu (9 February 1990)", a["text"])
        self.assertIn("concerns Amurru, the Westland.", a["text"])
        self.assertIn("Jupiter was present in that eclipse. The omen series, as the scholar Akkullanu quoted it to "
                      "the king of Assyria, reads: “If during the eclipse, Jupiter stands there: well-being for the "
                      "king, a famous noble will die in his stead.”", a["text"])
        self.assertIn("SAA 10 90", a["basis"])


class TestBesideJyotish(unittest.TestCase):
    """The Babylonian rules fire beside the Jyotish rules when both readings exist (D7: complement)."""

    def test_both_rule_sets_fire_with_a_jyotish_chart(self):
        for path in (SAMPLE_BAB, BAB_DATE, BAB_PLACE, BAB_ECLIPSE):
            alone = set(fired(run(path))) & BAB_RULES
            snap = profile.Snapshot(with_jyotish(path))
            self.assertFalse(hasattr(snap, "superseded"))
            res = engine.run(snap, *rules())
            f = fired(res)
            self.assertIn("JY-MD", f)
            self.assertIn("BAB-SKY", f, path)
            # the next step offers Jyotish only while it is absent
            self.assertEqual(set(f) & BAB_RULES, alone - {"NEXT-BABYLONIAN-TO-JYOTISH"}, path)
            exams = [u["exam"] for u in res["unlock"]]
            self.assertFalse(any(e.startswith("Babylonian") for e in exams), exams)

    def test_jyotish_rules_outrank_babylonian_rules_on_a_full_profile(self):
        """Ranking uses key fidelity: the full Jyotish reading (confidence 1.0) leads the full Babylonian one
        (0.55), so every Jyotish card ranks above every Babylonian card. sample_full carries its own full
        Babylonian reading (the real engine run for the same birth) beside Jyotish."""
        self.assertEqual(load_json(SAMPLE_FULL)["modules"]["babylonian"]["observation"]["input_level"], "full")
        for data in (full_with_babylonian(), load_json(SAMPLE_FULL)):
            res = engine.run(profile.Snapshot(data), *rules())
            f = fired(res)
            jy = [a["rank"] for i, a in f.items() if i.startswith("JY-")]
            bab = [a["rank"] for i, a in f.items() if i in BAB_RULES]
            self.assertTrue(jy and bab)
            self.assertIn("BAB-SKY", f)
            self.assertNotIn("NEXT-BABYLONIAN-TO-JYOTISH", f)
            self.assertGreater(min(jy), max(bab))

    def test_full_profile_without_a_babylonian_reading(self):
        """A Jyotish profile with no Babylonian reading stored (sample_full with its Babylonian reading
        taken out, and the Jyotish-only sample): the Babylonian rules are skipped and the Babylonian
        reading is listed as what would add them."""
        full = load_json(SAMPLE_FULL)
        del full["modules"]["babylonian"]
        for data in (full, load_json(SAMPLE_JYOTISH)):
            res = engine.run(profile.Snapshot(data), *rules())
            self.assertFalse(BAB_RULES & set(fired(res)))
            sk = {s["id"]: s for s in res["skipped"]}
            self.assertEqual(sk["BAB-SKY"]["unlocked_by"], ["Babylonian sky (birth date, and place if known)"])


class TestNoDigits(unittest.TestCase):
    def test_rendered_text_digits_are_dates_only(self):
        months = "|".join(rules()[1]["bab_month"].values())
        bab_date = re.compile(r"\b(?:\d{1,2}, )*(?:\d{1,2} or )?\d{1,2} (?:%s)(?: II)?(?:, year \d+ of the Seleucid Era)?" % months)
        greg = re.compile(r"\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|"
                          r"November|December) \d{4}\b")
        for path in (SAMPLE_BAB, SAMPLE_BAB_PLACE, BAB_DATE, BAB_PLACE, BAB_ECLIPSE):
            for rid, a in fired(run(path)).items():
                t = greg.sub("", bab_date.sub("", user_text(a)))
                self.assertEqual(re.findall(r"\d", t), [], (rid, t))


if __name__ == "__main__":
    unittest.main()
