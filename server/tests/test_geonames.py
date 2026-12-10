"""The local GeoNames geocoder (built from the committed fixture), local time -> UTC (DST ambiguity
and gaps, historic offsets) and the birth-data route on top of them. No network."""
import json
import os
import shutil
import sqlite3
import tempfile
import unittest

from tests import helpers as H
from examrunner import birthtime, geo
from examrunner import geonames_import as gi
from examrunner.app import App

FIXTURE = os.path.join(H.HERE, "fixtures", "geonames")


def build_fixture_db(tmp):
    path = os.path.join(tmp, "geonames.sqlite")
    gi.build(path, FIXTURE, "test fixture")
    return path


class Import(unittest.TestCase):
    def setUp(self):
        self.tmp = H.tempdir(self)

    def test_build_tables_and_fts(self):
        path = build_fixture_db(self.tmp)
        c = sqlite3.connect(path)
        self.addCleanup(c.close)
        cols = [r[1] for r in c.execute("PRAGMA table_info(places)")]
        for k in ("geonameid", "name", "asciiname", "admin1", "country", "country_code", "population", "lat", "lon",
                  "timezone"):
            self.assertIn(k, cols)
        sql = c.execute("SELECT sql FROM sqlite_master WHERE name = 'places_fts'").fetchone()[0]
        self.assertIn("fts5", sql)
        self.assertIn("remove_diacritics 2", sql)
        n = c.execute("SELECT COUNT(*) FROM places").fetchone()[0]
        self.assertGreaterEqual(n, 100)
        self.assertEqual(c.execute("SELECT value FROM meta WHERE key = 'rows'").fetchone()[0], str(n))
        r = c.execute("SELECT admin1, country, timezone FROM places WHERE geonameid = 1275339").fetchone()
        self.assertEqual(r, ("Maharashtra", "India", "Asia/Kolkata"))

    def test_build_from_zip_and_cut_fixture(self):
        src = os.path.join(self.tmp, "dump")
        os.makedirs(src)
        import zipfile
        with zipfile.ZipFile(os.path.join(src, "cities1000.zip"), "w") as z:
            z.write(os.path.join(FIXTURE, "cities1000.txt"), "cities1000.txt")
        for f in ("admin1CodesASCII.txt", "countryInfo.txt"):
            shutil.copy(os.path.join(FIXTURE, f), src)
        self.assertGreaterEqual(gi.build(os.path.join(self.tmp, "z.sqlite"), src), 100)
        ids = os.path.join(self.tmp, "ids.txt")
        with open(ids, "w") as f:
            f.write("# two\n2988507\n4717560\n")
        out = os.path.join(self.tmp, "cut")
        self.assertEqual(gi.main(["fixture", "--src", src, "--ids", ids, "--out", out]), 0)
        with open(os.path.join(out, "admin1CodesASCII.txt")) as f:
            self.assertEqual(sorted(ln.split("\t")[0] for ln in f), ["FR.11", "US.TX"])

    def test_download_uses_the_three_files(self):
        got = []

        class R:
            def __init__(self, url):
                got.append(url)
                self.b = open(os.path.join(FIXTURE, "cities1000.txt"), "rb")

            def read(self, *a):
                return self.b.read(*a)

            def __enter__(self):
                return self

            def __exit__(self, *a):
                self.b.close()

        gi.download(os.path.join(self.tmp, "dl"), "https://geonames.test/", opener=R)
        self.assertEqual(got, ["https://geonames.test/" + f for f in gi.FILES])

    def test_missing_db_says_how_to_build(self):
        with self.assertRaises(geo.GeoError) as e:
            geo.GeoNamesLocal(os.path.join(self.tmp, "none.sqlite"))
        self.assertIn("geonames_import build", str(e.exception))


class Search(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.g = geo.GeoNamesLocal(build_fixture_db(cls.tmp))

    @classmethod
    def tearDownClass(cls):
        cls.g.close()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def ids(self, q, limit=8):
        return [r["geonameid"] for r in self.g.search(q, limit)]

    def test_result_shape(self):
        r = self.g.search("Mumbai")[0]
        self.assertEqual(r["name"], "Mumbai, Maharashtra, India")
        self.assertEqual((r["tz"], r["geonameid"], r["country_code"], r["source"]), ("Asia/Kolkata", 1275339, "IN", "geonames"))
        self.assertAlmostEqual(r["lat"], 19.07, places=1)
        self.assertAlmostEqual(r["lon"], 72.88, places=1)

    def test_population_orders_equal_names(self):
        self.assertEqual(self.ids("Paris")[:3], [2988507, 4717560, 4647963])
        self.assertEqual(self.ids("Springfield"), [4409896, 4951788, 4250542])

    def test_exact_name_beats_population(self):
        # "York" also matches New York City (alternate name "New York", 8.8 million), but York is exact
        self.assertEqual(self.ids("York")[:2], [2633352, 5128581])

    def test_prefix_on_last_token(self):
        self.assertEqual(self.ids("mum")[0], 1275339)
        self.assertEqual(self.ids("new yo")[0], 5128581)
        self.assertEqual(self.ids("frankf"), [2925533, 2925535])

    def test_accent_and_case_folding(self):
        for q in ("zurich", "ZÜRICH", "Zuerich"):
            self.assertEqual(self.ids(q)[0], 2657896, q)
        self.assertEqual(self.ids("koln")[0], 2886242)
        self.assertEqual(self.ids("Köln")[0], 2886242)
        self.assertEqual(self.ids("sao paulo")[0], 3448439)
        self.assertEqual(self.ids("REYKJAVIK")[0], 3413829)
        self.assertEqual(self.ids("cordoba")[:2], [3860259, 2519240])
        self.assertEqual(self.g.search("Malaga")[0]["name"], "Málaga, Andalusia, Spain")

    def test_alternate_names(self):
        self.assertEqual(self.ids("Bombay")[0], 1275339)
        self.assertEqual(self.ids("Calcutta")[0], 1275004)
        self.assertEqual(self.ids("Cologne")[0], 2886242)
        self.assertEqual(self.ids("Москва")[0], 524901)

    def test_city_region(self):
        self.assertEqual(self.ids("Paris, Texas"), [4717560])
        self.assertEqual(self.ids("Paris, TN"), [4647963])
        self.assertEqual(self.ids("Springfield, MA"), [4951788])
        self.assertEqual(self.ids("Springfield, Missouri"), [4409896])
        self.assertEqual(self.ids("London, Ontario"), [6058560])
        self.assertEqual(self.ids("Perth, Scotland"), [2640358])

    def test_city_country(self):
        self.assertEqual(self.ids("Paris, France"), [2988507])
        self.assertEqual(self.ids("Paris, US"), [4717560, 4647963])
        self.assertEqual(self.ids("Paris, USA"), [4717560, 4647963])
        self.assertEqual(self.ids("London, UK"), [2643743])
        self.assertEqual(self.ids("Sydney, Canada"), [6354908])
        self.assertEqual(self.ids("Hyderabad, Pakistan"), [1176734])
        self.assertEqual(self.ids("Valencia, Venezuela"), [3625549])
        self.assertEqual(self.ids("Moscow, Idaho, United States"), [5601538])

    def test_display_drops_a_repeated_part(self):
        self.assertEqual(self.g.search("Sao Paulo")[0]["name"], "São Paulo, Brazil")

    def test_no_match_and_empty(self):
        self.assertEqual(self.g.search("xyzzy"), [])
        self.assertEqual(self.g.search(""), [])
        self.assertEqual(self.g.search(" , ,"), [])
        self.assertEqual(self.g.search('"*) OR (x'), [])

    def test_limit_and_get(self):
        self.assertEqual(len(self.g.search("s", limit=3)), 3)
        self.assertEqual(self.g.get(2988507)["name"], "Paris, Île-de-France, France")
        self.assertIsNone(self.g.get(1))


class LocalToUTC(unittest.TestCase):
    def test_plain(self):
        r = birthtime.to_utc("1990-01-01", "12:00", "America/Los_Angeles")
        self.assertEqual((r["utc"], r["utc_offset"], r["offset_source"], r["time_check"]),
                         ("1990-01-01T20:00Z", "-08:00", "tzdb", "ok"))

    def test_fall_back_is_ambiguous(self):
        with self.assertRaises(birthtime.AmbiguousTime) as e:
            birthtime.to_utc("2021-11-07", "01:30", "America/New_York")
        self.assertEqual(e.exception.candidates, [
            {"fold": 0, "utc": "2021-11-07T05:30Z", "utc_offset": "-04:00"},
            {"fold": 1, "utc": "2021-11-07T06:30Z", "utc_offset": "-05:00"}])
        r = birthtime.to_utc("2021-11-07", "01:30", "America/New_York", fold=1)
        self.assertEqual((r["utc"], r["utc_offset"], r["offset_source"]), ("2021-11-07T06:30Z", "-05:00", "tzdb_fold"))
        with self.assertRaises(birthtime.AmbiguousTime):  # Europe, last Sunday of October
            birthtime.to_utc("2020-10-25", "02:30", "Europe/Berlin")

    def test_spring_forward_gap_is_flagged_and_shifted(self):
        r = birthtime.to_utc("2021-03-14", "02:30", "America/New_York")
        self.assertEqual((r["time_check"], r["shifted_time"], r["utc"], r["utc_offset"]),
                         ("nonexistent", "03:30", "2021-03-14T07:30Z", "-05:00"))
        r = birthtime.to_utc("2020-03-29", "01:15", "Europe/London")
        self.assertEqual((r["time_check"], r["shifted_time"], r["utc"]), ("nonexistent", "02:15", "2020-03-29T01:15Z"))

    def test_manual_override(self):
        r = birthtime.to_utc("2021-11-07", "01:30", "America/New_York", utc_offset="-04:00")
        self.assertEqual((r["utc"], r["utc_offset"], r["offset_source"]), ("2021-11-07T05:30Z", "-04:00", "manual"))
        r = birthtime.to_utc("1950-01-01", "12:00", "Asia/Kolkata", utc_offset="UTC+5:30")
        self.assertEqual(r["utc"], "1950-01-01T06:30Z")
        with self.assertRaises(birthtime.BirthTimeError):
            birthtime.to_utc("1950-01-01", "12:00", "Asia/Kolkata", utc_offset="Europe/Paris")
        with self.assertRaises(birthtime.BirthTimeError):
            birthtime.to_utc("1950-01-01", "12:00", "Asia/Kolkata", utc_offset="+15:00")

    def test_historic_offsets(self):
        cases = [
            ("1945-06-01", "12:00", "Asia/Kolkata", "+06:30"),    # Indian war time, 1942-09-01 .. 1945-10-14
            ("1946-06-01", "12:00", "Asia/Kolkata", "+05:30"),
            ("1944-06-06", "12:00", "Europe/London", "+02:00"),   # British double summer time
            ("1944-01-15", "12:00", "Europe/London", "+01:00"),   # wartime summer time kept through winter
            ("1945-06-01", "12:00", "Europe/Berlin", "+03:00"),   # Berlin, Soviet-ordered time, 1945
            ("1942-08-01", "12:00", "Europe/Paris", "+02:00"),    # occupied Paris on German summer time
            ("1985-07-13", "06:30", "Australia/Sydney", "+10:00"),
        ]
        for date, time, tz, off in cases:
            self.assertEqual(birthtime.to_utc(date, time, tz)["utc_offset"], off, (date, tz))

    def test_engine_tz(self):
        self.assertEqual(birthtime.engine_tz("Asia/Kolkata", birthtime.to_utc("1945-06-01", "12:00", "Asia/Kolkata")),
                         "Asia/Kolkata")
        conv = birthtime.to_utc("2021-11-07", "01:30", "America/New_York", fold=0)
        self.assertEqual(birthtime.engine_tz("America/New_York", conv), "UTC-04:00")

    def test_engine_reads_fixed_offsets(self):
        from jyotish.jyotish import parse_tz, resolve_local
        import datetime as dt
        r = resolve_local(dt.datetime(2021, 11, 7, 1, 30), parse_tz("UTC-04:00"))
        self.assertEqual((r["status"], r["candidates"][0]["utc"]), ("ok", dt.datetime(2021, 11, 7, 5, 30)))
        self.assertEqual(parse_tz("+05:30").utcoffset(None), dt.timedelta(hours=5, minutes=30))


class BirthRoute(unittest.TestCase):
    """PUT /api/me/birth with the GeoNames geocoder over the fixture (no network)."""

    def setUp(self):
        tmp = H.tempdir(self)
        cfg = H.config(tmp)
        cfg.geocoder, cfg.geonames_db, cfg.geonames_build = "geonames", build_fixture_db(tmp), False
        cfg.timezone_provider = "timezonefinder"
        self.app = App(cfg, http=H.FakeHTTP())
        self.addCleanup(self.app.db.close)
        self.addCleanup(self.app.geo.close)
        self.n = 0

    def login(self):
        self.n += 1
        st, out = self.call("POST", "/api/auth/dev", {"subject": "geo%d" % self.n})
        self.token = out["token"]

    def call(self, method, path, body=None, query=None):
        headers = {"Authorization": "Bearer " + self.token} if getattr(self, "token", None) else {}
        raw = json.dumps(body).encode() if body is not None else b""
        return self.app.dispatch(method, path, query or {}, headers, raw, "application/json")

    def subject_values(self):
        uid = self.app.db.q("SELECT subject_uid FROM account ORDER BY id DESC LIMIT 1")[0][0]
        return self.app.store.snapshot(uid)["modules"]["subject"]["values"]

    def test_geocode_route(self):
        self.login()
        st, out = self.call("GET", "/api/geocode", query={"q": "paris, texas", "limit": "3"})
        self.assertEqual(st, 200, out)
        self.assertEqual([(r["name"], r["tz"], r["geonameid"]) for r in out["results"]],
                         [("Paris, Texas, United States", "America/Chicago", 4717560)])

    def test_query_stores_geonames_fields(self):
        self.login()
        st, b = self.call("PUT", "/api/me/birth", {"date": "1945-06-01", "time": "12:00", "place": {"query": "Calcutta"}})
        self.assertEqual(st, 200, b)
        self.assertEqual((b["place_name"], b["tz"], b["geonameid"], b["utc"], b["utc_offset"]),
                         ("Kolkata, West Bengal, India", "Asia/Kolkata", 1275004, "1945-06-01T05:30Z", "+06:30"))
        v = self.subject_values()
        self.assertEqual((v["subject.birth.place"], v["subject.birth.tz"], v["subject.birth.geonameid"],
                          v["subject.birth.utc"], v["subject.birth.utc_offset"]),
                         ("Kolkata, West Bengal, India", "Asia/Kolkata", 1275004, "1945-06-01T05:30Z", "+06:30"))
        st, g = self.call("GET", "/api/me/birth")
        self.assertEqual((g["geonameid"], g["utc"], g["offset_source"]), (1275004, "1945-06-01T05:30Z", "tzdb"))

    def test_geonameid_choice(self):
        self.login()
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-05-01", "time": None, "place": {"geonameid": 4717560}})
        self.assertEqual(st, 200, b)
        self.assertEqual((b["place_name"], b["tz"], b["utc"]), ("Paris, Texas, United States", "America/Chicago", None))
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-05-01", "place": {"geonameid": 1}})
        self.assertEqual(st, 422)

    def test_ambiguous_asks_then_fold_resolves(self):
        self.login()
        body = {"date": "2021-11-07", "time": "01:30", "place": {"query": "New York"}}
        st, out = self.call("PUT", "/api/me/birth", body)
        self.assertEqual(st, 409, out)
        self.assertEqual(out["reason"], "ambiguous_local_time")
        self.assertEqual([c["utc_offset"] for c in out["candidates"]], ["-04:00", "-05:00"])
        self.assertEqual(out["place"]["geonameid"], 5128581)
        st, out = self.call("PUT", "/api/me/birth", dict(body, fold=1))
        self.assertEqual(st, 200, out)
        self.assertEqual((out["utc"], out["utc_offset"], out["offset_source"], out["time_check"]),
                         ("2021-11-07T06:30Z", "-05:00", "tzdb_fold", "ambiguous"))
        self.assertEqual(self.subject_values()["subject.birth.tz"], "America/New_York")
        st, out = self.call("PUT", "/api/me/birth", dict(body, fold=2))
        self.assertEqual(st, 400)

    def test_gap_is_flagged(self):
        self.login()
        st, out = self.call("PUT", "/api/me/birth", {"date": "2021-03-14", "time": "02:30", "place": {"query": "New York"}})
        self.assertEqual(st, 200, out)
        self.assertEqual((out["time_check"], out["shifted_time"], out["utc"]), ("nonexistent", "03:30", "2021-03-14T07:30Z"))

    def test_pin_uses_timezonefinder_and_engine_runs(self):
        try:
            geo.TimezoneFinderTZ()
        except geo.GeoError:
            self.skipTest("timezonefinder not installed")
        self.login()
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15,
                                                    "place": {"name": "pin", "lat": 47.6, "lon": -122.3}})
        self.assertEqual(st, 200, b)
        self.assertEqual((b["tz"], b["geocoder"], b["geonameid"], b["jyotish"]),
                         ("America/Los_Angeles", "given", None, "computed"))

    def test_manual_offset_reaches_the_engine(self):
        self.login()
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "utc_offset": "-08:00",
                                                    "place": {"name": "pin", "lat": 47.6, "lon": -122.3}})
        self.assertEqual(st, 200, b)
        self.assertEqual((b["offset_source"], b["utc"], b["jyotish"]), ("manual", "1990-01-01T20:00Z", "computed"))
        v = self.subject_values()
        self.assertEqual((v["subject.birth.tz"], v["subject.birth.utc_offset"]), ("America/Los_Angeles", "-08:00"))
        st, b = self.call("PUT", "/api/me/birth", {"date": "1990-01-01", "time": "12:00", "utc_offset": "nope",
                                                    "place": {"geonameid": 5809844}})
        self.assertEqual(st, 400, b)

    def test_default_config_is_geonames(self):
        from examrunner.config import Config
        self.assertEqual(Config().geocoder, "geonames")
        old = {k: os.environ.pop(k, None) for k in ("MC_GEOCODER", "MC_GEONAMES_DB")}
        try:
            self.assertEqual(Config.from_env().geocoder, "geonames")
        finally:
            for k, v in old.items():
                if v is not None:
                    os.environ[k] = v


if __name__ == "__main__":
    unittest.main()
