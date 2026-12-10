"""Birth place: geocoding (place name -> latitude, longitude) and the IANA time zone at that point.

Geocoders: `nominatim` (OpenStreetMap; set NOMINATIM_USER_AGENT, as the service's usage policy asks
for an identifying agent), `google` (Google Geocoding API; GOOGLE_MAPS_API_KEY) and `static` (a JSON
file of places, for tests and offline use). Time zones: `timezonefinder` (offline, from the
coordinates), `google` (Google Time Zone API) and `static` (the place's own `tz` field).
"""
import json
import time
import urllib.parse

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
    """(geocoder, time zone lookup) from the configuration."""
    g = cfg.geocoder
    if g == "nominatim":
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
        tz = TimezoneFinderTZ()
    elif t == "google":
        tz = GoogleTZ(cfg.google_maps_key, http)
    elif t == "static":
        tz = StaticTZ()
    else:
        raise GeoError("unknown time zone lookup %r" % t)
    return geo, tz
