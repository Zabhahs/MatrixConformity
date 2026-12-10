"""Birth place: geocoding (place name -> latitude, longitude, IANA time zone).

Geocoders:
  `geonames` (default): GeoNamesLocal, a local SQLite + FTS5 database built from GeoNames
      cities1000 (examrunner/geonames_import.py). No network at request time; the zone comes
      from the GeoNames row.
  `nominatim` (OpenStreetMap; NOMINATIM_USER_AGENT), `google` (Google Geocoding API;
      GOOGLE_MAPS_API_KEY): optional vendor fallbacks.
  `static`: a JSON file of places, for tests and offline use.
Time zones for coordinates entered directly or by map pin: `timezonefinder` (offline), `google`
(Google Time Zone API) and `static` (the place's own `tz` field). A place that carries its zone
(GeoNames, static) keeps it.
"""
import json
import os
import re
import sqlite3
import threading
import time
import urllib.parse

from .geonames_import import fold
from .oidc import UrllibHTTP


class GeoError(Exception):
    pass


def _place(name, lat, lon, country_code=None, tz=None, source=None):
    return {"name": name, "lat": round(float(lat), 6), "lon": round(float(lon), 6),
            "country_code": (country_code or "").upper() or None, "tz": tz, "source": source}


class Nominatim:
    id = "nominatim"

    def __init__(self, base_url, user_agent, http=None, min_interval_s=1.0):
        if not user_agent:
            raise GeoError("the Nominatim geocoder needs NOMINATIM_USER_AGENT")
        self.base, self.ua, self.http = base_url.rstrip("/"), user_agent, http or UrllibHTTP()
        self.min_interval, self.last = min_interval_s, 0.0

    def search(self, query, limit=5):
        wait = self.min_interval - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)  # the public service allows one request per second
        self.last = time.time()
        url = self.base + "/search?" + urllib.parse.urlencode(
            {"q": query, "format": "jsonv2", "limit": limit, "addressdetails": 1})
        rows = self.http.get_json(url, headers={"User-Agent": self.ua})
        return [_place(r.get("display_name"), r["lat"], r["lon"], (r.get("address") or {}).get("country_code"),
                       source="nominatim") for r in rows]


class GoogleGeocoder:
    id = "google"
    URL = "https://maps.googleapis.com/maps/api/geocode/json"

    def __init__(self, key, http=None):
        if not key:
            raise GeoError("the Google geocoder needs GOOGLE_MAPS_API_KEY")
        self.key, self.http = key, http or UrllibHTTP()

    def search(self, query, limit=5):
        d = self.http.get_json(self.URL + "?" + urllib.parse.urlencode({"address": query, "key": self.key}))
        if d.get("status") not in ("OK", "ZERO_RESULTS"):
            raise GeoError("Google geocoding answered %s" % d.get("status"))
        out = []
        for r in d.get("results", [])[:limit]:
            cc = next((c["short_name"] for c in r.get("address_components", []) if "country" in c.get("types", [])), None)
            loc = r["geometry"]["location"]
            out.append(_place(r.get("formatted_address"), loc["lat"], loc["lng"], cc, source="google"))
        return out


class StaticGeocoder:
    """Places from a JSON list [{name, lat, lon, country_code, tz, aliases?}]; matched by substring."""
    id = "static"

    def __init__(self, places):
        self.places = places

    @classmethod
    def from_file(cls, path):
        with open(path, encoding="utf-8") as f:
            return cls(json.load(f))

    def search(self, query, limit=5):
        q = query.strip().lower()
        hits = [p for p in self.places
                if q and any(q in n.lower() for n in [p["name"]] + list(p.get("aliases", [])))]
        return [_place(p["name"], p["lat"], p["lon"], p.get("country_code"), p.get("tz"), "static") for p in hits[:limit]]


class GeoNamesLocal:
    """Places from the local GeoNames database (geonames_import.py). search() folds case and accents,
    prefix-matches the last word, ranks exact name matches (name, ASCII name or an alternate name)
    first and then by population, and takes "City, Region" / "City, Country" for disambiguation:
    each part after the first must match the region (name or code) or the country (name, ISO2 or ISO3)."""
    id = "geonames"
    POOL = 300  # candidates per FTS query before ranking
    CODE_ALIASES = {"UK": "GB"}  # common usage that is not an ISO code

    def __init__(self, db_path):
        if not os.path.exists(db_path):
            raise GeoError("no GeoNames database at %s: build it with "
                           "`python3 -m examrunner.geonames_import build --db %s`" % (db_path, db_path))
        self.path = db_path
        self.conn = sqlite3.connect("file:%s?mode=ro" % os.path.abspath(db_path), uri=True, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.lock = threading.Lock()

    @staticmethod
    def _tokens(text):
        return re.findall(r"\w+", fold(text))

    @staticmethod
    def display(r):
        parts = []
        for p in (r["name"], r["admin1"], r["country"]):
            if p and (not parts or fold(parts[-1]) != fold(p)):
                parts.append(p)
        return ", ".join(parts)

    def _qualifier_sql(self, q):
        toks = self._tokens(q)
        if not toks:
            return None, []
        f = " ".join(toks)
        up = q.strip().upper()
        up = self.CODE_ALIASES.get(up, up)
        return ("(p.admin1_fold LIKE ? OR p.country_fold LIKE ? OR p.country_code = ? OR p.iso3 = ? "
                "OR p.admin1_code = ?)", [f + "%", f + "%", up, up, up])

    def search(self, query, limit=8):
        parts = [p for p in (query or "").split(",")]
        head = self._tokens(parts[0]) if parts else []
        if not head:
            return []
        where, args = [], []
        for q in parts[1:]:
            sql, a = self._qualifier_sql(q)
            if sql:
                where.append(sql)
                args += a
        phrase = " ".join(head)
        cond = (" AND " + " AND ".join(where)) if where else ""
        sql = ("SELECT p.* FROM places_fts JOIN places p ON p.geonameid = places_fts.rowid "
               "WHERE places_fts MATCH ?%s ORDER BY p.population DESC LIMIT %d" % (cond, self.POOL))
        seen = {}
        with self.lock:
            for match in ('"%s"' % phrase, '"%s" *' % phrase):
                for r in self.conn.execute(sql, [match] + args):
                    seen[r["geonameid"]] = r
        target = phrase

        def exact(r):
            names = [r["name"], r["asciiname"]] + (r["alternatenames"] or "").split(",")
            return any(" ".join(self._tokens(n)) == target for n in names if n)

        ranked = sorted(seen.values(), key=lambda r: (0 if exact(r) else 1, -(r["population"] or 0), r["geonameid"]))
        return [self._place(r) for r in ranked[:limit]]

    def _place(self, r):
        p = _place(self.display(r), r["lat"], r["lon"], r["country_code"], r["timezone"] or None, "geonames")
        p.update({"geonameid": r["geonameid"], "city": r["name"], "region": r["admin1"] or None,
                  "country": r["country"], "population": r["population"]})
        return p

    def close(self):
        self.conn.close()

    def get(self, geonameid):
        with self.lock:
            r = self.conn.execute("SELECT * FROM places WHERE geonameid = ?", (int(geonameid),)).fetchone()
        return self._place(r) if r else None


class TimezoneFinderTZ:
    id = "timezonefinder"

    def __init__(self):
        try:
            from timezonefinder import TimezoneFinder
        except ImportError:
            raise GeoError("MC_TIMEZONE=timezonefinder needs the timezonefinder package (server/requirements.txt)")
        self.tf = TimezoneFinder()

    def zone(self, place):
        tz = self.tf.timezone_at(lat=place["lat"], lng=place["lon"])
        if not tz:
            raise GeoError("no time zone found at %s, %s" % (place["lat"], place["lon"]))
        return tz


class GoogleTZ:
    id = "google"
    URL = "https://maps.googleapis.com/maps/api/timezone/json"

    def __init__(self, key, http=None):
        if not key:
            raise GeoError("the Google time zone lookup needs GOOGLE_MAPS_API_KEY")
        self.key, self.http = key, http or UrllibHTTP()

    def zone(self, place, at_unix=0):
        d = self.http.get_json(self.URL + "?" + urllib.parse.urlencode(
            {"location": "%s,%s" % (place["lat"], place["lon"]), "timestamp": int(at_unix), "key": self.key}))
        if d.get("status") != "OK":
            raise GeoError("Google time zone answered %s" % d.get("status"))
        return d["timeZoneId"]


class StaticTZ:
    id = "static"

    def zone(self, place):
        if not place.get("tz"):
            raise GeoError("the static time zone lookup needs a tz on the place")
        return place["tz"]


def make(cfg, http=None):
    """(geocoder, time zone lookup) from the configuration. The time zone lookup serves places
    without a zone of their own (coordinates entered directly or by map pin)."""
    g = cfg.geocoder
    if g == "geonames":
        if not os.path.exists(cfg.geonames_db) and cfg.geonames_build:
            from . import geonames_import
            geonames_import.build_from_network(cfg.geonames_db, base_url=cfg.geonames_url)
        geo = GeoNamesLocal(cfg.geonames_db)
    elif g == "nominatim":
        geo = Nominatim(cfg.nominatim_url, cfg.nominatim_user_agent, http)
    elif g == "google":
        geo = GoogleGeocoder(cfg.google_maps_key, http)
    elif g == "static":
        if not cfg.static_places_file:
            raise GeoError("MC_GEOCODER=static needs MC_STATIC_PLACES")
        geo = StaticGeocoder.from_file(cfg.static_places_file)
    else:
        raise GeoError("unknown geocoder %r" % g)
    t = cfg.timezone_provider
    if t == "timezonefinder":
        tz = LazyTZ(TimezoneFinderTZ)
    elif t == "google":
        tz = GoogleTZ(cfg.google_maps_key, http)
    elif t == "static":
        tz = StaticTZ()
    else:
        raise GeoError("unknown time zone lookup %r" % t)
    return geo, tz


class LazyTZ:
    """Builds the lookup on first use, so a server whose places all carry a zone starts without it."""

    def __init__(self, factory):
        self.factory, self.inner = factory, None
        self.id = getattr(factory, "id", None)

    def zone(self, place):
        if self.inner is None:
            self.inner = self.factory()
        return self.inner.zone(place)
