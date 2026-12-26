"""Babylonian nativity engine: the sky of a birth date as the Babylonian horoscopes give it (planets by
sign in the Babylonian sidereal zodiac, first and last visibility, Lunar Three, nearest solstice or
equinox, nearby eclipses with their land and Jupiter's presence, the Moon by a Normal Star), from the
date alone, the date and place, or the date, time and place. docs/modules/babylonian.md.

The ephemeris work is done by the driver drv_bab (build.sh), reached through `run(*args) -> stdout`.
"""
try:
    import mclog
except ImportError:  # run from outside modules/ (mclog.py lives there)
    import os as _os, sys as _sys
    _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
    import mclog
import json, os
from datetime import datetime, timedelta

from babylonian import babcal, reading

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
SID_MODE = 38  # SE_SIDM_BABYL_BRITTON
ZODIAC_NAME = "Babylonian sidereal (Britton 2010)"
BODIES = ["Moon", "Sun", "Jupiter", "Venus", "Mercury", "Saturn", "Mars"]
PLANETS = ["Jupiter", "Venus", "Mercury", "Saturn", "Mars"]
CONFIDENCE = {"date": 0.40, "date_place": 0.45, "full": 0.55}
FRAME_KNOWN = {"date": "date", "date_place": "place", "full": "full"}
SPAN_DAYS = 200        # lunations and seasons computed this far either side of the reading
ECLIPSE_DAYS = 6 * babcal.SYNODIC  # eclipses listed within six lunations either side
EVENT_DAYS = 15        # a first or last visibility this close to the reading is reported
COME_FORTH_DAYS = 15   # "has come forth": a first visibility in the 15 days up to the reading
HEL_MAX_LAT = 60       # swe_heliacal_ut works between 60S and 60N (Swiss Ephemeris manual, 7.17)
WINDOW_END_EPS = 1 / 1440  # the window's last minute: its end (midnight) begins the next civil day

J2000 = datetime(2000, 1, 1, 12)
jd = lambda d: 2451545.0 + (d - J2000).total_seconds() / 86400
dt = lambda j: J2000 + timedelta(days=j - 2451545.0)
iso = lambda j: (dt(j) + timedelta(seconds=30)).replace(second=0, microsecond=0).isoformat(timespec="minutes") + "Z"
fj = lambda j: f"{j:.6f}"


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


SIGNS = load("signs.json")["signs"]
STARS = {s["id"]: s for s in load("normal_stars.json")["stars"]}
CUBIT = load("normal_stars.json")["cubit_deg"]


def sign_of(lon):
    L = round(lon, 4) % 360
    s = int(L // 30)
    return s, round(L - 30 * s, 4)


def signs_between(lo, hi):
    """Sign keys from the sign of lo forward through the sign of hi."""
    a, b = int(lo % 360 // 30), int(hi % 360 // 30)
    out = [a]
    while out[-1] != b:
        out.append((out[-1] + 1) % 12)
    return [SIGNS[i]["key"] for i in out]


def call(run, *args):
    return json.loads(run(*map(str, args)))


@mclog.traced("babylonian.chart", arg=None)
def chart(b, run):
    """b: the birth as prepared by cli.prepare (level, name, date, time, tz, lat, lon, reading, window,
    day0, utc); run: the driver. Returns the engine JSON (docs/modules/babylonian.md, Output)."""
    lvl = b["level"]; place = lvl != "date"; J = jd(b["reading"])
    pos = call(run, "pos", fj(J), SID_MODE, *([b["lat"], b["lon"]] if place else []))
    if pos["eph"] != "swiss":
        raise SystemExit("error: the driver did not use the Swiss Ephemeris files (.se1); check --ephe")
    out = {"tradition": "babylonian", "name": b["name"], "input_level": lvl,
           "birth": {"date": b["date"], "time": b["time"], "tz": b["tz"], "lat": b["lat"], "lon": b["lon"],
                     "utc": b["utc"].isoformat(timespec="minutes") + "Z" if b["utc"] else None},
           "zodiac": {"sid_mode": SID_MODE, "name": ZODIAC_NAME, "ayanamsa_deg": round(pos["ayanamsa"], 4)},
           "reading_utc": iso(J),
           "window": {"start_utc": iso(jd(b["window"][0])), "end_utc": iso(jd(b["window"][1]))}}
    # positions, with the range over the window
    J0, J1 = jd(b["window"][0]), jd(b["window"][1])
    ends = call(run, "window", fj(J0), fj(J1), SID_MODE)["bodies"] if J1 > J0 else None
    positions = {}
    for n in BODIES:
        p = pos["bodies"][n]; s, deg = sign_of(p["lon"])
        a, z = (ends[n] if ends else (p["lon"], p["lon"]))
        lo, hi = (a, z) if p["speed"] >= 0 else (z, a)
        ss = signs_between(lo, hi)
        positions[n] = {"lon": round(p["lon"], 4), "lat": round(p["lat"], 4), "speed": round(p["speed"], 4),
                        "retro": p["speed"] < 0, "sign": SIGNS[s]["key"], "akkadian": SIGNS[s]["akkadian"], "deg": deg,
                        "sign_uncertain": len(ss) > 1, "signs": ss, "lon_range": [round(lo, 4), round(hi, 4)]}
    out["positions"] = positions
    # calendar (months at Babylon)
    lun = call(run, "months", fj(J - SPAN_DAYS), fj(J + SPAN_DAYS), *babcal.BABYLON)["lunations"]
    table = babcal.months_table(lun)
    conj = max(L["conj"] for L in lun if L["conj"] <= J)
    elong = (pos["bodies"]["Moon"]["lon"] - pos["bodies"]["Sun"]["lon"]) % 360
    out["moon"] = {"elongation_deg": round(elong, 2), "illuminated": round(pos["moon_illuminated"], 4),
                   "waxing": waxing(pos["bodies"]["Moon"]["lon"], pos["bodies"]["Sun"]["lon"]),
                   "age_days": round(J - conj, 2)}
    rise = None
    if place:
        d0 = jd(b["day0"])
        rise = call(run, "rise", fj(d0 - 0.5), fj(d0 + 2), b["lat"], b["lon"])["events"]
    label = b["label_date"]
    if lvl == "full":  # a birth after the local sunset belongs to the next Babylonian day
        sets = [e["jd"] for e in rise if e["body"] == "Sun" and e["event"] == "set" and jd(b["day0"]) <= e["jd"] < jd(b["day0"]) + 1]
        if sets and J >= sets[0]:
            label += 1
    m, day = babcal.date_of_label(label, table)
    # every Babylonian day the window covers (the day from sunset at the place, else at Babylon)
    labels = [label]
    if J1 > J0:
        if place:
            sunsets = [e["jd"] for e in rise if e["body"] == "Sun" and e["event"] == "set"]
            at = b["lon"]
        else:
            sunsets = [e["jd"] for e in call(run, "rise", fj(J0 - 1), fj(J1 + 1), *babcal.BABYLON)["events"]
                       if e["body"] == "Sun" and e["event"] == "set"]
            at = babcal.BABYLON[1]
        ends = [babcal.label_of(t, sunsets, at) for t in (J0, J1 - WINDOW_END_EPS)]
        if None not in ends:
            labels = list(range(min(ends[0], label), max(ends[1], label) + 1))
    dates = []
    for L in labels:
        mm, dd = babcal.date_of_label(L, table)
        if mm:
            dates.append({"month": mm["month"], "month_index": mm["index"], "intercalary": mm["intercalary"],
                          "day": dd, "se_year": mm["se"]})
    out["calendar"] = {"month": m["month"], "month_index": m["index"], "intercalary": m["intercalary"], "day": day,
                       "se_year": m["se"], "day_starts": "sunset", "computed_at": "birthplace" if place else "Babylon",
                       "day_uncertain": len(dates) > 1, "day_range": [dates[0]["day"], dates[-1]["day"]],
                       "month_uncertain": len({(d["month"], d["intercalary"], d["se_year"]) for d in dates}) > 1,
                       "dates": dates}
    out["lunar_three"] = babcal.lunar_three(table, m)

    def bab_date(when, sunset):
        mm, dd = babcal.date_of_label(babcal.label_at_babylon(when, sunset), table)
        return mm, dd
    seas = call(run, "seas", fj(J - SPAN_DAYS), fj(J + SPAN_DAYS), *babcal.BABYLON)["events"]
    se = min(seas, key=lambda e: abs(e["jd"] - J)); mm, dd = bab_date(se["jd"], se["sunset"])
    out["solstice_equinox"] = {"kind": se["kind"], "utc": iso(se["jd"]), "month": mm["month"] if mm else None,
                               "intercalary": mm["intercalary"] if mm else None, "day": dd}
    ecl = call(run, "ecl", fj(J - ECLIPSE_DAYS), fj(J + ECLIPSE_DAYS), *([b["lat"], b["lon"]] if place else []))["eclipses"]
    eclipses = []
    for e in sorted(ecl, key=lambda e: e["jd"]):
        mm, dd = bab_date(e["jd"], e["sunset_babylon"])
        eclipses.append({"kind": e["kind"], "type": e["type"], "utc": iso(e["jd"]), "month": mm["month"] if mm else None,
                         "intercalary": mm["intercalary"] if mm else None, "day": dd,
                         "land": babcal.land(mm["index"]) if mm else None, "jupiter_present": e["jupiter_present"],
                         "visible_babylon": e["visible_babylon"], "visible_at_place": e.get("visible_at_place"),
                         "magnitude": round(e["magnitude"], 3), "_m": mm})
    for e in eclipses:
        e.pop("_m")
    out["eclipses"] = eclipses
    # visibility (at the place, else at Babylon; also at Babylon for a place beyond 60 degrees N or S)
    hel_place = place and abs(b["lat"]) <= HEL_MAX_LAT
    hel = call(run, "hel", fj(J), *((b["lat"], b["lon"]) if hel_place else babcal.BABYLON))["planets"]
    vis, events = {}, {}
    for n in PLANETS:
        h = hel[n]; near = [e for e in h["events"] if abs(e["jd"] - J) <= EVENT_DAYS]
        ev = min(near, key=lambda e: abs(e["jd"] - J)) if near else None
        vis[n] = {"status": "visible" if (h["visible_night_before"] or h["visible_night_after"]) else "invisible",
                  "event": ev["event"] if ev else None, "event_utc": iso(ev["jd"]) if ev else None}
        events[n] = h["events"]
    out["visibility"] = vis
    out["visibility_computed_at"] = "birthplace" if hel_place else "Babylon"
    # Normal Stars
    stars = call(run, "stars", fj(J), SID_MODE)["stars"]
    out["normal_stars"] = [{"id": s["id"], "name": STARS[s["id"]]["name"], "gloss": STARS[s["id"]]["gloss"],
                            "lon": s["lon"], "lat": s["lat"], "mag": s["mag"]} for s in stars if not s.get("missing")]
    out["moon_star"] = moon_star(positions["Moon"], out["normal_stars"]) if lvl == "full" else None
    out["watch"] = watch(J, rise) if lvl == "full" else None
    out["rise_set"] = rise_set(rise, jd(b["day0"])) if place else None
    out["frame"] = {"frame_known": FRAME_KNOWN[lvl], "ramc_deg": round(pos["ramc"], 4) if place else None,
                    "obliquity_deg": round(pos["obliquity"], 4), "lat": b["lat"] if place else None,
                    "conventional": lvl != "full"}
    # the Moon's latitude and its motion at the reading and, over a window, at both ends of it
    moon_lat = [(pos["bodies"]["Moon"]["lat"], pos["bodies"]["Moon"]["lat_speed"])]
    if J1 > J0:
        for t in (J0, J1):
            mo = call(run, "pos", fj(t), SID_MODE)["bodies"]["Moon"]
            moon_lat.append((mo["lat"], mo["lat_speed"]))
    ctx = {"positions": positions, "calendar": out["calendar"], "visibility": vis, "events": events, "reading_jd": J,
           "watch": out["watch"], "moon_lat": moon_lat, "come_forth_days": COME_FORTH_DAYS}
    out["omens"] = reading.select(ctx)
    pe = birth_month_eclipse(eclipses, m["month"], m["intercalary"])
    out["observation"] = {"confidence": CONFIDENCE[lvl], "items_answered": b["items"], "items_total": 3,
                          "input_level": lvl, "source": "engine", "instrument": "babylonian"}
    out["profile"] = {
        "babylonian.input_level": lvl,
        "babylonian.sun_sign": positions["Sun"]["sign"], "babylonian.moon_sign": positions["Moon"]["sign"],
        "babylonian.moon_sign_uncertain": positions["Moon"]["sign_uncertain"],
        "babylonian.month": out["calendar"]["month"], "babylonian.day": out["calendar"]["day"],
        **{"babylonian.eclipse." + k: x for k, x in eclipse_keys(pe).items()},
        **{f"babylonian.visibility.{n}": v["status"] for n, v in vis.items()},
        "babylonian.omens": [o["id"] for o in out["omens"]]}
    out["profile"].update(profile_keys(out))
    return out


def waxing(moon_lon, sun_lon):
    """The Moon is waxing when it stands less than 180 degrees east of the Sun."""
    return (moon_lon - sun_lon) % 360 < 180


def birth_month_eclipse(eclipses, month, intercalary):
    """The eclipse of the birth month (lunar first), or None. An eclipse is in the birth month when its month and
    intercalary mark are the birth date's: the listed eclipses lie within six lunations of the reading, so no
    other month of that name falls in the list's span."""
    same = [e for e in eclipses or [] if e.get("month") is not None and e.get("month") == month
            and bool(e.get("intercalary")) == bool(intercalary)]
    return (sorted(same, key=lambda e: e["kind"] != "lunar") or [None])[0]


def eclipse_keys(pe):
    """{kind, land, jupiter_present} of the birth-month eclipse; "none", "none", False without one."""
    return {"kind": pe["kind"] if pe else "none", "land": pe["land"] if pe else "none",
            "jupiter_present": pe["jupiter_present"] if pe else False}


# Every reading of the sky is a profile key in the namespace's own names (docs/modules/babylonian.md, Profile
# dimensions). What is left of the engine document is provenance: the birth input it ran on (subject.birth.*
# is its one store), the zodiac's mode number and name, where the calendar and the visibility were computed,
# and the omens' texts (data/omens.json; the reading is babylonian.omens, their ids).
POSITION_FIELDS = ("lon", "sign", "akkadian", "deg", "retro", "sign_uncertain", "lat", "speed", "signs", "lon_range")
# day_range and month_uncertain restate calendar.dates and are not stored (docs/VISION.md, nineteenth
# statement); day_uncertain is kept, the insights read it.
CALENDAR_KEYS = ("se_year", "intercalary", "day_uncertain", "dates")
# Not stored (docs/VISION.md, nineteenth statement): values made from other values of the reading that nothing
# downstream reads: the Moon's elongation (Moon less Sun), the watch (the reading time against the day's rise
# and set), the Normal Star nearest the Moon, and the calendar's day range and month flag.
MOON_KEYS = {"illuminated": "illuminated", "waxing": "waxing", "age_days": "age_days"}
FRAME_KEYS = {"frame_known": "known", "ramc_deg": "ramc", "obliquity_deg": "obliquity", "lat": "lat"}
VECTOR_KEYS = ("window", "solstice_equinox", "rise_set")
LIST_KEYS = ("eclipses", "normal_stars")
CONSUMED = ("profile", "observation", "name", "positions", "calendar", "lunar_three", "moon", "frame", "zodiac",
            "reading_utc", "visibility", "input_level", "omens", "moon_star", "watch") + VECTOR_KEYS + LIST_KEYS
# The birth input the engine ran on, as its document repeats it. A take that points to the subject.birth observation
# keeps no copy of it in its side block (essence.md section 9, C3; X18 of docs/OPEN-ITEMS.md); a take without the
# pointer keeps it, and the readings fall back to it.
BIRTH_INPUT = ("birth",)


def profile_keys(out):
    """The readings of one engine document as profile keys (also of one stored before they were keys; the
    descent reads such a take forward with this). The engine's own profile keys are not repeated here."""
    p = {}
    for n, pos in (out.get("positions") or {}).items():
        if isinstance(pos, dict):
            p["babylonian.positions." + n] = {f: pos[f] for f in POSITION_FIELDS if f in pos}
    cal = out.get("calendar") or {}
    for f in CALENDAR_KEYS:
        if f in cal:
            p["babylonian.calendar." + f] = cal[f]
    for f in ("na_day", "kur_day", "prev_month_days"):
        if (out.get("lunar_three") or {}).get(f) is not None:
            p["babylonian.lunar_three." + f] = out["lunar_three"][f]
    for f, name in MOON_KEYS.items():
        if (out.get("moon") or {}).get(f) is not None:
            p["babylonian.moon." + name] = out["moon"][f]
    for f, name in FRAME_KEYS.items():
        if (out.get("frame") or {}).get(f) is not None:
            p["babylonian.frame." + name] = out["frame"][f]
    if (out.get("zodiac") or {}).get("ayanamsa_deg") is not None:
        p["babylonian.ayanamsa_deg"] = out["zodiac"]["ayanamsa_deg"]
    if out.get("reading_utc"):
        p["babylonian.reading_utc"] = out["reading_utc"]
    for n, v in (out.get("visibility") or {}).items():
        if isinstance(v, dict):
            p["babylonian.visibility_event." + n] = {"event": v.get("event"), "event_utc": v.get("event_utc")}
    for f in VECTOR_KEYS:
        if isinstance(out.get(f), dict):
            p["babylonian." + f] = out[f]
    for f in LIST_KEYS:
        if isinstance(out.get(f), list):
            p["babylonian." + f] = out[f]
    return p


def moon_star(moon, stars):
    """The Normal Star nearest the Moon in longitude; the distance in cubits along the larger of the two
    offsets: in front of (west, the Moon at lower longitude) / behind (east), or above (north) / below."""
    d = lambda s: (moon["lon"] - s["lon"] + 180) % 360 - 180
    s = min(stars, key=lambda s: abs(d(s)))
    dl, db = d(s), moon["lat"] - s["lat"]
    if abs(db) > abs(dl):
        direction, off = ("above" if db > 0 else "below"), abs(db)
    else:
        direction, off = ("behind" if dl > 0 else "in front of"), abs(dl)
    return {"star": s["id"], "name": s["name"], "cubits": round(off / CUBIT, 2), "direction": direction}


def watch(J, rise):
    """Day or night at the birth, and which third of the daylight or of the night."""
    ev = sorted((e["jd"], e["event"]) for e in rise if e["body"] == "Sun")
    before = [e for e in ev if e[0] <= J]; after = [e for e in ev if e[0] > J]
    if not before or not after:
        return None
    (t0, k), (t1, _) = before[-1], after[0]
    third = ("first", "middle", "last")[min(2, int(3 * (J - t0) / (t1 - t0)))]
    return {"part": "day" if k == "rise" else "night", "watch": third}


def rise_set(rise, d0):
    """Sun and Moon rise and set on the local civil day (UTC instants)."""
    out = {}
    for body in ("Sun", "Moon"):
        for k in ("rise", "set"):
            t = [e["jd"] for e in rise if e["body"] == body and e["event"] == k and d0 <= e["jd"] < d0 + 1]
            out[f"{body.lower()}_{k}"] = iso(t[0]) if t else None
    return out
