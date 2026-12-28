"""The two day cards of the sky (docs/design/daily-loop-api.md section 2.3; docs/modules/server.md, The day):
facts from modules/babylonian/daily.py and modules/jyotish/daily.py, in words. `sky_cache` keeps the part
shared by everyone at one place and date; `daily_card` keeps the account's card as first shown that day."""
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import zoneinfo

import mclog
from babylonian.babcal import BABYLON
from babylonian.daily import beside_birth, sky_of_day
from babylonian.engine import PLANETS
from descent import passage
from insights.engine import date_words, exact_span
from jyotish.daily import counts_from, grahas_at, periods_at
from jyotish.jyotish import SIGNS, jd
from jyotish.readings import containing, engine_lists, saturn_phase, to_date

from . import app as web  # HTTPError; used at call time only (app imports this module)
from . import daily, geo, outputs
from .db import dumps, loads
from .runner import now_iso

VERSION = "1"  # of what sky_cache keeps; raise it when an engine's daily output changes
BAB_DATA = os.path.join(os.path.dirname(sys.modules["babylonian.daily"].__file__), "data")


def _data(name):
    with open(os.path.join(BAB_DATA, name), encoding="utf-8") as f:
        return json.load(f)


SIGN = {s["key"]: s for s in _data("signs.json")["signs"]}
ENGLISH = [s["western"] for s in _data("signs.json")["signs"]]  # in the order of jyotish.SIGNS
MONTH = {m["key"]: m["display"] for m in _data("months.json")["months"]}
BODY = {b["body"]: b for b in _data("gods.json")["bodies"]}
EVENT = {"morning_first": "first morning sighting", "morning_last": "last morning sighting",
         "evening_first": "first evening sighting", "evening_last": "last evening sighting"}
SATURN = {"rising (12th)": "Sade Sati, the rising phase: Saturn in the 12th sign from your birth Moon",
          "peak (1st)": "Sade Sati, the peak phase: Saturn in the sign of your birth Moon",
          "setting (2nd)": "Sade Sati, the setting phase: Saturn in the 2nd sign from your birth Moon",
          "dhaiya (4th)": "Dhaiya: Saturn in the 4th sign from your birth Moon",
          "dhaiya (8th)": "Dhaiya: Saturn in the 8th sign from your birth Moon",
          "none": "Neither Sade Sati nor Dhaiya"}
TITLES = {"babylonian": "Today in the Babylonian sky", "jyotish": "Your Jyotish today"}


class Unavailable(Exception):
    """The engine is not set up, or could not work out this sky."""


def fact(label, value, note=None):
    return {"label": label, "value": value, **({"note": note} if note else {})}


def section(sid, title, facts):
    return {"id": sid, "title": title, "facts": facts}


def ordinal(n):
    return "%d%s" % (n, "th" if 10 < n % 100 < 14 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


def _mid(name):
    """A translated sign name inside a sentence: "The Crab" -> "the Crab"."""
    return "the " + name[4:] if name.startswith("The ") else name


def _sign(key):
    s = SIGN[key]
    return "%s (%s)" % (s["translation"].split(" (")[0], s["akkadian"])


def _month(month, intercalary):
    return MONTH[month] + (" II" if intercalary else "")


# ---- engines and caches -----------------------------------------------------------------------
def _driver(app, kind):
    """run(*args) -> stdout for the configured driver, or None."""
    cfg = app.cfg
    if kind == "babylonian":
        drv = cfg.babylonian_drv
        ephe = cfg.babylonian_ephe or os.path.join(BAB_DATA, "..", "..", "astrofait")
    else:
        drv, ephe = cfg.jyotish_drv, cfg.jyotish_ephe
    if not (drv and ephe):
        return None
    head = [sys.executable, drv] if drv.endswith(".py") else [drv]

    def run(*args):
        return subprocess.run([*head, ephe, *map(str, args)], capture_output=True, text=True, check=True).stdout
    return run


def _shared(app, kind, key, day, compute):
    """compute(run) through sky_cache."""
    row = app.db.one("SELECT payload FROM sky_cache WHERE scope = ? AND key = ? AND local_date = ? AND engine_version = ?",
                     (kind, key, day.isoformat(), VERSION))
    if row:
        return loads(row["payload"])
    run = _driver(app, kind)
    if run is None:
        raise Unavailable("no ephemeris driver")
    try:
        out = compute(run)
    except (Exception, SystemExit) as e:  # the engines' own checks exit
        mclog.emit("server.sky", mclog.WARNING, kind=kind, error=mclog.scrub("%s: %s" % (type(e).__name__, e)))
        raise Unavailable(str(e))
    app.db.x("INSERT INTO sky_cache(scope, key, local_date, engine_version, payload, created_at) VALUES (?,?,?,?,?,?) "
             "ON CONFLICT (scope, key, local_date) DO UPDATE SET engine_version = excluded.engine_version, "
             "payload = excluded.payload, created_at = excluded.created_at",
             # not dumps(): a sky read back keeps the engine's order of planets
                 (kind, key, day.isoformat(), VERSION, json.dumps(out, ensure_ascii=False), now_iso()))
    return out


def place_of(account, birth):
    """Where the sky is read: the home place, else the birth place, else Babylon. -> ({name, lat, lon}, placed)."""
    if account["home_lat"] is not None:
        name, lat, lon = account["home_place_name"], account["home_lat"], account["home_lon"]
    elif birth and birth.get("lat") is not None and birth.get("lon") is not None:
        name, lat, lon = birth["place_name"], birth["lat"], birth["lon"]
    else:
        return {"name": "Babylon", "lat": round(BABYLON[0], 1), "lon": round(BABYLON[1], 1)}, False
    return {"name": name, "lat": round(lat, 1), "lon": round(lon, 1)}, True


def _babylonian_sky(app, account, place, placed, day):
    tz = daily.zone(account)
    args = (tz, place["lat"], place["lon"]) if placed else (None, None, None)
    key = "%s,%s,%s" % (place["lat"], place["lon"], tz) if placed else "Babylon"
    return _shared(app, "babylonian", key, day, lambda run: sky_of_day(day.isoformat(), *args, run))


def _grahas(app, account, day):
    tz = daily.zone(account)

    def compute(run):
        noon = dt.datetime.combine(day, dt.time(12), zoneinfo.ZoneInfo(tz))
        return grahas_at(run, jd(noon.astimezone(dt.timezone.utc).replace(tzinfo=None)))
    return _shared(app, "grahas", tz, day, compute)


def _values(app, account):
    """The profile's jyotish.* and babylonian.* values, opened (derived readings included)."""
    snap = app.store.snapshot(account["subject_uid"], None, strict=False)
    if not snap:
        return {}
    out = {}
    for b in passage.open_snapshot(snap, None, {"jyotish", "babylonian"})["modules"].values():
        out.update(b["values"])
    return out


# ---- the Babylonian card ----------------------------------------------------------------------
def babylonian_summary(s):
    c = s["calendar"]
    return "Day %d of %s. The Moon %s in %s." % (
        c["day"], _month(c["month"], c["intercalary"]), "waxes" if s["moon"]["waxing"] else "wanes",
        _mid(SIGN[s["positions"]["Moon"]["sign"]]["translation"].split(" (")[0]))


def _lit(moon):
    f, way = moon["illuminated"], "waxing" if moon["waxing"] else "waning"
    if f < 0.01:
        return "new, not seen"
    if f > 0.99:
        return "full"
    for top, words in ((0.15, "a thin crescent"), (0.42, "less than half lit"), (0.49, "a little under half lit"),
                       (0.51, "half lit"), (0.6, "a little over half lit"), (0.9, "more than half lit"),
                       (1.0, "nearly full")):
        if f <= top:
            return "%s, %s" % (way, words)


def star_words(star, stars):
    """The Moon by its Normal Star (engine.moon_star), in words."""
    cubits = round(star["cubits"])
    far = "within a cubit" if cubits < 1 else "about %d cubit%s" % (cubits, "" if cubits == 1 else "s")
    gloss = next((n["gloss"] for n in stars if n["id"] == star["star"]), star["name"])
    return "%s: the Moon is %s %s it" % (gloss, far, star["direction"])


def _sunset_note(app, account, birth, place, tz):
    """Whose sunset and whose clock: the zone is named when the place's own zone is another, or not known."""
    if account["home_lat"] is None:  # read at the birth place, whose zone is on the record
        there = birth.get("tz")
    else:
        try:
            there = app.tz.zone(dict(place))
        except geo.GeoError:
            there = None
    note = "sunset at " + place["name"]
    return note if there == tz else "%s, on your clock (%s)" % (note, tz)


def _babylonian_sections(s, tz, note):
    z = zoneinfo.ZoneInfo(tz)

    def at(stamp):
        return dt.datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(z)

    def day_of(stamp):
        return date_words(at(stamp).date())

    def bab(row):
        return "%d %s" % (row["day"], _month(row["month"], row["intercalary"])) if row.get("month") else None

    c, lt = s["calendar"], s["lunar_three"]
    days = [fact("Babylonian date", "%d %s, year %d of the Seleucid Era" % (c["day"], _month(c["month"], c["intercalary"]),
                                                                          c["se_year"]),
                 "the day is not certain without a place" if c.get("day_uncertain") else None)]
    sunset = (s.get("rise_set") or {}).get("sun_set")
    days.append(fact("The day changes", "at sunset, %s" % at(sunset).strftime("%H:%M"), note)
                if sunset else fact("The day changes", "at sunset"))
    for key, label, text in (("prev_month_days", "The month before", "%d days long"),
                             ("na_day", "First morning the Moon set after sunrise (na)", "day %d of this month"),
                             ("kur_day", "Last morning the Moon is seen (KUR)", "day %d of this month")):
        if lt.get(key) is not None:
            days.append(fact(label, text % lt[key]))

    age = round(s["moon"]["age_days"])
    moon = [fact("Sign", _sign(s["positions"]["Moon"]["sign"])), fact("Phase", _lit(s["moon"])),
            fact("Age", "%d day%s since the new Moon" % (age, "" if age == 1 else "s"))]
    star = s.get("moon_star")
    if star:
        moon.append(fact("By a Normal Star", star_words(star, s["normal_stars"]), star["name"]))

    planets, seen = [], []
    for p in PLANETS:
        pos, body, vis = s["positions"][p], BODY[p], s["visibility"][p]
        name = "%s, %s of %s" % (p, body["akkadian"], body["god"]) if body["akkadian"] else "%s (%s)" % (p, body["god"])
        planets.append(fact(name, "in " + _mid(_sign(pos["sign"])), "moving backwards" if pos["retro"] else None))
        seen.append(fact(p, "visible" if vis["status"] == "visible" else "not visible",
                         "%s, %s" % (EVENT.get(vis["event"], vis["event"].replace("_", " ")), day_of(vis["event_utc"]))
                         if vis["event"] else None))

    eclipses = []
    for e in s["eclipses"]:
        notes = []
        if e.get("land"):
            notes.append("concerns the land of " + e["land"])
        if e["jupiter_present"]:
            notes.append("Jupiter present")
        notes.append("visible at Babylon" if e["visible_babylon"] else "not visible at Babylon")
        if e.get("visible_at_place") is not None:
            notes.append("visible here" if e["visible_at_place"] else "not visible here")
        eclipses.append(fact(bab(e) or "Eclipse", "%s eclipse of the %s, %s" % (
            e["type"].capitalize(), "Moon" if e["kind"] == "lunar" else "Sun", day_of(e["utc"])), "; ".join(notes)))

    season = s["solstice_equinox"]
    return [section("calendar", "The day", days), section("moon", "The Moon", moon),
            section("planets", "The five planets", planets), section("visibility", "Seen in the sky", seen),
            section("eclipses", "Eclipses within six months", eclipses),
            section("seasons", "The turning of the year", [
                fact(season["kind"].replace("_", " ").capitalize(), day_of(season["utc"]), bab(season))])]


def _beside_section(b):
    facts, moon = [], b["natal_moon_sign"]
    if moon:
        facts.append(fact("The Moon and your birth Moon", "in the sign it stood in at your birth" if b["moon_in_natal_sign"]
                          else "not in your birth sign, " + _mid(_sign(moon)),
                          "your birth Moon's sign is not certain" if b["natal_moon_sign_uncertain"] else None))
    facts.append(fact("Planets in their birth signs", ", ".join(
        "%s in %s" % (p["body"], _mid(_sign(p["sign"]))) for p in b["planets_in_natal_signs"]) or "none"))
    if b["birth_day"] is not None:
        facts.append(fact("Your Babylonian birth day", "today" if b["birth_day"] else "not today",
                          "your birth day is not certain" if b["natal_day_uncertain"] else None))
    return section("beside_your_birth", "Beside your birth", facts)


# ---- the Jyotish card -------------------------------------------------------------------------
def _periods(values, day):
    x = engine_lists(values)
    return periods_at(x["mahadashas"], day, x["antardashas_in_current_md"], x["pratyantardashas_in_current_ad"])


def jyotish_summary(p):
    if not p:
        return "No listed period covers this date."
    return "%s mahadasha, %s antardasha, %s pratyantardasha." % tuple(
        p[k]["lord"] for k in ("mahadasha", "antardasha", "pratyantardasha"))


def _rashi(sign):
    return "%s (%s)" % (ENGLISH[SIGNS.index(sign)], sign)


def _spaced(name):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)


def _jyotish_sections(values, grahas, day):
    p = _periods(values, day)
    if p:
        periods = [fact(k.capitalize(), "%s, %s to %s" % (p[k]["lord"], date_words(p[k]["start"]), date_words(p[k]["end"])),
                        "%s left" % exact_span(day, p[k]["end"]))
                   for k in ("mahadasha", "antardasha", "pratyantardasha")]
        if p["next"]:
            periods.append(fact("Next", "%s pratyantardasha, from %s" % (p["next"]["lord"], date_words(p["next"]["start"]))))
    else:
        periods = [fact("Running periods", "no listed period covers this date")]

    segs = values.get("jyotish.saturn.transits") or []
    phase = saturn_phase(segs, day)
    saturn = [fact("Saturn and your birth Moon", SATURN[phase])]
    _, now = containing(segs, day)
    if now and now.get("end"):
        after = saturn_phase(segs, to_date(now["end"]))
        saturn.append(fact("Next change", "%s, from %s" % (SATURN[after].split(":")[0], date_words(now["end"]))))
    elif not now:
        later = [r for r in segs if to_date(r["start"]) > day]
        if later:
            saturn.append(fact("Next change", "%s, from %s" % (SATURN[later[0]["phase"]].split(":")[0],
                                                            date_words(later[0]["start"]))))

    counted = counts_from(values.get("jyotish.moon_sign"), values.get("jyotish.lagna"), grahas)
    sky, from_birth = [], []
    for n, g in grahas.items():
        name = n.replace("Mean", "")
        sky.append(fact(name, "%s, %s nakshatra, pada %d" % (_rashi(g["sign"]), _spaced(g["nakshatra"]), g["pada"]),
                        "moving backwards" if g["retro"] else None))
        parts = [ordinal(counted[n][k]) + words for k, words in (("from_moon", " from your birth Moon"),
                                                               ("from_lagna", " from your rising sign")) if counted[n][k]]
        if parts:
            from_birth.append(fact(name, ", ".join(parts)))
    return [section("periods", "Your running periods", periods), section("saturn", "Saturn", saturn),
            section("grahas", "The nine grahas at noon", sky),
            section("counted_from_birth", "Signs counted from your birth", from_birth)]


def _timing_cards(app, account, day):
    snap = daily.snapshot_on(app.store, account["subject_uid"], day)
    shown = outputs.insights_screen(outputs.insights_full(outputs.gathered(snap)))
    return [c for c in shown["groups"]["timing"] if "jyotish" in c["modules"]]


def _jyotish_values(app, account, birth):
    """The reading the Jyotish card needs, or the refusal: 409 without birth time and place, Unavailable
    without a driver or a stored reading."""
    if not (birth and birth.get("time") and birth.get("lat") is not None and birth.get("lon") is not None):
        raise web.HTTPError(409, "the Jyotish card needs your birth time and place",
                            reason="birth_time_and_place_needed")
    if _driver(app, "jyotish") is None:
        raise Unavailable("no ephemeris driver")
    values = _values(app, account)
    if not values.get("jyotish.periods.mahadasha"):
        raise Unavailable("no Jyotish reading stored")
    return values


# ---- what app.py and daily.py call ------------------------------------------------------------
def folded(app, account, day):
    """today's `sky` key: {babylonian, jyotish}, each {ready, summary, reason}."""
    birth = app._birth(account["id"])
    out = {}
    for kind in ("babylonian", "jyotish"):
        try:
            if kind == "babylonian":
                summary = babylonian_summary(_babylonian_sky(app, account, *place_of(account, birth), day))
            else:
                summary = jyotish_summary(_periods(_jyotish_values(app, account, birth), day))
            out[kind] = {"ready": True, "summary": summary, "reason": None}
        except Unavailable:
            out[kind] = {"ready": False, "summary": None, "reason": "engine_unavailable"}
        except web.HTTPError as e:
            out[kind] = {"ready": False, "summary": None, "reason": e.extra["reason"]}
    return out


def _build(app, account, birth, kind, day):
    place, placed = place_of(account, birth)
    if kind == "babylonian":
        sky = _babylonian_sky(app, account, place, placed, day)
        tz = daily.zone(account)
        note = _sunset_note(app, account, birth, place, tz) if placed else None
        sections, summary, cards = _babylonian_sections(sky, tz, note), babylonian_summary(sky), []
        natal = _values(app, account) if birth else {}
        if any(k.startswith("babylonian.") for k in natal):
            sections.append(_beside_section(beside_birth(sky, natal)))
    else:
        values = _jyotish_values(app, account, birth)
        sections = _jyotish_sections(values, _grahas(app, account, day), day)
        p = _periods(values, day)  # no listed period (before the birth, say): no timing cards either
        summary, cards = jyotish_summary(p), _timing_cards(app, account, day) if p else []
    return {"kind": kind, "local_date": day.isoformat(), "title": TITLES[kind], "summary": summary,
            "computed_for": place, "sections": sections, "insights": cards, "birth_version": birth["version"] if birth else None}


def card(app, req, kind):
    """GET /api/me/sky/<kind>[?date=]: the card as first shown for that date while the birth record, the place
    and the zone stay; opening it is the day's activity."""
    account, day = req.account, req.query.get("date")
    if day is None:
        day = daily.local_date(app, account)
    else:
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
                raise ValueError(day)
            day = dt.date.fromisoformat(day)
        except ValueError:
            raise web.HTTPError(400, "date: YYYY-MM-DD")
    # under the birth lock: between a birth change's row and its readings a card would be made from the old chart
    # and kept as the new one's
    with app._birth_lock:
        birth = app._birth(account["id"])
        made_for = hashlib.sha256(dumps([birth, place_of(account, birth)[0], daily.zone(account)]).encode()).hexdigest()[:16]
        row = app.db.one("SELECT payload FROM daily_card WHERE account_id = ? AND local_date = ? AND kind = ? "
                         "AND birth_version = ?", (account["id"], day.isoformat(), kind, made_for))
        if row:
            out = json.loads(row["payload"])
        else:
            try:
                out = _build(app, account, birth, kind, day)
            except Unavailable:
                raise web.HTTPError(503, "the sky cannot be worked out on this server now", reason="engine_unavailable")
            app.db.x("INSERT INTO daily_card(account_id, local_date, kind, birth_version, payload, created_at) "
                     "VALUES (?,?,?,?,?,?) ON CONFLICT (account_id, local_date, kind) DO UPDATE SET "
                     "birth_version = excluded.birth_version, payload = excluded.payload, created_at = excluded.created_at",
                     # not dumps(): the card keeps its row and section order
                     (account["id"], day.isoformat(), kind, made_for, json.dumps(out, ensure_ascii=False), now_iso()))
    app.db.x("INSERT INTO activity(account_id, local_date, kind, ref, at) VALUES (?,?,?,?,?) "
             "ON CONFLICT (account_id, local_date, kind, ref) DO NOTHING",
             (account["id"], daily.local_date(app, account).isoformat(), "sky_" + kind, day.isoformat(), now_iso()))
    return 200, out
