"""The sky of one day in the Babylonian frame (docs/research/daily-practice/progression.md 4.1): cli.prepare
and engine.chart for that date, without the nativity omens, and beside them the facts of the person's birth."""
import argparse
from datetime import timedelta, timezone

from jyotish.jyotish import parse_tz
from babylonian.cli import prepare
from babylonian.engine import PLANETS, chart, dt, call, fj, jd

AFTER_SUNSET = 1 / 24  # days: the evening reading, sunset + 1 h
# what engine.chart writes about a birth, not about a day
BIRTH_ONLY = ("name", "birth", "omens", "observation", "profile")


class _Refuse:
    """prepare reports a bad input through ap.error."""
    def error(self, message):
        raise ValueError(message)


def sky_of_day(date, tz, lat, lon, run, natal=None):
    """The sky of the civil date `date` ("YYYY-MM-DD"). tz: IANA zone or UTC offset, or None. lat, lon
    (east positive): the reading place, or both None. run(*args) -> stdout: the drv_bab driver, as
    engine.chart takes it. Bad input raises ValueError.

    With a place the sky is read at local sunset + 1 h (input_level "full"; where the Sun does not set that
    day, at local noon, "date_place"; with no tz, the place's local mean time). With no place it is the
    engine's date level, computed at Babylon.

    natal: the person's babylonian.* profile values (moon_sign or positions.Moon, positions.<planet>, month,
    day, calendar.intercalary), or None.

    Returns engine.chart's document (docs/modules/babylonian.md, Output) without BIRTH_ONLY, plus:
      {"date": "2026-12-10", "tz": "America/Los_Angeles", "lat": 47.6, "lon": -122.3,
       "reading_local": "2026-12-10T17:18",              # None unless the sunset reading was made
       "input_level": "full", "reading_utc": "2026-12-11T01:18Z", "calendar": {"month": "Kislimu", "day": 2,
       "intercalary": False, "se_year": 2337, "computed_at": "place" | "Babylon", ...},
       "lunar_three", "moon", "positions", "visibility", "eclipses", "solstice_equinox", "moon_star",
       "rise_set", ...,
       "beside_your_birth": {                            # only when natal is given
           "natal_moon_sign": "GreatOne", "moon_in_natal_sign": False, "natal_moon_sign_uncertain": False,
           "planets_in_natal_signs": [{"body": "Saturn", "sign": "Tails"}],
           "birth_day": False, "natal_day_uncertain": False}}
    A value natal does not hold gives None. birth_day: month, intercalary mark and day all recur."""
    A = argparse.Namespace(date=date, time=None, tz=tz, lat=lat, lon=lon, name="today")
    b = prepare(A, _Refuse())
    local = None
    if b["level"] != "date":
        d0 = jd(b["day0"])
        events = call(run, "rise", fj(d0 - 0.5), fj(d0 + 2), lat, lon)["events"]  # engine.chart's own call
        sets = [e["jd"] for e in events if e["body"] == "Sun" and e["event"] == "set" and d0 <= e["jd"] < d0 + 1]
        if sets:
            t = dt(sets[0] + AFTER_SUNSET)
            zone = parse_tz(tz) if tz else timezone(timedelta(hours=lon / 15))
            here = t.replace(tzinfo=timezone.utc).astimezone(zone)
            local = here.strftime("%Y-%m-%dT%H:%M")
            b.update(level="full", reading=t, window=(t, t), utc=t, time=local[11:], items=3)
    r = chart(b, run)
    out = {k: v for k, v in r.items() if k not in BIRTH_ONLY}
    out.update(date=date, tz=tz, lat=lat, lon=lon, reading_local=local)
    if b["level"] != "date":  # engine.chart words a given place as the birth's
        out["calendar"]["computed_at"] = "place"
        if out["visibility_computed_at"] == "birthplace":
            out["visibility_computed_at"] = "place"
    if natal is not None:
        out["beside_your_birth"] = beside_birth(out, natal)
    return out


def beside_birth(sky, natal):
    """The day's sky beside the nativity: the beside_your_birth block of sky_of_day."""
    def sign(body):
        return (natal.get("babylonian.positions." + body) or {}).get("sign")
    moon = natal.get("babylonian.moon_sign") or sign("Moon")
    month, day = natal.get("babylonian.month"), natal.get("babylonian.day")
    cal = sky["calendar"]
    return {"natal_moon_sign": moon,
            "moon_in_natal_sign": None if moon is None else sky["positions"]["Moon"]["sign"] == moon,
            "natal_moon_sign_uncertain": natal.get("babylonian.moon_sign_uncertain"),
            "planets_in_natal_signs": [{"body": p, "sign": sky["positions"][p]["sign"]} for p in PLANETS
                                       if sky["positions"][p]["sign"] == sign(p)],
            "birth_day": None if month is None or day is None else
            (cal["month"], cal["intercalary"], cal["day"])
            == (month, bool(natal.get("babylonian.calendar.intercalary")), day),
            "natal_day_uncertain": natal.get("babylonian.calendar.day_uncertain")}
